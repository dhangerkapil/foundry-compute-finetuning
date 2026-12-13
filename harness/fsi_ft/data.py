"""JSONL preparation, schema checks, fingerprints and split isolation.

Validation patterns and report structure are adapted from the MIT-licensed
Microsoft Foundry fine-tuning reference at commit 295bda3. See NOTICE.
Secret detection is a heuristic, not a substitute for reviewing data.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Any

_ROLES = {"system", "developer", "user", "assistant", "tool"}
_SECRET_PATTERNS = (
    re.compile(r"(?i)\b(?:api[-_ ]?key|client[-_ ]?secret|password|access[-_ ]?token)\b[\"']?\s*[:=]\s*[\"']?\S+"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=\-]{12,}"),
    re.compile(r"\b(?:sk|pk)-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(?:AccountKey|SharedAccessSignature)\s*="),
    re.compile(r"(?i)[?&]sig=[A-Za-z0-9%+/=]{12,}"),
)
_SECRET_KEYS = re.compile(r"(?i)^(?:api[-_ ]?key|client[-_ ]?secret|password|access[-_ ]?token|accountkey)$")


class DatasetValidationError(ValueError):
    """A dataset cannot be safely used with the requested contract."""


@dataclass(frozen=True, slots=True)
class DatasetIssue:
    severity: str
    code: str
    message: str
    line_number: int | None = None


@dataclass(slots=True)
class DatasetValidationReport:
    path: str
    sha256: str
    bytes: int
    rows: int = 0
    unique_rows: int = 0
    duplicate_rows: int = 0
    duplicate_prompts: int = 0
    roles: dict[str, int] = field(default_factory=dict)
    issues: list[DatasetIssue] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not any(issue.severity == "error" for issue in self.issues)

    def require_valid(self) -> DatasetValidationReport:
        if not self.valid:
            details = "; ".join(
                f"line {item.line_number}: {item.message}" if item.line_number else item.message
                for item in self.issues if item.severity == "error"
            )
            raise DatasetValidationError(f"Dataset validation failed: {details}")
        return self

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "valid": self.valid}


def hash_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    """SHA-256 of the exact bytes, including JSONL whitespace and line endings."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


sha256_file = hash_file


def canonical_record_hash(record: Any) -> str:
    """Stable hash of JSON values, independent of dictionary key ordering."""
    encoded = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _reject_constant(value: str) -> None:
    raise ValueError("Non-finite constants are not valid JSON")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate object keys are not allowed")
        result[key] = value
    return result


