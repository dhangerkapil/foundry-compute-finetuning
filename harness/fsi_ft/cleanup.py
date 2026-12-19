"""Dry-run-first cleanup of resources explicitly recorded by workshop owners."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
import re
from typing import Any

HEADER = "| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |"
SEPARATOR = "|---|---|---|---|---|---|"
DONE = {"deleted", "cancelled", "canceled", "already_absent", "terminal", "create_rejected", "not_sent", "not_owned"}
ALIASES = {"deployment": "deployment", "serverless deployment": "deployment",
           "fine-tuning job": "job", "training job": "job", "job": "job",
           "uploaded file": "file", "file": "file"}


@dataclass(frozen=True)
class Resource:
    name: str
    type: str
    created: str
    owner_task: str
    delete_by: str
    status: str = "active"
    line_number: int = 0


def _cells(line: str) -> list[str]:
    return [v.strip().strip("`") for v in line.strip().strip("|").split("|")]


def _key(value: str) -> str:
    value = re.sub(r"\([^)]*\)", "", value.lower()).strip()
    return value.replace("-", " ").replace("_", " ")


def read_registry(path: str | Path = "evidence/RESOURCES.md") -> list[Resource]:
    """Read the documented table, preserving row numbers for status updates."""
    source = Path(path)
    if not source.exists():
        return []
    columns: dict[str, int] | None = None
    result = []
    for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        if not line.lstrip().startswith("|"):
            columns = None
            continue
        cells = _cells(line)
        keys = [_key(value) for value in cells]
        if "name" in keys and "type" in keys:
            columns = {key: index for index, key in enumerate(keys)}
            continue
        if columns is None or all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        if len(cells) != len(columns):
            raise ValueError(f"Malformed resource registry row {number}; no cleanup was performed")
        def value(*names: str, default: str = "") -> str:
            for name in names:
                if name in columns:
                    return cells[columns[name]]
            return default
        item = Resource(value("name"), ALIASES.get(value("type").lower(), value("type").lower()),
                        value("created", "created at"), value("owner task", "owner"),
                        value("delete by", "deleteby"), value("status", default="active").lower(), number)
        if item.name and item.name not in {"None", "none", "-"}:
            result.append(item)
    return result


def record_resource(name: str, resource_type: str, *, owner_task: str,
                    delete_by: str | None = None, registry: str | Path = "evidence/RESOURCES.md",
                    status: str = "active", created: str | None = None) -> None:
    """Append the receipt after creation; no connection identifiers are stored.

    ``status`` is ``active`` unless the creation itself is uncertain (for example
    ``create_outcome_unknown``); any status outside DONE keeps the row in the sweep.
    ``create_rejected`` (a definite refusal: nothing was created), ``not_sent``
    (the row was written but the create never left) and ``not_owned`` (the live
    resource under this name is no longer the one created, so it is left alone)
    close the row. ``created`` lets a
    caller write the stamp it already saved, so it can find its own row again.
    """
    kind = ALIASES.get(resource_type.lower(), resource_type.lower())
    if not all(isinstance(v, str) and v.strip() and "|" not in v and "\n" not in v
               for v in (name, kind, owner_task, status)):
        raise ValueError("Resource receipt fields must be nonempty single-line values")
    now = datetime.now(UTC)
    created = created or now.isoformat(timespec="seconds")
    deadline = delete_by or (now + timedelta(hours=24)).isoformat(timespec="seconds")
    for stamp in (created, deadline):  # also refuses a pipe or newline that would break the table
        datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    path = Path(registry)
    path.parent.mkdir(parents=True, exist_ok=True)
    current = read_registry(path)
    if any(item.name == name and item.type == kind and item.status not in DONE for item in current):
        return
    if not path.exists():
        path.write_text("# Workshop resources\n\n" + HEADER + "\n" + SEPARATOR + "\n", encoding="utf-8")
    text = path.read_bytes().decode("utf-8")
    newline = "\r\n" if text.endswith("\r\n") else "\n"
    # Only the final table governs appended rows; an older canonical table
    # does not make a later foreign table safe to append to.
    trailing = []
    for line in reversed(text.rstrip().splitlines()):
        if not line.lstrip().startswith("|"):
            break
        trailing.append(line.strip())
    last_header = None
    for index, line in enumerate(trailing[:-1]):
        if all(re.fullmatch(r":?-+:?", cell) for cell in _cells(line)):
            last_header = trailing[index + 1]
            break
    if last_header != HEADER:
        text += newline * 2 + HEADER + newline + SEPARATOR + newline
    text = text.rstrip("\r\n") + newline + f"| {name} | {kind} | {created} | {owner_task} | {deadline} | {status} |" + newline
    path.write_bytes(text.encode("utf-8"))


def _safe(item: Resource) -> bool:
    if not item.owner_task or not item.created or not item.delete_by:
        return False
    if item.type == "deployment":
        return bool(re.fullmatch(r"fsi-[a-z0-9]+-[a-z0-9-]+-[a-z0-9]+", item.name))
    if item.type == "job":
        return bool(re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", item.name))
    if item.type == "file":
        return bool(re.fullmatch(r"file-[A-Za-z0-9_-]+", item.name))
    return False


def _mark(path: Path, item: Resource, status: str) -> None:
    raw_lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    lines = [line.rstrip("\r\n") for line in raw_lines]
    index = item.line_number - 1
    if index >= len(lines) or _cells(lines[index])[0] != item.name:
        raise RuntimeError("Resource registry changed while cleaning up; retain the deletion receipt")
    # Find this table's header, which can appear after prose or another table.
    for header_index in range(index - 1, -1, -1):
        keys = [_key(cell) for cell in _cells(lines[header_index])]
        if "name" in keys and "type" in keys:
            if "status" not in keys:
                # Do not rewrite a user's table schema. Append a receipt below.
                lines.append(f"\nCleanup receipt: `{item.name}` {status} at {datetime.now(UTC).isoformat()}.\n")
            else:
                cells = _cells(lines[index])
                cells[keys.index("status")] = status
                lines[index] = "| " + " | ".join(cells) + " |"
            if "status" in keys:
                newline = "\r\n" if raw_lines[index].endswith("\r\n") else "\n"
                raw_lines[index] = lines[index] + newline
            else:
                raw_lines.append(lines[-1])
            path.write_bytes("".join(raw_lines).encode("utf-8"))
            return
    raise RuntimeError("Cannot locate resource registry header")


def cleanup(settings: Any, registry: str | Path = "evidence/RESOURCES.md", *, execute: bool = False,
            names: list[str] | None = None, runner: Any = None, client: Any = None) -> list[dict[str, Any]]:
    """List proposed actions, or perform them only with execute=True.

    Deleting a deployment additionally checks its live workshop tag. Jobs are
    cancelled and uploaded files deleted only by the exact recorded identifier.
    Jobs run first. Files wait until every recorded job is confirmed terminal,
    because the registry does not record which file each job uses.
    Unsupported resource types remain visible with a manual-cleanup action.
    """
    from openai import NotFoundError

    from .deploy import delete_deployment
    from .jobs import _client, cancel_job, get_job
    resources = read_registry(registry)
    selected = set(names) if names is not None else None
    if selected is not None and not selected.issubset({item.name for item in resources}):
        raise ValueError("A requested resource is not recorded in the registry")
    pending_jobs = {item.name for item in resources if item.type == "job" and item.status not in DONE}
    resources.sort(key=lambda item: {"job": 0, "deployment": 1, "file": 2}.get(item.type, 3))
    result = []
    for item in resources:
        if item.status in DONE or (selected is not None and item.name not in selected):
            continue
        record = asdict(item)
        record.pop("line_number")
        if not _safe(item):
            result.append({**record, "action": "manual_cleanup", "reason": "Unsupported type, unsafe name or incomplete receipt"})
            continue
        action = "cancel" if item.type == "job" else "delete"
        if not execute:
            result.append({**record, "action": action, "dry_run": True})
            continue
        if item.type == "deployment":
            receipt = delete_deployment(settings, item.name, runner=runner)
            status = receipt["status"]
        elif item.type == "job":
            try:
                job = get_job(settings, item.name, client=client)
                if job.get("status") not in {"succeeded", "failed", "cancelled", "canceled"}:
                    cancelled = cancel_job(settings, item.name, client=client)
                    # Cancellation can be asynchronous. Keep this row active until
                    # a subsequent response confirms a terminal state.
                    state = cancelled.get("status")
                    status = ("cancelled" if state in {"cancelled", "canceled"} else
                              "terminal" if state in {"succeeded", "failed"} else "cancellation_requested")
                else:
                    status = "cancelled" if job["status"] in {"cancelled", "canceled"} else "terminal"
            except NotFoundError:
                status = "already_absent"
            if status in DONE:
                pending_jobs.discard(item.name)
        else:
            if pending_jobs:
                result.append({**record, "action": "defer", "dry_run": False,
                               "reason": "Recorded jobs must be confirmed terminal before deleting files",
                               "waiting_for_jobs": sorted(pending_jobs)})
                continue
            sdk = _client(settings, client).with_options(max_retries=0)
            try:
                response = sdk.files.delete(item.name)
                deleted = response.get("deleted") if isinstance(response, dict) else response.deleted
                if not deleted:
                    raise RuntimeError(f"File {item.name} deletion was not confirmed")
                status = "deleted"
            except NotFoundError:
                status = "already_absent"
        _mark(Path(registry), item, status)
        result.append({**record, "action": action, "dry_run": False, "status": status})
    return result