def _decode(line: str) -> dict[str, Any]:
    result = json.loads(line, parse_constant=_reject_constant, object_pairs_hook=_unique_object)
    if not isinstance(result, dict):
        raise ValueError("Every JSONL record must be an object")
    return result


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Read objects with strict JSON syntax; errors never quote source contents."""
    result = []
    with Path(path).open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                raise DatasetValidationError(f"Blank JSONL line {number}")
            try:
                result.append(_decode(line))
            except (ValueError, TypeError) as error:
                raise DatasetValidationError(f"Invalid JSON object on line {number}") from error
    if not result:
        raise DatasetValidationError("Dataset is empty")
    return result


def write_jsonl(path: str | Path, records: Iterable[Mapping[str, Any]]) -> str:
    """Write UTF-8 JSONL deterministically and return its byte hash.

    Serialize and validate the container before touching the destination, so a
    non-JSON value does not leave a partially written training file.
    """
    lines = []
    for row in records:
        if not isinstance(row, Mapping):
            raise DatasetValidationError("Every JSONL record must be an object")
        lines.append(json.dumps(dict(row), ensure_ascii=False, sort_keys=True, allow_nan=False))
    if not lines:
        raise DatasetValidationError("Cannot write an empty dataset")
    selected = Path(path)
    selected.parent.mkdir(parents=True, exist_ok=True)
    selected.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return hash_file(selected)


def sft_record(prompt: str, response: str, *, system: str | None = None) -> dict[str, Any]:
    """Build the workshop text-chat supervised record."""
    messages = ([{"role": "system", "content": system}] if system is not None else [])
    messages.extend([{"role": "user", "content": prompt}, {"role": "assistant", "content": response}])
    record = {"messages": messages}
    issues, _ = _message_issues(messages, kind="sft", number=1)
    if issues:
        raise DatasetValidationError("SFT prompt, response and optional system text must be non-empty strings")
    return record


def rft_record(prompt: str, reference: Mapping[str, Any], *, system: str | None = None) -> dict[str, Any]:
    """Build prompt-only messages plus grader reference fields at top level.

    Reference keys must match the caller's grader (for example reference_answer
    or tests). This function does not invent a fixed grader schema.
    """
    if not isinstance(reference, Mapping) or "messages" in reference:
        raise DatasetValidationError("Reference must be a mapping without a messages key")
    messages = ([{"role": "system", "content": system}] if system is not None else [])
    messages.append({"role": "user", "content": prompt})
    issues, _ = _message_issues(messages, kind="rft", number=1)
    if issues:
        raise DatasetValidationError("RFT prompt and optional system text must be non-empty strings")
    record = {"messages": messages, **dict(reference)}
    canonical_record_hash(record)  # Reject values that cannot be uploaded as JSON.
    return record


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_content(content: Any) -> bool:
    if isinstance(content, str):
        return _nonempty(content)
    if not isinstance(content, list) or not content:
        return False
    for part in content:
        if not isinstance(part, dict):
            return False
        if part.get("type") == "text":
            if not _nonempty(part.get("text")):
                return False
        elif part.get("type") == "image_url":
            if not isinstance(part.get("image_url"), dict) or not _nonempty(part["image_url"].get("url")):
                return False
        else:
            return False
    return True


def _valid_tool_calls(calls: Any) -> bool:
    if not isinstance(calls, list) or not calls:
        return False
    identifiers = []
    for call in calls:
        if not isinstance(call, dict) or call.get("type") != "function":
            return False
        function = call.get("function")
        if not _nonempty(call.get("id")) or not isinstance(function, dict) or not _nonempty(function.get("name")):
            return False
        if not isinstance(function.get("arguments"), str):
            return False
        try:
            if not isinstance(json.loads(function["arguments"], parse_constant=_reject_constant), dict):
                return False
        except ValueError:
            return False
        identifiers.append(call["id"])
    return len(identifiers) == len(set(identifiers))


def _message_issues(messages: Any, *, kind: str, number: int) -> tuple[list[DatasetIssue], Counter[str]]:
    issues: list[DatasetIssue] = []
    roles: Counter[str] = Counter()

    def fail(code: str, message: str) -> None:
        issues.append(DatasetIssue("error", code, message, number))

    if not isinstance(messages, list) or not messages:
        fail("messages.invalid", "messages must be a non-empty list")
        return issues, roles
    pending: set[str] = set()
    for index, message in enumerate(messages):
        if not isinstance(message, dict):
            fail("message.invalid", f"messages[{index}] must be an object")
            continue
        role = message.get("role")
        if not isinstance(role, str) or role not in _ROLES:
            fail("message.role", f"messages[{index}] has an unsupported role")
        else:
            roles[role] += 1
        if index == 0 and role in ("assistant", "tool"):
            fail("message.order", "A conversation cannot start with an assistant or tool message")
        if pending and role != "tool":
            fail("message.tool-results", "Assistant tool calls are missing matching responses")
            pending.clear()
        if role == "tool":
            identifier = message.get("tool_call_id")
            if not isinstance(identifier, str) or identifier not in pending:
                fail("message.tool-call-id", "A tool response must match an outstanding call")
            else:
                pending.remove(identifier)
        calls = message.get("tool_calls")
        valid_calls = role == "assistant" and _valid_tool_calls(calls)
        if calls is not None and not valid_calls:
            fail("message.tool-calls", "tool_calls must be valid assistant function calls with unique IDs")
        if valid_calls:
            pending.update(call["id"] for call in calls)
        if not _valid_content(message.get("content")) and not (valid_calls and message.get("content") in (None, "")):
            fail("message.content", f"messages[{index}] requires non-empty text, supported content parts or tool calls")
        if "weight" in message and (role != "assistant" or type(message["weight"]) is not int or message["weight"] not in {0, 1}):
            fail("message.weight", "Only assistant messages may have weight 0 or 1")
    final_role = messages[-1].get("role") if isinstance(messages[-1], dict) else None
    if not roles["user"]:
        fail("messages.user", "A record needs at least one user message")
    if kind == "sft" and final_role != "assistant":
        fail("messages.target", "An SFT record must end with an assistant target")
    if kind == "rft" and final_role not in ("user", "tool"):
        fail("messages.target", "An RFT record must end at the user or tool prompt, without the target answer")
    if pending and final_role != "assistant":
        fail("message.tool-results", "The final tool-response batch is incomplete")
    return issues, roles


def _has_secret(value: Any) -> bool:
    if isinstance(value, Mapping):
        for key, item in value.items():
            if _SECRET_KEYS.fullmatch(str(key)) and item not in (None, ""):
                return True
            if _has_secret(item):
                return True
    elif isinstance(value, list):
        return any(_has_secret(item) for item in value)
    elif isinstance(value, str):
        return any(pattern.search(value) for pattern in _SECRET_PATTERNS)
    return False


def prompt_hash(record: Mapping[str, Any]) -> str:
    """Hash the actual input, excluding SFT targets and system instructions.

    This catches label changes and changed system prompts across splits. It is
    an exact-input check, not fuzzy matching. For paraphrases or documents from
    the same source, also check a source/group ID with validate_split_isolation.
    """
    if isinstance(record.get("messages"), list):
        messages = list(record["messages"])
        if messages and isinstance(messages[-1], dict) and messages[-1].get("role") == "assistant":
            messages = messages[:-1]
        inputs = [message for message in messages if not isinstance(message, dict) or message.get("role") not in ("system", "developer")]
        if not inputs:
            raise DatasetValidationError("Cannot fingerprint a record with no input messages")
        return canonical_record_hash(inputs)
    for key in ("input", "prompt", "text"):
        if key in record:
            return canonical_record_hash(record[key])
    raise DatasetValidationError("No input found; supply a split identity key")


def validate_jsonl(
    path: str | Path,
    *,
    kind: str = "sft",
    required_keys: Iterable[str] = (),
    schema: Mapping[str, Any] | None = None,
    validate_messages: bool = True,
    allow_duplicate_prompts: bool = False,
    row_validator: Callable[[Mapping[str, Any], int], Iterable[DatasetIssue]] | None = None,
) -> DatasetValidationReport:
    """Report every syntax, schema, secret and exact duplicate-input issue.

    Pass kind='rft' and required_keys matching the grader's reference fields.
    A JSON Schema can additionally enforce a task-specific output/data shape.
    Duplicate inputs are errors by default; deliberate reweighting requires
    allow_duplicate_prompts=True and is still reported as a warning.
    """
    if kind not in {"sft", "rft"}:
        raise ValueError("kind must be sft or rft")
    selected = Path(path)
    report = DatasetValidationReport(str(selected), hash_file(selected), selected.stat().st_size)
    seen_rows: Counter[str] = Counter()
    seen_prompts: Counter[str] = Counter()
    role_counts: Counter[str] = Counter()
    validator = None
    if schema is not None:
        from jsonschema.validators import validator_for

        validator_type = validator_for(schema)
        validator_type.check_schema(schema)
        validator = validator_type(schema)
    required = set(required_keys) | ({"messages"} if validate_messages else set())
    with selected.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                report.issues.append(DatasetIssue("error", "jsonl.blank-line", "Blank lines are not records", number))
                continue
            report.rows += 1
            try:
                record = _decode(line)
            except (ValueError, TypeError):
                report.issues.append(DatasetIssue("error", "json.invalid", "Invalid JSON object", number))
                continue
            if required - record.keys():
                report.issues.append(DatasetIssue("error", "record.missing-keys", "Missing required keys: " + ", ".join(sorted(required - record.keys())), number))
            if _has_secret(record):
                report.issues.append(DatasetIssue("error", "record.secret", "Possible credential or secret detected; inspect this row locally", number))
            seen_rows[canonical_record_hash(record)] += 1
            if validate_messages:
                issues, roles = _message_issues(record.get("messages"), kind=kind, number=number)
                report.issues.extend(issues)
                role_counts.update(roles)
            try:
                seen_prompts[prompt_hash(record)] += 1
            except DatasetValidationError:
                pass  # A structural error is already reported for chat records.
            if validator:
                for error in validator.iter_errors(record):
                    # Do not echo the value or jsonschema's message, which can contain secrets.
                    report.issues.append(DatasetIssue("error", "record.schema", f"JSON Schema constraint failed ({error.validator})", number))
            if row_validator:
                report.issues.extend(row_validator(record, number))
    report.unique_rows = len(seen_rows)
    report.duplicate_rows = sum(count - 1 for count in seen_rows.values())
    report.duplicate_prompts = sum(count - 1 for count in seen_prompts.values())
    report.roles = dict(sorted(role_counts.items()))
    if report.duplicate_prompts:
        report.issues.append(DatasetIssue("warning" if allow_duplicate_prompts else "error", "records.duplicate-prompt", f"Detected {report.duplicate_prompts} repeated input(s), ignoring targets"))
    elif report.duplicate_rows:
        report.issues.append(DatasetIssue("error", "records.duplicate", f"Detected {report.duplicate_rows} repeated row(s)"))
    if not report.rows:
        report.issues.append(DatasetIssue("error", "records.empty", "Dataset has no records"))
    return report


def validate_split_isolation(
    splits: Mapping[str, str | Path],
    *,
    key: str | Callable[[Mapping[str, Any]], Any] | None = None,
) -> dict[str, Any]:
    """Reject overlapping exact inputs or source/group keys across all splits.

    Unlike a full-row check, differing gold labels do not hide contamination.
    This reads generic records, so it also supports evaluation-only datasets.
    """
    if len(splits) < 2:
        raise DatasetValidationError("At least two splits are required")
    values: dict[str, set[str]] = {}
    hashes: dict[str, str] = {}
    for name, path in splits.items():
        rows = read_jsonl(path)
        fingerprints = set()
        for row in rows:
            if callable(key):
                identity = key(row)
            elif key is not None:
                if key not in row:
                    raise DatasetValidationError(f"Split {name} lacks the identity key")
                identity = row[key]
            else:
                identity = prompt_hash(row)
            if identity is None or identity == "":
                raise DatasetValidationError(f"Split {name} contains an empty identity")
            fingerprints.add(canonical_record_hash(identity))
        values[name] = fingerprints
        hashes[name] = hash_file(path)
    overlaps = [{"left": left, "right": right, "records": len(values[left] & values[right])}
                for left, right in combinations(values, 2) if values[left] & values[right]]
    if overlaps:
        details = ", ".join(f"{item['left']}/{item['right']}: {item['records']}" for item in overlaps)
        raise DatasetValidationError(f"Dataset split contamination detected: {details}")
    return {"splits": {name: str(path) for name, path in splits.items()}, "sha256": hashes,
            "record_counts": {name: len(items) for name, items in values.items()}, "overlaps": []}
