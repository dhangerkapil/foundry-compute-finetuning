"""Export tracked workshop files and restore the lossless delivery data archive.

This utility uses pinned encoders for exact gzip and optional PNG reconstruction.
Export requires Git; restore does not. It never deletes files, changes Git history, or overwrites a customer
file. Delivery size and expanded workspace size are reported separately.
"""
from __future__ import annotations

import argparse
import base64
import binascii
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime
import gzip
import hashlib
import io
from importlib import metadata as package_metadata
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import platform
import posixpath
import re
import shutil
import stat
import struct
import subprocess
import sys
import sysconfig
import warnings
import tarfile
import tempfile
import uuid
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
EXPORTER_SOURCE_BYTES = Path(__file__).read_bytes()
EXPORTER_SOURCE_SHA256 = hashlib.sha256(EXPORTER_SOURCE_BYTES).hexdigest()
MAX_DELIVERY_BYTES = 40_000_000
XZ_PRESET = 9
XZ_DICTIONARY_BYTES = 256 * 1024 * 1024
REPORT = "CUSTOMER-COPY.json"
ARCHIVE = "customer-data.tar.xz"
CONTENTS = "CONTENTS.md"
PROVENANCE = "customer-copy-provenance"
ENCODER_PACKAGE = "zlib-ng"
ENCODER_VERSION = "1.1.0"
BOOTSTRAP_FILES = {"scripts/customer_copy.py", "scripts/export-customer-copy.ps1", "setup/restore-requirements.txt"}
PLAN_SECTIONS = {1, 2, 3, 4, 5, 6, 7, 8, 10, 14}
ROOT_FILES = {"README.md", "NOTICE", "LICENSE", "LICENSE.md", "LICENSE.txt", ".env.template", CONTENTS}
ROOTS = {"data", "docs", "evidence", "harness", "labs", "setup", "scripts", "site", ".github"}
PRIVATE_PARTS = {".git", ".agents", ".venv", ".venv-measure", "__pycache__",
                 ".pytest_cache", ".ipynb_checkpoints", "node_modules", "outputs"}
# Matches setup/check_links.py: historical copies retain their original link base.
ARCHIVED_FROM = {"evidence/round2/preparation/forecast-before-F410/evaluation-forecast.md":
                 "evidence/round2/evaluation-forecast.md"}
COORDINATION_ATTRIBUTIONS = {
    "docs/facilitator/FRESH-EYES.md": "Historical QA findings and recorded build-job identities, with a dated customer-copy update; not current customer prerequisites.",
    "docs/images/facilitator/README.md": "Historical screenshot capture attribution.",
    "docs/images/lab00/README.md": "Historical screenshot capture attribution.",
    "docs/images/lab05/README.md": "Historical screenshot capture attribution.",
}
ATTRIBUTION_LINE_HASHES = {
    "docs/facilitator/FRESH-EYES.md": {
        "309a5ec0ad9ee8177f95aa23688feacf58075b53fdc5b52768af697f88c2fce3",
        "46e34e41a1b3eeeedf5b215e30e32781723712d2ce26ad4e13aa30228ad5fc68",
        "d4a1c7c1bdae3b2472a680e5fbd73f3336bddae78cb25eebb66487be3c67fada"},
    "docs/images/facilitator/README.md": {"a9d005bc61af7d3c15f60275f328e31654f882f317f85368341a287c3f5bc85f"},
    "docs/images/lab00/README.md": {"faa5475e9514b178ed7f17a2b3d7f674280a07c87d5d0980d4498f36f8935cd4"},
    "docs/images/lab05/README.md": {"a9d005bc61af7d3c15f60275f328e31654f882f317f85368341a287c3f5bc85f"},
}
INTERNAL_ROLE_TEXT = re.compile(r"\b(?:kapil|codex|claude)\b|\bcopilot lead\b", re.IGNORECASE)
# Reviewed per-file identifier rewrites for build-only source that no published file cites by hash.
# The publish relabel neutralises mixed- and lower-case build-tool names; these upper-case constants
# would otherwise reach the fail-closed scan. Each rule must match, and no listed identifier may remain.
CODE_IDENTIFIER_REWRITES = {
    "labs/lab04/r2/chain_r2.py": {"AGENTBUS": "COORDINATOR_CLI"},
    "labs/lab04/r2/tests/test_chain_recovery.py": {"AGENTBUS": "COORDINATOR_CLI"},
    "labs/lab05/hc1_spike.py": {"AGENTBUS": "COORDINATOR_CLI"},
}
# Private names (the build environment's internal names, and a private-preview service's internal name and
# tooling) are listed only in internal/publish-private.json in the build repository. internal/ is never
# exported, so this exported script carries none of them. Without that file the private checks match nothing.
PRIVATE_CONFIG = "internal/publish-private.json"
_NEVER = r"(?!)"


def _private_names() -> dict:
    try:
        return json.loads((Path(__file__).resolve().parents[1] / PRIVATE_CONFIG).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


_PRIVATE = _private_names()
# The service writes an internal training-platform name into model metadata; the listed receipts are rewritten.
_METADATA_REWRITES = {path: dict(rules) for path, rules in _PRIVATE.get("metadata_rewrites", {}).items()}
CODE_IDENTIFIER_REWRITES.update(_METADATA_REWRITES)
# Rewrites of private service metadata: the receipt names no original value and the original bytes stay
# out of the delivery (only their hash is kept), so the private name reaches no customer file.
PRIVATE_METADATA_REWRITES = frozenset(_METADATA_REWRITES)
# Private preview markers that must not reach any customer file, receipt or provenance copy.
PRIVATE_PREVIEW_MARKERS = re.compile(_PRIVATE.get("scan", {}).get("rle_private") or _NEVER, re.IGNORECASE)
# Private preview artefacts are blocked by file and folder name too (the scanner's path rule uses the same list).
PRIVATE_PREVIEW_PATH = re.compile(_PRIVATE.get("scan", {}).get("rle_private_path") or _NEVER, re.IGNORECASE)
JSON_TEXT_SUFFIXES = (".ipynb", ".json", ".jsonl")


def _json_strings(value, out: list[str]) -> list[str]:
    """Collect JSON strings; all-string arrays are also joined, the way Jupyter joins cell source."""
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, list):
        if value and all(isinstance(item, str) for item in value):
            out.append("".join(value))
            out.extend(value)
        else:
            for item in value:
                _json_strings(item, out)
    elif isinstance(value, dict):
        for key, item in value.items():
            out.append(str(key))
            _json_strings(item, out)
    return out


def decoded_json_text(relative: str, text: str) -> str | None:
    """Decoded string content of notebooks and JSON/JSONL, as a reader sees it."""
    if not relative.lower().endswith(JSON_TEXT_SUFFIXES):
        return None
    docs = []
    try:
        docs.append(json.loads(text))
    except ValueError:
        # JSONL records end at CR LF or LF only; str.splitlines would also split
        # inside strings on U+2028, U+0085 and similar separators.
        for line in re.split(r"\r?\n", text):
            if line.strip():
                try:
                    docs.append(json.loads(line))
                except ValueError:
                    pass
    return "\n".join("\n".join(_json_strings(doc, [])) for doc in docs) if docs else None
FRESH_EYES_DELIVERY_NOTE = (
    "\n> **Customer-copy update, 12 December 2026.** The historical findings below describe the earlier build. "
    "The scheduling-tool instructions have been removed from the exported participant guides. "
    "The Managed Compute helper `labs/lab00/managed_base.py` now supports the dedicated-terminal "
    "recipe in the [Lab 0 notes](lab00-notes.md) without the build team's scheduler. "
    "Its owner, budget, timeout and cleanup checks still apply. "
    "The Lab 4 live orchestration and access probe remain build-only; use their offline review path "
    "in a customer copy. These updates resolve the scheduling-tool part of the newcomer note "
    "and supersede F6's build-only statement about the Managed Compute helper. "
    "They do not claim a new live cloud test or resolve the other historical findings.\n"
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_relative(value: str) -> PurePosixPath:
    """Reject both Windows and POSIX traversal, including drive/stream paths."""
    if (not isinstance(value, str) or not value or "\\" in value or ":" in value
            or "\x00" in value or value.startswith("/")
            or any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ValueError(f"Unsafe relative path: {value!r}")
    if any(part.endswith((" ", "."))
           or re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part, re.IGNORECASE)
           for part in value.split("/")):
        raise ValueError(f"Unsafe Windows path component: {value!r}")
    return PurePosixPath(value)


def exclusion_reason(relative: str) -> str | None:
    path = safe_relative(relative)
    parts = path.parts
    lowered = tuple(part.casefold() for part in parts)
    if relative == ".env.template":
        return None
    if re.fullmatch(r"\.github/workflows/[A-Za-z0-9_.-]+\.ya?ml", relative):
        return None
    if any(part.startswith(".") or part in PRIVATE_PARTS or part.endswith(".egg-info")
           for part in lowered):
        return "private settings or generated files"
    if any(part in {"agents.md", "claude.md", "copilot-instructions.md"} for part in lowered):
        return "agent instructions"
    if path.suffix.casefold() in {".pyc", ".pyo", ".pem", ".pfx", ".p12", ".key", ".env", ".kdbx"}:
        return "cache or credential file"
    if lowered[-1] in {"credentials.json", "azureprofile.json", "accesstokens.json", "msal_token_cache.json", "id_rsa", "id_ed25519"}:
        return "credential file"
    if len(parts) == 1:
        return None if relative in ROOT_FILES else "not in customer root allowlist"
    if parts[0] not in ROOTS:
        return "not in customer folder allowlist"
    if parts[0] == "docs":
        if (re.fullmatch(r"T\d+[-_].*\.md", parts[-1], flags=re.IGNORECASE)
                and (len(parts) == 2 or "IMPLEMENTATION" in parts[-1].upper())):
            return "internal task documentation"
        if relative in {"docs/WORKFLOW_AUTH_PLAN.md", "docs/ROUND3-SPEC.md", "docs/PLAN.md",
                        "docs/facilitator/FRESH-EYES.md"}:
            return "internal implementation plan"
    if parts[0] == "evidence" and len(parts) > 2 and parts[1] == "site":
        return "working-repo site screenshots"
    # Sealed evaluation items never ship; their README and hash lists do, so pages can cite them.
    if (any(re.fullmatch(r"sealed-v\d+", part) for part in lowered[:-1])
            and lowered[-1] != "readme.md" and not lowered[-1].endswith(".sha256")):
        return "sealed evaluation item"
    return None


def no_links(path: Path, boundary: Path) -> None:
    """Do not follow a link or a Windows junction anywhere below the boundary."""
    current = path
    while True:
        if current.exists() or current.is_symlink():
            value = current.lstat()
            if (stat.S_ISLNK(value.st_mode)
                    or getattr(value, "st_file_attributes", 0)
                    & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
                raise ValueError(f"Links and reparse points are not allowed: {current}")
        if current == boundary:
            return
        if current.parent == current or not current.is_relative_to(boundary):
            raise ValueError("Path is outside its expected boundary")
        current = current.parent


def tracked_files(source: Path) -> tuple[list[str], dict[str, str]]:
    top = subprocess.run(["git", "-C", str(source), "rev-parse", "--show-toplevel"],
                         check=True, capture_output=True, text=True).stdout.strip()
    if Path(top).resolve() != source:
        raise ValueError("Source must be the Git repository root")
    result = subprocess.run(["git", "-C", str(source), "ls-files", "--cached", "-z"],
                            check=True, capture_output=True)
    selected, excluded, names = [], {}, set()
    for raw in sorted(set(result.stdout.decode("utf-8").split("\x00")) - {""}):
        relative = safe_relative(raw).as_posix()
        if reason := exclusion_reason(relative):
            excluded[relative] = reason
            continue
        if relative.casefold() in names:
            raise ValueError(f"Case-insensitive path collision: {relative}")
        names.add(relative.casefold())
        path = source / relative
        no_links(path, source)
        if not path.exists():
            # Git records deletions until the next commit. Never recover old
            # content from history or accidentally ship a deleted credential.
            excluded[relative] = "deleted from working tree"
            continue
        if not path.is_file():
            raise ValueError(f"Tracked entry is not a regular file: {relative}")
        selected.append(relative)
    return selected, excluded


def committed_files(source: Path, revision: str) -> tuple[str, dict[str, bytes], dict[str, str]]:
    """Read one immutable Git tree without checkout filters or working-file reads."""
    if not isinstance(revision, str) or not revision.strip():
        raise ValueError("Revision must name a commit")
    git = ["git", "--no-replace-objects", "-C", str(source)]
    top = subprocess.run([*git, "rev-parse", "--show-toplevel"],
                         check=True, capture_output=True, text=True).stdout.strip()
    if Path(top).resolve() != source:
        raise ValueError("Source must be the Git repository root")
    resolved = subprocess.run([*git, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
                              check=True, capture_output=True, text=True).stdout.strip()
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", resolved):
        raise ValueError("Git did not resolve a full commit object ID")
    tree = subprocess.run([*git, "ls-tree", "-rz", "--full-tree", resolved],
                          check=True, capture_output=True).stdout
    selected, excluded, names = {}, {}, set()
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        metadata, separator, raw_path = entry.partition(b"\t")
        if not separator:
            raise ValueError("Malformed committed tree entry")
        mode, object_type, object_id = metadata.decode("ascii").split()
        relative = safe_relative(raw_path.decode("utf-8")).as_posix()
        if reason := exclusion_reason(relative):
            excluded[relative] = reason
            continue
        if relative.casefold() in names:
            raise ValueError(f"Case-insensitive path collision: {relative}")
        names.add(relative.casefold())
        if mode not in {"100644", "100755"} or object_type != "blob":
            raise ValueError(f"Committed entry is not a regular file (links and gitlinks are refused): {relative}")
        if not re.fullmatch(r"[0-9a-f]{" + str(len(resolved)) + r"}", object_id):
            raise ValueError(f"Malformed committed blob identity: {relative}")
        selected[relative] = object_id
    # Read each distinct blob once. Requests use validated object IDs rather
    # than filenames, so whitespace and newlines cannot alter batch commands.
    object_ids = list(dict.fromkeys(selected.values()))
    result = subprocess.run([*git, "cat-file", "--batch"],
                            input="".join(object_id + "\n" for object_id in object_ids).encode("ascii"),
                            check=True, capture_output=True)
    stream, blobs = io.BytesIO(result.stdout), {}
    for object_id in object_ids:
        header = stream.readline().rstrip(b"\n").split()
        if (len(header) != 3 or header[:2] != [object_id.encode("ascii"), b"blob"]
                or not header[2].isdigit()):
            raise ValueError("Git batch output does not match the requested blob")
        size = int(header[2])
        raw = stream.read(size)
        if len(raw) != size or stream.read(1) != b"\n":
            raise ValueError("Truncated committed blob")
        algorithm = hashlib.sha1 if len(object_id) == 40 else hashlib.sha256
        actual = algorithm(b"blob " + str(size).encode("ascii") + b"\0" + raw).hexdigest()
        if actual != object_id:
            raise ValueError("Committed blob content differs from its Git object ID")
        blobs[object_id] = raw
    if stream.read(1):
        raise ValueError("Unexpected trailing Git batch output")
    return resolved, {relative: blobs[object_id] for relative, object_id in selected.items()}, excluded


def check_stop_switch(source: Path) -> str:
    """Honor this build repository's switch without adding a customer dependency."""
    coordination = source / ".agents/coord"
    if not coordination.is_dir():
        return "not_applicable"
    no_links(coordination, source)
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "AgentBus/bin/agentbus.cmd"
    executable = str(local) if local.is_file() else shutil.which("agentbus")
    if not executable:
        raise RuntimeError("AgentBus project detected, but its is-enabled check is unavailable")
    result = subprocess.run([executable, "is-enabled", str(source)], cwd=source,
                            capture_output=True, timeout=30)
    if result.returncode == 1:
        raise RuntimeError("AgentBus is disabled for this source repository")
    if result.returncode:
        raise RuntimeError("Could not verify this source repository's AgentBus stop switch")
    return "passed"


def archive_member(relative: str, size: int, stage: int = 0) -> bool:
    if type(stage) is not int or stage not in {0, 1, 2, 3}:
        raise ValueError("Unknown archive stage")
    path = PurePosixPath(relative)
    if (relative in BOOTSTRAP_FILES | {"README.md", "setup/README.md", CONTENTS}
            or path.name.upper().startswith(("NOTICE", "LICENSE", "COPYING", "COPYRIGHT"))
            or any(part.lower() in {"license", "licenses"} for part in path.parts)):
        return False
    if stage >= 2:
        return True
    if stage == 1 and (path.suffix == ".ipynb"
                       or (path.parts[0] == "evidence" and path.suffix in {".md", ".html"})):
        return True
    # Keep human-readable reports outside the archive; restore their figures,
    # data and machine-readable evidence before running notebooks or builders.
    # Every round is retained. Existing hashes and file paths stay unchanged.
    program = (path.parts[0] in {"labs", "harness", "setup", "scripts"}
               and path.suffix in {".py", ".ps1", ".toml", ".txt"}
               and relative not in BOOTSTRAP_FILES)
    return (program or (path.parts[0] in {"data", "evidence"} and path.suffix not in {".md", ".html"})
            or path.parts[0] == PROVENANCE and path.name.endswith(".original"))


def delivery_readme(raw: bytes) -> bytes:
    """Put the complete bootstrap before any links to archived workshop assets."""
    opening = (
        "# Restore the workshop before opening its labs\n\n"
        "This copy contains a lossless archive. [CONTENTS.md](CONTENTS.md) lists every archived path, "
        "its size and SHA-256. Restore it before following guides, opening figures or running notebooks.\n\n"
        "From this folder in PowerShell:\n\n```powershell\n"
        "python -m venv .venv\n"
        ".\\.venv\\Scripts\\python.exe -m pip install -r setup/restore-requirements.txt\n"
        ".\\.venv\\Scripts\\python.exe scripts/customer_copy.py restore --root .\n"
        ".\\.venv\\Scripts\\python.exe -m pip install -r setup/requirements.txt\n"
        ".\\.venv\\Scripts\\python.exe -m pip install -e harness --no-deps\n```\n\n"
        "On macOS or Linux, use `python3 -m venv .venv` and `.venv/bin/python` for the remaining commands. "
        "The restore command verifies every restored file and refuses to overwrite changed files. "
        "Then follow [setup/README.md](setup/README.md).\n\n---\n\n"
    )
    return opening.encode("utf-8") + raw


def content_title(relative: str, raw: bytes) -> str:
    """Read document headings only, never derive a title from dataset rows."""
    suffix = PurePosixPath(relative).suffix
    text = ""
    if suffix == ".md":
        text = raw.decode("utf-8", errors="replace")
    elif suffix == ".ipynb":
        try:
            notebook = json.loads(raw)
            text = "\n".join("".join(cell.get("source", [])) for cell in notebook.get("cells", [])
                             if cell.get("cell_type") == "markdown")
        except (ValueError, TypeError, AttributeError):
            pass
    elif suffix == ".html":
        text = raw.decode("utf-8", errors="replace")
        match = re.search(r"<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>", text, re.I | re.S)
        return re.sub(r"<[^>]+>", "", match.group(1)).strip()[:200] if match else relative
    match = re.search(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M)
    return match.group(1).strip()[:200] if match else relative


def contents_index(delivered: dict[str, bytes], stage: int) -> bytes:
    def cell(value: str) -> str:
        return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("`", "&#96;").replace("\n", " ").replace("\r", " ")
    lines = ["# Archived workshop contents", "", "Restore the archive using the commands at the top of README.md before opening these paths.",
             "Sizes and hashes below describe the exact files after restoration. Titles come only from document headings; other entries use their path.", "",
             "| Archived path | Restored bytes | SHA-256 | Guide or lab title |", "|---|---:|---|---|"]
    for relative, raw in sorted(delivered.items()):
        if archive_member(relative, len(raw), stage):
            lines.append(f"| {cell(relative)} | {len(raw)} | {sha256(raw)} | {cell(content_title(relative, raw))} |")
    return ("\n".join(lines) + "\n").encode("utf-8")


@contextmanager
def open_delivery_archive(path: Path):
    """Use fixed codec settings so repeated response history shares a dictionary."""
    filters = [{"id": lzma.FILTER_LZMA2, "preset": XZ_PRESET, "dict_size": XZ_DICTIONARY_BYTES}]
    with lzma.open(path, "wb", filters=filters) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as archive:
            yield archive


def customer_plan(raw: bytes) -> bytes:
    """Keep the workshop specification and sources, excluding build coordination."""
    text = raw.decode("utf-8")
    headings = list(re.finditer(r"^## (\d+)\.[^\n]*", text, re.MULTILINE))
    chunks = ["# Fine-tuning workshop on Microsoft Foundry: plan\n\n"
              "Customer workshop plan. This copy contains the learning objectives, lab specifications, evidence standard, data plan and public sources.\n\n"]
    for index, match in enumerate(headings):
        if int(match.group(1)) in PLAN_SECTIONS:
            stop = headings[index + 1].start() if index + 1 < len(headings) else len(text)
            chunks.append(text[match.start():stop])
    if len(chunks) != len(PLAN_SECTIONS) + 1:
        raise ValueError("Workshop PLAN section layout changed; review the customer derivative")
    result = "".join(chunks)
    result = result.replace("This comes from the internal Managed Compute FAQ, with each node re-cited to public pages:",
                            "Use this decision tree, with public sources beside each step:")
    result = result.replace("Agents may not mark anything as human gold.", "Workshop authors may not mark anything as human gold.")
    result = re.sub(r"^- \*\*Diagrams:\*\*\r?\n(?:  -[^\n]*\r?\n)+", "", result, flags=re.MULTILINE)
    result = re.sub(r"^\*\*Research behind this plan:\*\*[^\n]*\n?", "", result, flags=re.MULTILINE)
    if re.search(r"agentbus|codex|copilot lead|FAF-Architect", result, re.IGNORECASE):
        raise ValueError("Customer PLAN still contains coordination details")
    return result.encode("utf-8")


def customer_data_readme(raw: bytes) -> bytes:
    """Keep the sealing contract without naming internal coordination roles."""
    text = raw.decode("utf-8")
    replacements = {
        "their author (copilot), their reviewer (codex)": "the set's author, an independent reviewer",
        "written by the copilot author": "written by the set's author",
        "The generator 1.0 author (claude)": "The training-data author",
        "the author (copilot)": "the set's author",
        "the reviewer (codex)": "an independent reviewer",
        "training-data author (claude)": "training-data author",
        "(codex, all 100 items)": "(independent reviewer, all 100 items)",
        "(a separate Claude agent)": "(a separate AI reviewer)",
        "the codex gold findings": "the independent review's gold findings",
        "Copilot's F18": "the lead reviewer's F18",
        "copilot's published shapes": "the specification author's published shapes",
        "copilot's clarified a-extract settlement prompt line": "the specification author's clarified a-extract settlement prompt line",
        "copilot's clarified settlement prompt line": "the specification author's clarified settlement prompt line",
        "an AI agent (the Copilot lead)": "an AI agent acting as the set's author",
        "the author (Copilot)": "the set's author",
        "The reviewer (Codex)": "An independent reviewer",
        "the reviewer (Codex)": "an independent reviewer",
        "The reviewer (codex)": "An independent reviewer",
        "Codex reviewed it": "An independent reviewer reviewed it",
        "Claude, as generator 1.0 author, must not open them.": "The generator 1.0 author must not open them.",
        "Claude must not open them.": "The training-data author must not open them.",
    }
    for original, replacement in replacements.items():
        text = text.replace(original, replacement)
    return text.encode("utf-8")


def customer_coordination(relative: str, raw: bytes) -> tuple[bytes, list[dict]]:
    """Rewrite known build directives in prose, never notebook code cells."""
    if not relative.endswith((".md", ".ipynb")) or relative.startswith("evidence/"):
        return raw, []
    if relative in COORDINATION_ATTRIBUTIONS:
        for line in raw.decode("utf-8").splitlines():
            if ((re.search(r"\bagentbus\b", line, re.IGNORECASE) or INTERNAL_ROLE_TEXT.search(line))
                    and sha256(line.encode()) not in ATTRIBUTION_LINE_HASHES[relative]):
                raise ValueError(f"Unreviewed coordination text in historical attribution: {relative}")
        if relative == "docs/facilitator/FRESH-EYES.md" and FRESH_EYES_DELIVERY_NOTE.encode() not in raw:
            heading_end = raw.find(b"\n") + 1
            if heading_end == 0:
                raise ValueError("Historical fresh-eyes review has no heading boundary")
            return (raw[:heading_end] + FRESH_EYES_DELIVERY_NOTE.encode() + raw[heading_end:],
                    [{"rule": "dated_fresh_eyes_customer_update", "count": 1}])
        return raw, []
    changes = Counter()

    def transform(original: str) -> str:
        text = original.replace("\r\n", "\n")

        def replace(before: str, after: str, rule: str) -> None:
            nonlocal text
            count = text.count(before)
            if count:
                text = text.replace(before, after)
                changes[rule] += count

        def block(start: str, end: str, after: str, rule: str) -> None:
            nonlocal text
            first = text.find(start)
            last = text.find(end, first)
            if first >= 0 and last > first:
                text = text[:first] + after + text[last:]
                changes[rule] += 1

        if relative.startswith("data/"):
            rewritten = customer_data_readme(text.encode()).decode()
            if rewritten != text:
                changes["generic_sealing_and_review_roles"] += 1
                text = rewritten
            if re.search(r"\b(?:codex|claude)\b|(?<!GitHub )\bcopilot\b", text, re.IGNORECASE):
                raise ValueError(f"Customer data document still names internal coordination roles: {relative}")
        if relative == "docs/labs/day03-preview.md":
            replace("without Kapil's explicit approval", "without the delivery owner's explicit approval", "delivery_owner_approval")
        if relative == "labs/lab04/README.md":
            replace("Cloud launch cells require the repository's configured AgentBus\nCLI and private `.env`, and submit durable jobs.",
                    "Cloud launch cells belong to the original facilitator build and its private\ncoordination and cancellation services. Keep `CLOUD_ACTION = None` in a customer\ncopy. The offline cells do not require those services.", "lab04_facilitator_only")
        if relative == "labs/lab04/lab04_mai_code_repair.ipynb":
            replace("The owner operates `run_t75 prepare`, `preflight`, the single `submit`, and `watch` outside this notebook using AgentBus durable jobs.",
                    "The build facilitator operates `run_t75 prepare`, `preflight`, the single `submit`, and `watch` in the original guarded build environment. Those live orchestration services are not part of this delivery; use the notebook's offline path.", "lab04_facilitator_only")
        if relative == "docs/facilitator/lab04-notes.md":
            replace("Use AgentBus durable jobs for long operations", "This live retry recipe belongs to the original guarded build environment; its independent cancellation service is not supplied in the customer copy. Use the offline participant path in a new project", "lab04_facilitator_only")
            block("The [probe](../../labs/lab04/probe_access.py) checks the mapped primary", "Follow [the concrete switch steps]",
                  "The [saved probe](../../labs/lab04/probe_access.py) is a build-only monitor.\nIt requires the original private environment map, which is not delivered.\nFor a customer project, the facilitator checks its own Microsoft Foundry\ncatalog and access in the portal before choosing a successor. Catalog\nvisibility, advertised SKUs and quota do not prove successful deployment\nor inference. Do not reuse the build monitor's registration or submit\nan access form as part of this check. Keep a dated, sanitized receipt\nof the project's observed result.\n\n", "lab04_customer_access_check")
        if relative == "labs/round2/README.md":
            replace("Run paid work through AgentBus durable jobs from the repository root, using\n`.venv\\Scripts\\python.exe`. Commands below are entry points for those jobs.\nThey require this repository to be enabled in AgentBus. Do not launch a\nsecond copy of an active job.",
                    "These are facilitator experiment entry points. Run an authorized bounded\ncommand from the repository root in a separate terminal that stays running,\nusing `.venv\\Scripts\\python.exe`, and retain its receipts. Establish the\nindependent guard coverage below before any paid admission. Do not launch\na second copy of an active job.", "round2_local_entry_points")
            replace("AgentBus limits an individual durable job to\n24 hours. Use shorter process windows and resume before expiry.",
                    "The original build scheduler limited one process to\n24 hours. Use bounded process windows and resume before expiry.", "round2_historical_process_bound")
            block("After an observed loss of jobs when their owner session ended", "The initial grid is",
                  "The original build's [`worker_launch`](worker_launch.py) depends on its\nprivate coordination service and is not a customer launcher. It is kept\nas historical source with its operation-ID and no-replay safeguards.\nA facilitator repeating this experiment must first establish an independent\nscheduler with complete guard coverage and verify actual job survival.\nDo not replace a missing guard with an unbounded notebook cell or bypass\nan admission check. Resource deadlines remain fixed across restarts.\n\n", "round2_build_only_launcher")
        if relative == "docs/facilitator/T11-PREVIEW.md":
            replace("Kapil's O6 limits are USD 300 per operation and USD 1,500 cumulative before an\nadditional approval.",
                    "The historical build allowance was USD 300 per operation and USD 1,500\ncumulative before additional approval. A customer delivery needs its own\nrecorded allowance and approval owner; these historical figures authorize no new spend.", "historical_budget_not_customer_authority")
            replace("O3 retained the\nfive shared SFT deployments until T72/T73 approval, which has now happened;",
                    "The historical retention policy kept the\nfive shared SFT deployments until the dependent workflow reviews finished;", "historical_retention_not_customer_authority")
            block("```powershell\n$repo = (Get-Location).Path", "### Shared operating rules",
                  "This facilitator-only live recipe has not been repeated against cloud\nresources from the customer copy. Keep the offline path as the default.\nPreserve the fresh allowance, owner, deadlines and watchdog checks before\na live repeat.\n\nIn terminal 1, choose a fresh path and start the independent watchdog.\nKeep this terminal open. The watchdog has a 35-minute local window and\nrequests cleanup at the session's original 15-minute deadline.\n\n```powershell\n$suffix = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss')\n$run = \"outputs/preview/native-smoke-$suffix\"\n$state = \"$run-watchdog.json\"\nWrite-Output $run\n& .\\.venv\\Scripts\\python.exe -m labs.preview.programmed_watchdog --output $run --state $state\n```\n\nIn terminal 2 at the same root, copy the exact printed path. Wait for\nthe state file, then verify the watchdog is live, fresh and bound to that\npath. Stop if readiness fails.\n\n```powershell\n$run = Read-Host 'Exact output path printed by terminal 1'\n$state = \"$run-watchdog.json\"\n$cumulativeBefore = [double](Read-Host 'Reviewed cumulative USD total before the new USD 1 allowance')\n& .\\.venv\\Scripts\\python.exe -c 'import sys; from pathlib import Path; from labs.preview.programmed_smoke import _check_watchdog; _check_watchdog(Path(sys.argv[1]), Path(sys.argv[2]))' $state $run\nif ($LASTEXITCODE -ne 0) { throw 'Watchdog readiness failed' }\n& .\\.venv\\programmed-x64\\Scripts\\python.exe labs/preview/run_native.py --output $run --execute --training-type GlobalStandard --watchdog-state $state --cumulative-before-usd $cumulativeBefore\n```\n\nDo not close the watchdog when the worker finishes. Read its owned\ncleanup receipt and verify the terminal service observation; an exit code\nalone is insufficient. Archive metrics and checkpoint metadata, then\ndelete only the recorded completed session after its final consumer\nfinishes. Verify absence and update the registry. The saved run's\n[deletion receipt](../../evidence/preview/programmed/native-smoke-1-deletion.json)\nshows what to retain; never reuse its IDs for a new run.\n\n", "preview_bounded_two_terminal_recipe")
            replace("Run long operations through the repository's durable job mechanism.",
                    "Run long operations in separate terminals that stay running, use bounded\ncommand timeouts, and retain their receipts.", "preview_local_runtime")
        if relative == "docs/facilitator/lab00-notes.md":
            replace("starts the helper through AgentBus:", "starts the helper in a dedicated terminal and keeps it open:", "lab00_local_lifecycle")
            replace('& "$env:LOCALAPPDATA\\AgentBus\\bin\\agentbus.cmd" job start --task T3 --name lab00-managed-base -- ', "", "lab00_local_lifecycle")
            replace('& "$env:LOCALAPPDATA\\AgentBus\\bin\\agentbus.cmd" job start --task T3 --name lab00-managed-evaluate -- ', "", "lab00_local_evaluation")
        if relative == "labs/lab01/PIPELINE_PLAN.md":
            replace("Read the private pipeline journal and AgentBus notice history. If this job is\nguarding expiry, stop it with AgentBus before restarting; two pipelines must",
                    "Read the private pipeline journal and saved notification receipts. If this\nprocess is guarding expiry, stop its local process before restarting; two pipelines must", "pipeline_local_recovery")
            replace("stop the waiting batch or gate jobs through AgentBus and", "stop the waiting batch or gate processes and", "pipeline_local_cleanup")
        replace("the Managed Compute runners use AgentBus jobs and leases.", "the Managed Compute runners use build-specific jobs and leases.", "historical_build_runner")
        replace("Long monitoring commands belong in an AgentBus durable job.", "Run long monitoring commands in a separate terminal that stays running. Keep the explicit timeout and save the job ID and returned status.", "bounded_monitoring")
        replace("It checks that AgentBus is enabled before making calls. ", "", "build_only_stop_switch_omitted")
        terminal = "in a separate terminal that stays running, with a bounded runtime and saved receipts"
        for before, after in [
            ("only as an AgentBus durable job", "only " + terminal),
            ("must run as an AgentBus durable job", "must run " + terminal),
            ("in a separate AgentBus durable job", terminal),
            ("register the scoring command as an AgentBus durable job", "run the scoring command " + terminal),
            ("Register the scoring command as an AgentBus durable job", "Run the scoring command " + terminal),
            ("Use an AgentBus durable job", "Run " + terminal),
            ("through an AgentBus durable job", terminal),
            ("through an\nAgentBus durable job", terminal),
            ("run through AgentBus durable jobs", "run as long-running jobs " + terminal),
            ("run through\nAgentBus durable jobs", "run as long-running jobs " + terminal),
        ]:
            replace(before, after, "bounded_local_execution")
        if re.search(r"\bagentbus\b", text, re.IGNORECASE):
            raise ValueError(f"Unresolved customer coordination directive: {relative}")
        if INTERNAL_ROLE_TEXT.search(text):
            raise ValueError(f"Unresolved internal role or personal instruction in customer document: {relative}")
        return text if changes else original

    text = raw.decode("utf-8")
    if relative.endswith(".md"):
        result = transform(text).encode("utf-8")
    else:
        notebook = json.loads(text)
        for cell in notebook.get("cells", []):
            if cell.get("cell_type") == "markdown":
                source = cell.get("source", "")
                transformed = transform("".join(source) if isinstance(source, list) else source)
                cell["source"] = transformed.splitlines(keepends=True) if isinstance(source, list) else transformed
        result = (json.dumps(notebook, indent=1, ensure_ascii=False) + "\n").encode("utf-8") if changes else raw
    return result, [{"rule": rule, "count": count} for rule, count in sorted(changes.items())]


def customer_code(relative: str, raw: bytes) -> tuple[bytes, list[dict]]:
    """Apply a reviewed identifier rewrite to listed build-only source files."""
    rules = CODE_IDENTIFIER_REWRITES.get(relative)
    if not rules:
        return raw, []
    text, changes = raw.decode("utf-8"), []
    private = relative in PRIVATE_METADATA_REWRITES
    for before, after in rules.items():
        pattern = re.compile(rf"\b{re.escape(before)}\b")
        text, count = pattern.subn(after, text)
        if not count:
            raise ValueError(f"Stale customer code rewrite {before!r}: {relative}")
        if private:
            changes.append({"rule": "private_service_metadata", "before": "<internal service platform name>",
                            "after": after, "count": count})
        else:
            changes.append({"rule": "build_tool_identifier", "before": before, "after": after, "count": count})
    return text.encode("utf-8"), changes


def redact_machine_metadata(relative: str, raw: bytes, *, source_root: Path | None = None) -> tuple[bytes, list[str]]:
    """Redact only local process metadata in the reviewed historical handoff."""
    handoff = "evidence/lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json"
    if relative != handoff:
        return raw, []
    value = json.loads(raw)
    changes = []
    prefixes = [(str(source_root or ROOT), "<workshop-root>"), (str(Path.home()), "<user-profile>")]

    def redact(text: str, field: str) -> str:
        for prefix, label in prefixes:
            for variant in {prefix, prefix.replace("\\", "/")}:
                text, count = re.subn(re.escape(variant), lambda _: label, text, flags=re.IGNORECASE)
                if count:
                    changes.append(field)
        return text

    for index, job in enumerate(value.get("old_jobs", [])):
        for field in ("cwd", "command"):
            if isinstance(job.get(field), str):
                job[field] = redact(job[field], f"old_jobs[{index}].{field}")
        if isinstance(job.get("log_tail"), list):
            job["log_tail"] = [redact(line, f"old_jobs[{index}].log_tail[{number}]")
                               if isinstance(line, str) else line for number, line in enumerate(job["log_tail"])]
    result = (json.dumps(value, indent=2) + "\n").encode() if changes else raw
    return result, sorted(set(changes))


def pinned_encoder():
    """Require the same portable deflater for export and restoration."""
    instruction = ("Install the pinned restore dependency in your virtual environment: "
                   "python -m pip install -r setup/restore-requirements.txt")
    try:
        installed = package_metadata.version(ENCODER_PACKAGE)
        if installed != ENCODER_VERSION:
            raise RuntimeError(f"{ENCODER_PACKAGE}=={ENCODER_VERSION} is required; found {installed}. {instruction}")
        from zlib_ng import zlib_ng
    except (package_metadata.PackageNotFoundError, ImportError):
        raise RuntimeError(f"{ENCODER_PACKAGE}=={ENCODER_VERSION} is required. {instruction}") from None
    return zlib_ng


def gzip_encoder_runtime() -> dict[str, str]:
    """Record the pinned package and library; Python's builtin zlib is unused."""
    backend = pinned_encoder()
    return {"python": platform.python_version(), "python_implementation": platform.python_implementation(),
            "system": platform.system(), "machine": platform.machine(),
            "package": ENCODER_PACKAGE, "package_version": ENCODER_VERSION,
            "zlib_ng_runtime": backend.ZLIBNG_RUNTIME_VERSION,
            "zlib_compatibility_version": backend.ZLIB_RUNTIME_VERSION,
            "requirement": "Use the pinned zlib-ng package and matching library; exact original container SHA-256 is always verified."}


def private_identifiers(source: Path) -> dict[str, str]:
    """Read only known connection identifiers, without returning credential values."""
    names = {"AZURE_TENANT_ID", "ARM_TENANT_ID", "AZURE_SUBSCRIPTION_ID", "ARM_SUBSCRIPTION_ID",
             "FOUNDRY_ACCOUNT_NAME", "FOUNDRY_PROJECT_NAME"}
    values = {key: os.environ.get(key, "") for key in names}
    values["LOCAL_USER_PROFILE"] = str(Path.home())
    if len(Path.home().name) >= 6:
        values["LOCAL_PROFILE_USERNAME"] = Path.home().name
    env_file = source / ".env"
    if env_file.is_file():
        no_links(env_file, source)
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            key, separator, value = line.strip().partition("=")
            if separator and key in names:
                value = value.strip()
                if value.startswith(("\"", "'")):
                    value = value[1:].split(value[0], 1)[0]
                else:
                    value = value.split(" #", 1)[0].strip()
                if value:
                    values[key] = value
    environment_map = source / ".agents/coord/environment.json"
    if environment_map.is_file():
        no_links(environment_map, source)
        environments = json.loads(environment_map.read_text(encoding="utf-8-sig"))["environments"]
        for index, environment in enumerate(environments, start=1):
            for key in ("tenant_id", "subscription_id"):
                value = environment.get(key)
                if isinstance(value, str) and value:
                    values[f"MAPPED_{key.upper()}_{index}"] = value
    return {key: value for key, value in values.items() if len(value) >= 4
            and not value.startswith(("<", "${"))}


def confidentiality_check(relative: str, raw: bytes, identifiers: dict[str, str]) -> list[dict]:
    """Reject mapped tenant/account identifiers, including in compressed text.

    Job and deployment IDs are permitted. No blanket GUID rule is used.
    Error messages identify the file and category, never the private value.
    """
    safe_name = relative
    for value in identifiers.values():
        safe_name = re.sub(re.escape(value), "<redacted>", safe_name, flags=re.IGNORECASE)
    logical = relative[:-3] if relative.lower().endswith(".gz") else relative
    if PRIVATE_PREVIEW_PATH.search(relative) or PRIVATE_PREVIEW_PATH.search(logical):
        raise ValueError(f"Private preview file name in customer copy: {safe_name}")
    if relative.lower().endswith(".gz"):
        try:
            raw = gzip.decompress(raw)
        except (OSError, EOFError):
            raise ValueError(f"Unreadable gzip artifact: {safe_name}") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return []
    folded = text.replace("\\\\", "\\").casefold()
    for category, value in identifiers.items():
        if value.casefold() in folded:
            raise ValueError(f"Private {category} identifier in customer file: {safe_name}")
    guid = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    patterns = []
    if "/subscriptions/" in folded:
        patterns.append(rf"/subscriptions/(?P<identifier>{guid})")
    if any(key in folded for key in ("tenant_id", "subscription_id", "tenantid", "subscriptionid")):
        patterns.append(rf"[\"']?(?:tenant_id|subscription_id|tenantId|subscriptionId)[\"']?\s*[:=]\s*[\"']?(?P<identifier>{guid})")
    exceptions = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            if ("/tests/" in relative and relative.endswith(".py")
                    and match.group("identifier") == "00000000-0000-0000-0000-000000000000"):
                exceptions.append({"path": relative, "category": "all-zero GUID test sentinel"})
            else:
                raise ValueError(f"Tenant or subscription identifier in customer file: {safe_name}")
    if (any(host in folded for host in ("microsoft.sharepoint.com", "eng.ms", "dev.azure.com/microsoft"))
            and re.search(r"https?://[^\s\"'<>]*(?:microsoft\.sharepoint\.com|eng\.ms|dev\.azure\.com/microsoft)/", text, re.IGNORECASE)):
        raise ValueError(f"Microsoft-internal URL in customer file: {safe_name}")
    if relative != "scripts/scan_publish.mjs":
        decoded = decoded_json_text(logical, text)
        if (PRIVATE_PREVIEW_MARKERS.search(text) or PRIVATE_PREVIEW_MARKERS.search(text.replace("\\n", "\n"))
                or (decoded is not None and PRIVATE_PREVIEW_MARKERS.search(decoded))):
            raise ValueError(f"Private preview marker in customer file: {safe_name}")
    return exceptions


def canonical_gzip(payload: bytes) -> bytes:
    """Encode fixed gzip framing with a portable, pinned raw-DEFLATE backend."""
    backend = pinned_encoder()
    compressor = backend.compressobj(9, backend.DEFLATED, -15, 8, backend.Z_DEFAULT_STRATEGY)
    header = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff"
    return (header + compressor.compress(payload) + compressor.flush()
            + struct.pack("<II", backend.crc32(payload), len(payload) & 0xffffffff))


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_MAGIC = b"PXP1"
PNG_ENCODING = "png-pillow-pixels-v1"
PNG_MAX_PIXEL_BYTES = 64 * 1024 * 1024
PNG_MAX_DIMENSION = 16_384
PNG_MAX_RECIPE_BYTES = 1024 * 1024
PNG_MAX_CHUNKS = 4096
PNG_MAX_PNG_BYTES = 128 * 1024 * 1024
PNG_MAX_PAYLOAD_BYTES = 8 + PNG_MAX_RECIPE_BYTES + PNG_MAX_PIXEL_BYTES
PNG_MODES = {"RGB": (2, 3), "RGBA": (6, 4)}
PNG_RECIPE_KEYS = {"encoding", "encoder", "mode", "size", "compress_level", "optimize",
               "chunks", "pixel_bytes", "pixel_sha256", "png_bytes", "png_sha256"}


def png_sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def png_encoder_identity() -> dict:
    try:
        from PIL import Image, features
    except ImportError:
        raise RuntimeError("Install setup/restore-requirements.txt before PNG reconstruction") from None
    if package_metadata.version("pillow") != "13.0.0" or Image.__version__ != "13.0.0":
        raise RuntimeError("This candidate requires Pillow==13.0.0")
    return {"pillow": Image.__version__, "zlib": features.version("zlib"),
            "zlib_ng": features.version("zlib_ng")}


def _png_integer(value, minimum: int, maximum: int, label: str) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("Invalid " + label)
    return value


def _png_digest(value, label: str) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError("Invalid " + label)
    return value


def _png_dimensions(mode, size) -> tuple[int, int, int]:
    if type(mode) is not str or mode not in PNG_MODES or type(size) is not list or len(size) != 2:
        raise ValueError("Unsupported image mode or dimensions")
    width = _png_integer(size[0], 1, PNG_MAX_DIMENSION, "width")
    height = _png_integer(size[1], 1, PNG_MAX_DIMENSION, "height")
    count = width * height * PNG_MODES[mode][1]
    if count > PNG_MAX_PIXEL_BYTES:
        raise ValueError("Pixel buffer exceeds candidate bound")
    return width, height, count


def _png_chunk(raw: bytes) -> tuple[bytes, bytes, int]:
    if len(raw) < 12 or len(raw) > PNG_MAX_PNG_BYTES:
        raise ValueError("Invalid chunk size")
    size = struct.unpack_from(">I", raw)[0]
    if size + 12 != len(raw):
        raise ValueError("Chunk length differs")
    kind, body = raw[4:8], raw[8:-4]
    if re.fullmatch(b"[A-Za-z]{4}", kind) is None or not 65 <= kind[2] <= 90:
        raise ValueError("Invalid PNG chunk type")
    expected_crc = struct.unpack_from(">I", raw, len(raw) - 4)[0]
    if binascii.crc32(raw[4:-4]) & 0xffffffff != expected_crc:
        raise ValueError("PNG chunk CRC differs")
    return kind, body, size


def _png_layout(records) -> tuple[str, list[int], int, int]:
    if not 3 <= len(records) <= PNG_MAX_CHUNKS:
        raise ValueError("Invalid chunk count")
    if records[0][0] != b"IHDR" or records[0][2] != 13:
        raise ValueError("PNG must begin with one 13-byte IHDR")
    width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", records[0][1])
    if depth != 8 or color not in {2, 6} or compression != 0 or filtering != 0 or interlace != 0:
        raise ValueError("Unsupported PNG header")
    mode = "RGB" if color == 2 else "RGBA"
    size = [width, height]
    _png_dimensions(mode, size)
    seen_idat = False
    idat_closed = False
    seen_palette = False
    idat_bytes = 0
    png_bytes = 8
    for index, (kind, body, length) in enumerate(records):
        png_bytes += length + 12
        if png_bytes > PNG_MAX_PNG_BYTES:
            raise ValueError("PNG total exceeds candidate bound")
        if kind in {b"acTL", b"fcTL", b"fdAT"}:
            raise ValueError("Animated PNG is unsupported")
        if kind == b"IHDR":
            if index != 0 or length != 13:
                raise ValueError("Duplicate or misplaced IHDR")
        elif kind == b"IDAT":
            if idat_closed:
                raise ValueError("IDAT chunks are not contiguous")
            seen_idat = True
            idat_bytes += length
        elif kind == b"IEND":
            if length != 0 or index != len(records) - 1 or not seen_idat:
                raise ValueError("Invalid IEND position or size")
            idat_closed = True
        elif kind == b"PLTE":
            if seen_palette or seen_idat or length == 0 or length > 768 or length % 3:
                raise ValueError("Invalid palette chunk")
            seen_palette = True
        else:
            if not kind[0] & 32:
                raise ValueError("Unknown critical PNG chunk")
            if seen_idat:
                idat_closed = True
    if records[-1][0] != b"IEND" or idat_bytes <= 0:
        raise ValueError("Missing PNG data or end marker")
    return mode, size, idat_bytes, png_bytes


def parse_png(raw: bytes) -> tuple[list[dict], bytes, str, list[int]]:
    if type(raw) is not bytes or len(raw) > PNG_MAX_PNG_BYTES or not raw.startswith(PNG_SIGNATURE):
        raise ValueError("Invalid PNG framing or total size")
    chunks, records, streams = [], [], []
    position = 8
    while position < len(raw):
        if len(records) >= PNG_MAX_CHUNKS or len(raw) - position < 12:
            raise ValueError("PNG has too many or truncated chunks")
        length = struct.unpack_from(">I", raw, position)[0]
        if length > PNG_MAX_PNG_BYTES or position + length + 12 > len(raw):
            raise ValueError("Truncated or oversized PNG chunk")
        chunk = raw[position:position + length + 12]
        kind, body, _ = _png_chunk(chunk)
        records.append((kind, body, length))
        if kind == b"IDAT":
            streams.append(body)
            chunks.append({"idat_bytes": length, "crc": chunk[-4:].hex()})
        else:
            chunks.append({"verbatim": base64.b64encode(chunk).decode("ascii")})
        position += length + 12
    mode, size, idat_bytes, png_bytes = _png_layout(records)
    stream = b"".join(streams)
    if len(stream) != idat_bytes or png_bytes != len(raw):
        raise ValueError("PNG layout total differs")
    return chunks, stream, mode, size


def _png_unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate recipe object key")
        result[key] = value
    return result


def _png_invalid_number(value):
    raise ValueError("Unsupported recipe number")


def _png_recipe_chunks(chunks) -> tuple[list[tuple], str, list[int], int, int]:
    if type(chunks) is not list or not 3 <= len(chunks) <= PNG_MAX_CHUNKS:
        raise ValueError("Invalid recipe chunk count")
    records, prepared = [], []
    for item in chunks:
        if type(item) is not dict:
            raise ValueError("Invalid recipe chunk")
        if set(item) == {"verbatim"}:
            if type(item["verbatim"]) is not str:
                raise ValueError("Invalid verbatim chunk encoding")
            try:
                raw = base64.b64decode(item["verbatim"], validate=True)
            except (binascii.Error, ValueError):
                raise ValueError("Invalid verbatim chunk base64") from None
            kind, body, size = _png_chunk(raw)
            if kind == b"IDAT":
                raise ValueError("IDAT must use its explicit recipe")
            records.append((kind, body, size))
            prepared.append(("verbatim", raw))
        elif set(item) == {"idat_bytes", "crc"}:
            size = _png_integer(item["idat_bytes"], 0, PNG_MAX_PNG_BYTES, "IDAT size")
            crc = item["crc"]
            if type(crc) is not str or re.fullmatch(r"[0-9a-f]{8}", crc) is None:
                raise ValueError("Invalid IDAT CRC")
            records.append((b"IDAT", None, size))
            prepared.append(("idat", size, bytes.fromhex(crc)))
        else:
            raise ValueError("Unknown recipe chunk fields")
    mode, size, idat_bytes, png_bytes = _png_layout(records)
    return prepared, mode, size, idat_bytes, png_bytes


def _png_pixel_png(mode: str, size: list[int], pixels: bytes, level: int) -> bytes:
    from PIL import Image
    with Image.frombytes(mode, tuple(size), pixels) as image:
        sink = io.BytesIO()
        image.save(sink, format="PNG", compress_level=level, optimize=False)
    return sink.getvalue()


def decode_png(payload: bytes) -> bytes:
    """Decode only a bounded encoded recipe; identity is a separate caller choice."""
    if (type(payload) is not bytes or not 8 <= len(payload) <= PNG_MAX_PAYLOAD_BYTES
            or payload[:4] != PNG_MAGIC):
        raise ValueError("Invalid PNG recipe framing")
    length = struct.unpack_from(">I", payload, 4)[0]
    if not 1 <= length <= PNG_MAX_RECIPE_BYTES or length + 8 > len(payload):
        raise ValueError("Invalid recipe length")
    try:
        recipe = json.loads(payload[8:8 + length].decode("utf-8"), object_pairs_hook=_png_unique_object,
                            parse_float=_png_invalid_number, parse_constant=_png_invalid_number)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("Unreadable PNG recipe") from exc
    if type(recipe) is not dict or set(recipe) != PNG_RECIPE_KEYS or recipe["encoding"] != PNG_ENCODING:
        raise ValueError("Unknown PNG recipe schema")
    runtime = recipe["encoder"]
    if (type(runtime) is not dict or set(runtime) != {"pillow", "zlib", "zlib_ng"}
            or runtime != png_encoder_identity()):
        raise ValueError("Pinned PNG encoder identity differs")
    mode, size = recipe["mode"], recipe["size"]
    _, _, pixel_bytes = _png_dimensions(mode, size)
    if _png_integer(recipe["pixel_bytes"], 1, PNG_MAX_PIXEL_BYTES, "pixel byte count") != pixel_bytes:
        raise ValueError("Pixel byte count differs from dimensions")
    level = _png_integer(recipe["compress_level"], 0, 9, "compression level")
    if level not in {6, 9} or recipe["optimize"] is not False:
        raise ValueError("Unsupported PNG encoder settings")
    png_bytes = _png_integer(recipe["png_bytes"], 1, PNG_MAX_PNG_BYTES, "PNG byte count")
    _png_digest(recipe["pixel_sha256"], "pixel hash")
    _png_digest(recipe["png_sha256"], "PNG hash")
    prepared, chunk_mode, chunk_size, idat_bytes, chunk_total = _png_recipe_chunks(recipe["chunks"])
    if chunk_mode != mode or chunk_size != size or chunk_total != png_bytes:
        raise ValueError("Recipe and IHDR or chunk totals differ")
    if len(payload) != 8 + length + pixel_bytes:
        raise ValueError("Recipe pixel payload length differs")
    pixels = payload[8 + length:]
    if png_sha256(pixels) != recipe["pixel_sha256"]:
        raise ValueError("Pixel payload hash differs")
    _, stream, _, _ = parse_png(_png_pixel_png(mode, size, pixels, level))
    if len(stream) != idat_bytes:
        raise ValueError("Reconstructed IDAT length differs")
    restored, offset = bytearray(PNG_SIGNATURE), 0
    for item in prepared:
        if item[0] == "verbatim":
            restored.extend(item[1])
        else:
            count, crc = item[1:]
            restored.extend(struct.pack(">I", count) + b"IDAT" + stream[offset:offset + count] + crc)
            offset += count
    raw = bytes(restored)
    if len(raw) != png_bytes or offset != len(stream) or png_sha256(raw) != recipe["png_sha256"]:
        raise ValueError("Whole original PNG bytes differ")
    # Validate reconstructed CRCs and complete framing independently of hashes.
    parse_png(raw)
    return raw


def encode_png(raw: bytes) -> tuple[bytes, str]:
    """Return a verified exact candidate, or untouched identity bytes."""
    runtime = png_encoder_identity()  # Missing dependencies are not source fallbacks.
    from PIL import Image
    try:
        chunks, original_stream, mode, size = parse_png(raw)
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as original:
                if getattr(original, "is_animated", False) or getattr(original, "n_frames", 1) != 1:
                    return raw, "identity"
                original.load()
                if original.mode != mode or list(original.size) != size:
                    return raw, "identity"
                pixels = original.tobytes()
        if len(pixels) != _png_dimensions(mode, size)[2]:
            return raw, "identity"
        for level in (6, 9):
            _, stream, _, _ = parse_png(_png_pixel_png(mode, size, pixels, level))
            if stream != original_stream:
                continue
            recipe = {"encoding": PNG_ENCODING, "encoder": runtime, "mode": mode, "size": size,
                      "compress_level": level, "optimize": False, "chunks": chunks,
                      "pixel_bytes": len(pixels), "pixel_sha256": png_sha256(pixels),
                      "png_bytes": len(raw), "png_sha256": png_sha256(raw)}
            metadata = json.dumps(recipe, separators=(",", ":"), sort_keys=True).encode("utf-8")
            if len(metadata) > PNG_MAX_RECIPE_BYTES:
                return raw, "identity"
            payload = PNG_MAGIC + struct.pack(">I", len(metadata)) + metadata + pixels
            if decode_png(payload) != raw:
                raise ValueError("Candidate admission did not reconstruct exact original bytes")
            return payload, PNG_ENCODING
    except (ValueError, OSError, SyntaxError, OverflowError, struct.error,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        return raw, "identity"
    return raw, "identity"


def restore_png(payload: bytes, encoding: str) -> bytes:
    if encoding == "identity":
        return payload
    if encoding == PNG_ENCODING:
        return decode_png(payload)
    raise ValueError("Unknown PNG candidate encoding")


PNG_MINIMUM_RUNTIMES = {"windows-arm64-py312", "windows-arm64-py314", "windows-x64-py312"}
PNG_KNOWN_RUNTIMES = PNG_MINIMUM_RUNTIMES | {
    "windows-x64-py314",
    "linux-x64-py312", "linux-x64-py314", "macos-arm64-py312", "macos-arm64-py314"}
PNG_RESTORE_REQUIREMENTS = b"# Exact gzip and PNG reconstruction before workshop setup.\nzlib-ng==1.1.0\npillow==13.0.0\n"


def validate_png_proof(raw: bytes, expected_sha256: str) -> dict:
    """Validate an explicitly pinned proof matrix; identity fallbacks are not proofs."""
    _png_digest(expected_sha256, "proof matrix hash")
    if len(raw) > PNG_MAX_RECIPE_BYTES or sha256(raw) != expected_sha256:
        raise ValueError("PNG proof matrix size or hash differs")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_png_unique_object)
    keys = {"schema_version", "encoding", "proof_kind", "supported_runtimes", "runtimes", "common_original_sha256"}
    if (type(value) is not dict or set(value) != keys or type(value["schema_version"]) is not int
            or value["schema_version"] != 1 or value["encoding"] != PNG_ENCODING
            or value["proof_kind"] != "whole-original-png-byte-exact"):
        raise ValueError("Unknown PNG proof matrix schema")
    supported = value["supported_runtimes"]
    if (type(supported) is not list or any(type(item) is not str for item in supported)
            or len(supported) != len(set(supported)) or not PNG_MINIMUM_RUNTIMES <= set(supported)
            or not set(supported) <= PNG_KNOWN_RUNTIMES or type(value["runtimes"]) is not dict
            or set(value["runtimes"]) != set(supported)):
        raise ValueError("Incomplete or unknown supported PNG restore runtimes")
    current_encoder = png_encoder_identity()
    common = None
    for runtime in supported:
        row = value["runtimes"][runtime]
        if (type(row) is not dict or set(row) != {"status", "receipt_sha256", "helper_sha256", "encoder", "verified_original_sha256"}
                or row["status"] != "passed" or row["encoder"] != current_encoder):
            raise ValueError("PNG runtime proof is incomplete or uses a different encoder")
        _png_digest(row["receipt_sha256"], "runtime proof receipt hash")
        _png_digest(row["helper_sha256"], "runtime proof helper hash")
        hashes = row["verified_original_sha256"]
        if type(hashes) is not list or len(hashes) > 10_000:
            raise ValueError("Invalid runtime PNG proof inventory")
        verified = {_png_digest(item, "proved PNG hash") for item in hashes}
        common = verified if common is None else common & verified
    declared = value["common_original_sha256"]
    if type(declared) is not list or len(declared) > 10_000:
        raise ValueError("Invalid common PNG proof inventory")
    declared_set = {_png_digest(item, "common PNG hash") for item in declared}
    if not declared_set or len(declared_set) != len(declared) or declared_set != common:
        raise ValueError("Common PNG proofs must be the nonempty exact runtime intersection")
    return {"matrix_sha256": expected_sha256, "matrix_bytes": len(raw),
            "matrix_document": raw.decode("utf-8"), "supported_runtimes": sorted(supported),
            "common_original_sha256": sorted(common), "encoder": current_encoder}


def png_restore_runtime_id() -> str:
    system = {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}.get(platform.system(), "unknown")
    build = sysconfig.get_platform().lower().replace("_", "-")
    if system == "windows":
        # platform.machine() describes the host on ARM64 Windows even when this
        # interpreter is x64. The interpreter's build platform is the proof key.
        machine = {"win-amd64": "x64", "win-arm64": "arm64"}.get(build, "unknown")
    else:
        compiled = str(sysconfig.get_config_var("MULTIARCH") or build).lower().replace("_", "-")
        machine = ("x64" if re.search(r"(?:^|-)x86-64(?:-|$)", compiled) else
                   "arm64" if re.search(r"(?:^|-)(?:arm64|aarch64)(?:-|$)", compiled) else "unknown")
    return f"{system}-{machine}-py{sys.version_info.major}{sys.version_info.minor}"


def png_stage_files(delivered: dict, originals: dict, transformations: dict, provenance: dict, proof: dict):
    """Create stage-3-only bootstrap derivatives, preserving older source bytes."""
    files, changes, origins = dict(delivered), dict(transformations), dict(provenance)
    requirement = "setup/restore-requirements.txt"
    if files.get(requirement) != PNG_RESTORE_REQUIREMENTS:
        old = originals.get(requirement)
        if old is None:
            raise ValueError("Pinned source must contain its restore requirement for provenance")
        saved = f"{PROVENANCE}/{requirement}.original"
        if saved in files:
            raise ValueError("Restore requirement provenance path collision")
        files[saved], origins[saved], files[requirement] = old, requirement, PNG_RESTORE_REQUIREMENTS
        changes[requirement] = {"kind": "versioned_restore_requirements", "source_sha256": sha256(old),
            "delivered_sha256": sha256(PNG_RESTORE_REQUIREMENTS), "original_copy": saved,
            "reason": "Pinned dependencies for the explicit exact PNG archive representation."}
    unproved = [name for name in ("linux-x64", "macos-arm64")
                if not any(runtime.startswith(name + "-") for runtime in proof["supported_runtimes"])]
    scope = ("\nPNG reconstruction was verified on: " + ", ".join(proof["supported_runtimes"]) + ". "
             "Use one of these runtimes to restore this copy. Install the pinned restore requirements, "
             "including Pillow==13.0.0, before restoration. Other restore runtimes have not been proved. "
             + (", ".join(unproved) + ": UNVERIFIED and not supported in this packet. "
                "Restore on a declared Windows runtime, or use a stage 0, 1 or 2 packet that passes its size gate. " if unproved else "")
             + "\n\n")
    if "README.md" in files:
        generic = (b"On macOS or Linux, use `python3 -m venv .venv` and `.venv/bin/python` for the remaining commands. ")
        files["README.md"] = scope.encode("utf-8") + files["README.md"].replace(generic, b"")
        entry = dict(changes.get("README.md", {}))
        entry.update(delivered_sha256=sha256(files["README.md"]), png_restore_runtimes=proof["supported_runtimes"])
        changes["README.md"] = entry
    return files, changes, origins, scope


def archive_payload(relative: str, raw: bytes, *, png_allowed: bool = False) -> tuple[bytes, str]:
    """Expose deterministic gzip payloads to XZ's cross-file compression.

    Reconstruction is used only when this exact encoder reproduces the entire
    original container. Other gzip headers and encodings remain verbatim.
    """
    if png_allowed and relative.lower().endswith(".png"):
        return encode_png(raw)
    if relative.lower().endswith(".gz"):
        decoded = gzip.decompress(raw)
        if canonical_gzip(decoded) == raw:
            return decoded, "gzip-mtime0-level9"
    return raw, "identity"


def restore_payload(payload: bytes, encoding: str) -> bytes:
    if encoding == "identity":
        return payload
    if encoding == "gzip-mtime0-level9":
        return canonical_gzip(payload)
    if encoding == PNG_ENCODING:
        return decode_png(payload)
    raise ValueError("Unknown archive payload encoding")


def rebase_markdown_links(raw: bytes, from_dir: str, to_dir: str) -> bytes:
    """Rewrite relative Markdown link targets written for from_dir so they resolve from to_dir."""
    def repl(match: re.Match) -> str:
        target = match.group(2)
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#|/)", target, re.I):
            return match.group(0)
        path, sep, rest = target.partition("#")
        resolved = posixpath.normpath(posixpath.join(from_dir, path))
        return f"{match.group(1)}{posixpath.relpath(resolved, to_dir)}{sep}{rest}{match.group(3)}"
    text = raw.decode("utf-8")
    return re.sub(r"(\]\(\s*<?)([^)\s>]+)(>?(?:\s+\"[^\"]*\")?\s*\))", repl, text).encode("utf-8")


def omit_internal_links(relative: str, raw: bytes, excluded: dict[str, str]) -> tuple[bytes, list[dict]]:
    """Keep visible text while removing links to task notes omitted from delivery.

    This is an explicit export-only transformation, recorded with both hashes.
    Public/evidence citations and notebook code cells are left unchanged.
    """
    if not relative.endswith((".md", ".ipynb")):
        return raw, []
    removed = Counter()
    pattern = re.compile(r"(?<!!)\[([^\]\n]+)\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")

    def replace(match):
        target = match.group(2) or match.group(3)
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            return match.group(0)
        value = unquote(url.path)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(ARCHIVED_FROM.get(relative, relative)), value))
        omitted_plan_section = (resolved == "docs/PLAN.md" and url.fragment
                                and (section := re.match(r"(\d+)-", url.fragment))
                                and int(section.group(1)) not in PLAN_SECTIONS)
        if (excluded.get(resolved) not in {"internal task documentation", "internal implementation plan"}
                and not omitted_plan_section):
            return match.group(0)
        removed[(target, resolved)] += 1
        return match.group(1) + " (internal build note omitted)"

    text = raw.decode("utf-8")
    if relative.endswith(".md"):
        transformed = pattern.sub(replace, text)
        result = transformed.encode("utf-8")
    else:
        notebook = json.loads(text)
        for cell in notebook.get("cells", []):
            if cell.get("cell_type") == "markdown":
                source = cell.get("source", "")
                text = "".join(source) if isinstance(source, list) else source
                transformed = pattern.sub(replace, text)
                cell["source"] = transformed.splitlines(keepends=True) if isinstance(source, list) else transformed
        result = (json.dumps(notebook, indent=1, ensure_ascii=False) + "\n").encode("utf-8") if removed else raw
    return result, [{"target": target, "resolved_path": resolved, "count": count}
                    for (target, resolved), count in sorted(removed.items())]


def reading_evidence(relative: str, raw: bytes) -> bytes:
    """Label missing build notes in reading copies of otherwise frozen reports.

    Apply this only to the disconnected preview. The full restore needs the
    original report and the exact references that its evidence receipts bind.
    """
    if not relative.startswith("evidence/") or not relative.endswith((".md", ".html")):
        return raw

    def omitted(uri: str) -> bool:
        parts = urlsplit(uri)
        if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
            return False
        target = posixpath.normpath(posixpath.join(posixpath.dirname(relative), unquote(parts.path)))
        return (target.startswith("docs/") and target.endswith(".md")
                and exclusion_reason(target) in {"internal task documentation", "internal implementation plan"})

    def label(match: re.Match) -> str:
        if not omitted(match["uri"]):
            return match[0]
        return match["label"] + " (build note omitted)"

    text = raw.decode("utf-8")
    if relative.endswith(".md"):
        text = re.sub(r"(?<!!)\[(?P<label>[^\]\n]+)\]\(\s*<?(?P<uri>[^)\s>]+)>?\s*\)", label, text)
    else:
        text = re.sub(r"""<a\s+href=(["'])(?P<uri>[^"']+)\1>(?P<label>.*?)</a>""",
                      label, text, flags=re.IGNORECASE | re.DOTALL)
    return re.sub(r"\bAgentBus\b", "BuildCoordinator", text).encode("utf-8")


def prepare_delivery(originals: dict[str, bytes], excluded: dict[str, str]) -> tuple[dict, dict, dict]:
    """Derive customer docs and rebind only known rendered-artifact hash maps."""
    delivered, transformations, provenance = {}, {}, {}
    for relative, original in originals.items():
        kind = "omitted_internal_document_links"
        if relative == "docs/PLAN.md":
            intermediate, kind = customer_plan(original), "customer_plan"
        else:
            intermediate = original
        historical_policy_omitted = False
        if relative == "evidence/SPEND.md":
            text = intermediate.decode("utf-8")
            revised = text.replace("Kapil's O6 raises", "The historical build authorization raised")
            revised = revised.replace("O6's", "the historical build's")
            if revised != text:
                intermediate = revised.encode("utf-8")
                kind = "historical_budget_labels"
                historical_policy_omitted = True
        intermediate, redacted_fields = redact_machine_metadata(relative, intermediate)
        if redacted_fields:
            kind = "private_machine_metadata_redaction"
        intermediate, coordination_changes = customer_coordination(relative, intermediate)
        if coordination_changes and kind != "customer_plan":
            kind = "customer_data_readme" if relative.startswith("data/") else "customer_coordination_prose"
        intermediate, code_changes = customer_code(relative, intermediate)
        if code_changes:
            kind = "customer_code_identifiers"
        raw, removed = omit_internal_links(relative, intermediate, excluded)
        delivered[relative] = raw
        if raw != original:
            transformations[relative] = {"kind": kind,
                "source_sha256": sha256(original), "delivered_sha256": sha256(raw),
                "removed_targets": removed,
                "replacement": "Visible label followed by '(internal build note omitted)'"}
            if relative == "docs/PLAN.md":
                transformations[relative]["retained_sections"] = sorted(PLAN_SECTIONS)
            elif relative == "data/README.md":
                transformations[relative]["named_roles_rewritten"] = "Set author, independent reviewer and training-data author; sealing and agent-written/not-human-gold limits retained."
            if coordination_changes:
                transformations[relative]["coordination_changes"] = coordination_changes
            if code_changes:
                transformations[relative]["code_changes"] = code_changes
                if relative in PRIVATE_METADATA_REWRITES:
                    transformations[relative]["original_copy_omitted_reason"] = "Contains an internal service platform name in model metadata; original remains only in the source repository. Every other field is unchanged."
            if redacted_fields:
                transformations[relative]["redacted_fields"] = redacted_fields
                transformations[relative]["original_copy_omitted_reason"] = "Contains private local machine paths; original remains only in the source repository. Model observations are unchanged."
            if historical_policy_omitted:
                transformations[relative]["original_copy_omitted_reason"] = "Contains internal policy labels and named personal approval instructions; original remains in source history. All numeric spending observations and reservations are unchanged."
    archive_readme = "evidence/round2/preparation/forecast-before-F410/README.md"
    archive_markdown = str(PurePosixPath(archive_readme).parent / "evaluation-forecast.md")
    archive_json = str(PurePosixPath(archive_readme).parent / "evaluation-forecast.json")
    if archive_readme in originals and archive_markdown in transformations:
        # The derivative lives two folders below its original; rebase its relative links so they resolve.
        delivered[archive_markdown] = rebase_markdown_links(
            delivered[archive_markdown], "evidence/round2", posixpath.dirname(archive_markdown))
        transformations[archive_markdown]["delivered_sha256"] = sha256(delivered[archive_markdown])
        transformations[archive_markdown]["links_rebased_from"] = "evidence/round2/evaluation-forecast.md"
        original_path = f"{PROVENANCE}/{archive_markdown}.original"
        original_link = posixpath.relpath(original_path, posixpath.dirname(archive_readme))
        text = ("# Historical forecast archive\n\n"
                "This folder preserves the forecast before the F410 citation correction.\n"
                "The displayed Markdown is a customer derivative: unavailable internal\n"
                "build-note links were replaced with visible text. The original Markdown\n"
                f"bytes remain in the [labelled original]({original_link}). The JSON bytes\n"
                "are unchanged. The original archive README is also retained as labelled\n"
                "provenance; its historical immutable-byte statement refers to the originals.\n\n"
                "Use the [current forecast](../../evaluation-forecast.md), its\n"
                "[calculation](../../evaluation-forecast.json), the\n"
                "[separate-window amendment](../../managed-window-forecast.md), and the\n"
                "[current allowance](../../allowance.json) for current planning.\n\n"
                "| File | SHA-256 |\n|---|---|\n"
                f"| [Original Markdown]({original_link}) | `{sha256(originals[archive_markdown])}` |\n"
                f"| Displayed `evaluation-forecast.md` | `{sha256(delivered[archive_markdown])}` |\n"
                f"| Original `evaluation-forecast.json` | `{sha256(originals[archive_json])}` |\n\n"
                "The allowance retains the original JSON archive hash. Do not change the\n"
                "labelled originals to make a link scan appear clean. The displayed\n"
                "Markdown's relative links were rebased from its original location,\n"
                "`evidence/round2/evaluation-forecast.md`, so they resolve from this folder.\n")
        delivered[archive_readme] = text.encode()
        transformations[archive_readme] = {"kind": "historical_archive_display_index",
            "source_sha256": sha256(originals[archive_readme]), "delivered_sha256": sha256(delivered[archive_readme]),
            "original_markdown": original_path, "original_json_unchanged": True}
    changed_reports = {path for path in transformations if path.startswith("evidence/")}
    for relative, original in originals.items():
        if not relative.startswith("evidence/") or not relative.endswith("/manifest.json"):
            continue
        value = json.loads(original)
        updates = []
        for field in ("artifacts_sha256", "files"):
            mapping = value.get(field)
            if not isinstance(mapping, dict):
                continue
            for target, binding in mapping.items():
                if not isinstance(target, str):
                    continue
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(relative), target))
                if resolved not in changed_reports:
                    continue
                old = binding if isinstance(binding, str) else binding.get("sha256") if isinstance(binding, dict) else None
                if old != sha256(originals[resolved]):
                    raise ValueError(f"Original artifact binding is stale before export: {relative} -> {target}")
                new = sha256(delivered[resolved])
                if isinstance(binding, str):
                    mapping[target] = new
                else:
                    binding["sha256"] = new
                updates.append({"field": field, "path": target, "source_sha256": old, "delivered_sha256": new})
        if updates:
            raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")
            delivered[relative] = raw
            transformations[relative] = {"kind": "delivery_artifact_hash_bindings",
                "source_sha256": sha256(original), "delivered_sha256": sha256(raw), "bindings": updates}
            changed_reports.add(relative)
    # Preserve original evidence bytes as explicitly labelled historical
    # provenance, not as current reports or executable source files.
    for relative in sorted(changed_reports):
        if transformations[relative].get("original_copy_omitted_reason"):
            continue
        path = f"{PROVENANCE}/{relative}.original"
        delivered[path] = originals[relative]
        provenance[path] = relative
        transformations[relative]["original_copy"] = path
    return delivered, transformations, provenance


def archived_link_targets(delivered: dict[str, bytes], files: dict, rebased: frozenset = frozenset()) -> list[dict]:
    """List guide/report links and images that become available after restore.

    An archived copy whose displayed links were rebased resolves from its own folder;
    only a byte-preserved archive resolves from the folder it was archived from.
    """
    pattern = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
    result = []
    for relative, raw in sorted(delivered.items()):
        if relative.endswith(".md"):
            texts = [raw.decode("utf-8")]
        elif relative.endswith(".ipynb"):
            texts = ["".join(cell.get("source", [])) for cell in json.loads(raw).get("cells", [])
                     if cell.get("cell_type") == "markdown"]
        else:
            continue
        seen = set()
        for text in texts:
            for match in pattern.finditer(text):
                target = match.group(1) or match.group(2)
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path:
                    continue
                base = relative if relative in rebased else ARCHIVED_FROM.get(relative, relative)
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(base), unquote(url.path)))
                if files.get(resolved, {}).get("storage") == "archive" and (target, resolved) not in seen:
                    result.append({"guide": relative, "target": target, "restored_path": resolved})
                    seen.add((target, resolved))
    return result


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8", newline="\n")


def directory_size(root: Path) -> int:
    return sum(path.stat().st_size for path in root.rglob("*") if path.is_file())


def finish_report(destination: Path, report: dict) -> None:
    """Include this receipt's own bytes in the strict delivery-size total."""
    for _ in range(12):
        write_json(destination / REPORT, report)
        actual = directory_size(destination)
        expanded = actual + report["archive"]["expanded_bytes"]
        headroom = MAX_DELIVERY_BYTES - actual
        status = "complete" if actual < MAX_DELIVERY_BYTES else "too_large"
        if (report.get("delivered_bytes") == actual
                and report.get("expanded_bytes") == expanded and report.get("status") == status
                and report.get("headroom_bytes") == headroom):
            return
        report.update(delivered_bytes=actual, expanded_bytes=expanded, headroom_bytes=headroom, status=status)
    raise RuntimeError("Could not stabilize export size receipt")


def export_copy(source: Path, destination: Path, *, revision: str | None = None,
                archive_stage: int | None = None, png_proof_matrix: Path | None = None,
                png_proof_sha256: str | None = None) -> dict:
    if archive_stage is not None and (type(archive_stage) is not int or archive_stage not in {0, 1, 2}):
        raise ValueError("Unknown archive stage")
    source = source.absolute()
    no_links(source, Path(source.anchor))
    source = source.resolve()
    destination = destination.absolute()
    no_links(destination, Path(destination.anchor))
    destination = destination.resolve()
    if destination == source or source.is_relative_to(destination):
        raise ValueError("Destination cannot be the source or one of its ancestors")
    if destination.exists():
        raise FileExistsError("Destination already exists; choose a new folder")
    stop_switch = check_stop_switch(source)
    pinned_encoder()
    png_proof = None
    png_proof_reason = "Stage 3 requires an explicit complete --png-proof-matrix and --png-proof-sha256."
    if png_proof_matrix is not None or png_proof_sha256 is not None:
        try:
            if png_proof_matrix is None or png_proof_sha256 is None:
                raise ValueError("Both PNG proof arguments are required")
            matrix_path = png_proof_matrix.resolve()
            if not matrix_path.is_relative_to(source):
                raise ValueError("PNG proof matrix must belong to this source repository")
            no_links(matrix_path, source)
            if matrix_path.stat().st_size > PNG_MAX_RECIPE_BYTES:
                raise ValueError("PNG proof matrix exceeds its size bound")
            png_proof = validate_png_proof(matrix_path.read_bytes(), png_proof_sha256)
        except (OSError, ValueError, RuntimeError, ImportError, KeyError, TypeError, RecursionError) as exc:
            png_proof_reason = ("Stage 3 skipped: PNG proof matrix is unavailable or incomplete "
                                f"({type(exc).__name__}). Supply a complete matrix and its SHA-256; no PNG was certified.")
    capture_started_at = datetime.now(UTC).isoformat(timespec="seconds")
    source_revision = None
    if revision is not None:
        source_revision, originals, excluded = committed_files(source, revision)
    else:
        selected, excluded = tracked_files(source)
        # Working-tree mode captures each file separately over this interval.
        # Revision mode instead reads only the resolved commit's exact blobs.
        originals = {}
        for relative in selected:
            path = source / relative
            no_links(path, source)
            raw = path.read_bytes()
            if sha256(path.read_bytes()) != sha256(raw):
                raise RuntimeError(f"Source changed while its file was captured; retry: {relative}")
            originals[relative] = raw
    if not originals:
        raise ValueError("No customer files are tracked")
    captured_at = datetime.now(UTC).isoformat(timespec="seconds")
    delivered, transformations, provenance = prepare_delivery(originals, excluded)
    bootstrap = "scripts/customer_copy.py"
    if Path(__file__).read_bytes() != EXPORTER_SOURCE_BYTES:
        raise RuntimeError("Exporter source changed after it was loaded; retry with a stable exporter")
    if bootstrap in originals and delivered[bootstrap] != EXPORTER_SOURCE_BYTES:
        original_path = f"{PROVENANCE}/{bootstrap}.original"
        if original_path in delivered:
            raise ValueError("Bootstrap provenance path collision")
        delivered[original_path] = originals[bootstrap]
        provenance[original_path] = bootstrap
        delivered[bootstrap] = EXPORTER_SOURCE_BYTES
        transformations[bootstrap] = {"kind": "versioned_restore_bootstrap",
            "source_sha256": sha256(originals[bootstrap]), "delivered_sha256": EXPORTER_SOURCE_SHA256,
            "original_copy": original_path,
            "reason": "The pinned workshop source is unchanged; this explicit exporter derivative restores the selected archive format."}
    identifiers = private_identifiers(source)
    scan_exceptions = []
    for relative, raw in delivered.items():
        scan_exceptions.extend(confidentiality_check(relative, raw, identifiers))
    if CONTENTS in delivered:
        raise ValueError("The generated contents path already exists in the source")
    if "README.md" in delivered:
        delivered["README.md"] = delivery_readme(delivered["README.md"])
        entry = transformations.setdefault("README.md", {"kind": "restore_first_entry_point",
            "source_sha256": sha256(originals["README.md"])})
        entry.update(delivered_sha256=sha256(delivered["README.md"]), restore_first_commands=True)
    stages = [archive_stage] if archive_stage is not None else [0, 1, 2, 3]
    attempts = []
    for stage in stages:
        check_stop_switch(source)
        stage_files, stage_changes, stage_origins = dict(delivered), transformations, provenance
        runtime_note = ""
        if stage == 3:
            if png_proof is None:
                raise ValueError(png_proof_reason)
            stage_files, stage_changes, stage_origins, runtime_note = png_stage_files(
                delivered, originals, transformations, provenance, png_proof)
        stage_files[CONTENTS] = runtime_note.encode("utf-8") + contents_index(stage_files, stage)
        if stage == 3:
            for name in ("README.md", "setup/restore-requirements.txt",
                         f"{PROVENANCE}/setup/restore-requirements.txt.original"):
                if name in stage_files:
                    confidentiality_check(name, stage_files[name], identifiers)
        confidentiality_check(CONTENTS, stage_files[CONTENTS], identifiers)
        report = _write_export(destination, originals, excluded, stage_files, stage_changes,
            stage_origins, identifiers, scan_exceptions, capture_started_at, captured_at,
            source_revision, stop_switch, stage, attempts, png_proof if stage == 3 else None)
        if report["status"] == "complete":
            return report
        if stage == 2 and archive_stage is None and png_proof is None:
            report["png_stage3"] = {"status": "skipped", "reason": png_proof_reason}
            finish_report(destination, report)
            raise ValueError(f"Export is {report['delivered_bytes']:,} bytes; it must be under {MAX_DELIVERY_BYTES:,}. {png_proof_reason}")
        if stage == stages[-1]:
            raise ValueError(f"Export is {report['delivered_bytes']:,} bytes; it must be under {MAX_DELIVERY_BYTES:,}. See {destination / REPORT}")
        # Retain the exact failed attempt in a new sibling before the next stage.
        # Nothing from a pre-existing directory is moved or overwritten.
        failed = destination.with_name(destination.name + f"-stage{stage}-too-large-" + uuid.uuid4().hex)
        if failed.parent.resolve() != destination.parent.resolve() or failed.exists():
            raise ValueError("Failed export destination must be a fresh sibling")
        no_links(destination, destination.parent)
        expected = {relative: metadata["sha256"] for relative, metadata in report["files"].items()
                    if metadata["storage"] == "file"}
        expected[ARCHIVE] = report["archive"]["sha256"]
        expected[REPORT] = sha256((destination / REPORT).read_bytes())
        actual = {path.relative_to(destination).as_posix(): path for path in destination.rglob("*") if path.is_file()}
        if set(actual) != set(expected):
            raise RuntimeError("Failed export changed before preservation")
        for relative, path in actual.items():
            no_links(path, destination)
            if sha256(path.read_bytes()) != expected[relative]:
                raise RuntimeError("Failed export changed before preservation")
        receipt_sha256 = expected[REPORT]
        destination.rename(failed)
        attempts.append({"stage": stage, "status": "too_large", "delivered_bytes": report["delivered_bytes"],
                         "manifest_sha256": receipt_sha256, "archive_sha256": report["archive"]["sha256"],
                         "preserved_folder": failed.name})
    raise AssertionError("No archive stage attempted")


def _write_export(destination: Path, originals: dict, excluded: dict, delivered: dict,
                  transformations: dict, provenance: dict, identifiers: dict, scan_exceptions: list,
                  capture_started_at: str, captured_at: str, source_revision: str | None,
                  stop_switch: str, archive_stage: int, attempts: list, png_proof: dict | None = None) -> dict:
    destination.mkdir(parents=True, exist_ok=False)
    files, archived_bytes, archive_count = {}, 0, 0
    source_bytes = sum(len(raw) for raw in originals.values())
    archive_names = set()
    with open_delivery_archive(destination / ARCHIVE) as archive:
        for relative, raw in sorted(delivered.items()):
            original = originals.get(provenance.get(relative, relative), b"")
            size = len(raw)
            storage = "archive" if archive_member(relative, size, archive_stage) else "file"
            files[relative] = {"bytes": size, "sha256": sha256(raw), "storage": storage,
                               "source_bytes": len(original), "source_sha256": sha256(original)}
            if relative == CONTENTS:
                files[relative]["generated"] = "Archived path, size, digest and document-title index"
                files[relative].pop("source_bytes")
                files[relative].pop("source_sha256")
            if relative in provenance:
                files[relative]["provenance_for"] = provenance[relative]
            if storage == "archive":
                payload, encoding = archive_payload(relative, raw, png_allowed=(
                    archive_stage == 3 and png_proof is not None
                    and sha256(raw) in png_proof["common_original_sha256"]))
                confidentiality_check(relative[:-3] if encoding.startswith("gzip") else relative,
                                      payload, identifiers)
                archive_path = relative + ".payload" if encoding != "identity" else relative
                if archive_path.casefold() in archive_names:
                    raise ValueError("Archive payload path collision")
                archive_names.add(archive_path.casefold())
                files[relative].update(archive_encoding=encoding, archive_path=archive_path,
                                       payload_bytes=len(payload), payload_sha256=sha256(payload))
                member = tarfile.TarInfo(archive_path)
                member.size = len(payload)
                member.mtime = 0
                member.uid = member.gid = 0
                member.uname = member.gname = ""
                member.mode = 0o644
                archive.addfile(member, io.BytesIO(payload))
                archived_bytes += size
                archive_count += 1
            else:
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as handle:
                    handle.write(raw)
    archive_raw = (destination / ARCHIVE).read_bytes()
    report = {
        "schema_version": 1, "status": "building", "source_bytes": source_bytes,
        "archive_stage": archive_stage, "archive_attempts": list(attempts),
        "exporter_source_sha256": EXPORTER_SOURCE_SHA256,
        "snapshot_captured_at": captured_at,
        "snapshot_started_at": capture_started_at,
        "source_revision": source_revision,
        "snapshot_kind": ("Immutable committed Git tree; exact blob bytes without checkout filters or working-tree content."
                          if source_revision else
                          "Per-file tracked working-tree snapshot; hashes bind the exact bytes captured during the recorded interval."),
        "cross_file_atomicity_claimed": source_revision is not None,
        "source_stop_switch": stop_switch,
        "delivery_limit_bytes": MAX_DELIVERY_BYTES,
        # Excluded private preview paths are counted, not named, so the report itself carries no marker.
        "files": files,
        "excluded": {k: v for k, v in excluded.items() if not PRIVATE_PREVIEW_PATH.search(k)},
        "excluded_private_preview_paths": sum(1 for k in excluded if PRIVATE_PREVIEW_PATH.search(k)),
        "transformations": transformations,
        "archive": {"path": ARCHIVE, "sha256": sha256(archive_raw), "bytes": len(archive_raw),
                    "members": archive_count, "expanded_bytes": archived_bytes,
                    "format": "PAX TAR with XZ/LZMA2; sorted members; mtime/uid/gid=0, uname/gname empty, mode0644",
                    "xz_preset": XZ_PRESET, "xz_dictionary_bytes": XZ_DICTIONARY_BYTES,
                    "gzip_encoder_runtime": gzip_encoder_runtime()},
        "guide_links_requiring_restore": archived_link_targets(
            delivered, files, frozenset(p for p, t in transformations.items() if t.get("links_rebased_from"))),
        "retained_documentation": {
            "docs/HARNESS_API.md": "Participant setup, CLI and deployment guides link to this public API reference.",
            "docs/PLAN.md": "Excluded internal build plan; its links become visible text.",
            "docs/ROUND3-SPEC.md": "Excluded internal build specification; its links become visible text.",
            "docs/T*-*.md and docs/T*_*.md": "Root task plans excluded; their links become visible text.",
            "docs/facilitator/T11-PREVIEW.md": "Retained participant preview facilitation instructions.",
            "evidence/": "All historical runs and reproducibility receipts retained, including task identifiers; no AgentBus state folder is copied."},
        "restore_command": ".venv\\Scripts\\python.exe scripts/customer_copy.py restore --root .",
        "restore_dependency": "Install setup/restore-requirements.txt in a clean virtual environment before restoration.",
        "size_scope": "Delivered folder includes the lossless data, evidence and program-source archive. Expanded bytes add its restored members; neither size includes a virtual environment.",
        "bootstrap_files": sorted(BOOTSTRAP_FILES),
        "coordination_attribution_exceptions": {path: {"reason": reason, "allowed_line_sha256": sorted(ATTRIBUTION_LINE_HASHES[path])}
                                                for path, reason in COORDINATION_ATTRIBUTIONS.items() if path in delivered},
        "coordination_scan": {"customer_markdown_and_notebook_markdown": "passed",
                              "evidence_exception": "Historical evidence retains recorded coordination attribution and operation identifiers.",
                              "runtime_source_exception": "Program source and notebook code cells are unchanged by prose transformations; live runtime guards are verified separately.",
                              "retained_runtime_source_paths": sorted(path for path, raw in delivered.items()
                                  if PurePosixPath(path).suffix in {".py", ".ps1", ".sh", ".js", ".ipynb"}
                                  and b"agentbus" in raw.lower())},
        "history_included": False, "credentials_included": False,
        "confidentiality_scan": {"status": "passed", "mapped_categories_checked": sorted(identifiers),
                                 "tenant_subscription_patterns_checked": True,
                                 "job_and_deployment_ids_permitted": True,
                                 "archive_payloads_scanned": True,
                                 "documented_test_sentinels": scan_exceptions},
    }
    if archive_stage == 3:
        report["archive"]["png_proof"] = png_proof
        report["archive"]["png_encoder_runtime"] = png_encoder_identity()
        report["archive"]["unproved_restore_platforms"] = {
            name: "untested" for name in ("linux-x64", "macos-arm64")
            if not any(runtime.startswith(name + "-") for runtime in png_proof["supported_runtimes"])}
        report["archive"]["png_encoded_files"] = sum(
            row.get("archive_encoding") == PNG_ENCODING for row in files.values())
    confidentiality_check(REPORT, json.dumps(report).encode("utf-8"), identifiers)
    finish_report(destination, report)
    return report


def restore_copy(root: Path, *, allow_over_budget: bool = False) -> dict:
    root = root.absolute()
    no_links(root, Path(root.anchor))
    root = root.resolve()
    no_links(root / REPORT, root)
    report = json.loads((root / REPORT).read_text(encoding="utf-8"))
    allowed_states = {"complete", "too_large"} if allow_over_budget is True else {"complete"}
    if report.get("schema_version") != 1 or report.get("status") not in allowed_states:
        raise ValueError("A complete customer-copy manifest is required")
    archive_stage = report.get("archive_stage", 0)
    if type(archive_stage) is not int or archive_stage not in {0, 1, 2, 3}:
        raise ValueError("Unknown archive stage")
    archive_info = report["archive"]
    if archive_info["path"] != ARCHIVE:
        raise ValueError("Unexpected data archive path")
    archive_path = root / ARCHIVE
    no_links(archive_path, root)
    archive_raw = archive_path.read_bytes()
    if len(archive_raw) != archive_info["bytes"] or sha256(archive_raw) != archive_info["sha256"]:
        raise ValueError("Customer data archive failed its size or SHA-256 check")
    png_proof = None
    if archive_stage == 3:
        saved_proof = archive_info.get("png_proof")
        if type(saved_proof) is not dict or type(saved_proof.get("matrix_document")) is not str:
            raise ValueError("Stage 3 requires its explicit PNG runtime proof matrix")
        png_proof = validate_png_proof(saved_proof["matrix_document"].encode("utf-8"), saved_proof.get("matrix_sha256"))
        if saved_proof != png_proof or archive_info.get("png_encoder_runtime") != png_encoder_identity():
            raise ValueError("PNG proof summary or encoder differs from its pinned matrix")
        if png_restore_runtime_id() not in png_proof["supported_runtimes"]:
            raise ValueError("This PNG restore runtime has not been proved; use one listed in README.md and CONTENTS.md")
    members = {}
    names = set()
    for relative, metadata in report["files"].items():
        safe_relative(relative)
        historical = metadata.get("provenance_for")
        if historical:
            transformation = report["transformations"].get(historical, {})
            permitted_bootstrap = (historical == "scripts/customer_copy.py"
                                   and transformation.get("kind") == "versioned_restore_bootstrap")
            permitted_bootstrap = permitted_bootstrap or (archive_stage == 3
                and historical == "setup/restore-requirements.txt"
                and transformation.get("kind") == "versioned_restore_requirements")
            if ((not historical.startswith("evidence/") and not permitted_bootstrap)
                    or relative != f"{PROVENANCE}/{historical}.original"
                    or transformation.get("original_copy") != relative
                    or transformation.get("source_sha256") != metadata["sha256"]):
                raise ValueError("Invalid original-evidence provenance copy")
        elif exclusion_reason(relative):
            raise ValueError("Manifest contains a non-customer path")
        if relative.casefold() in names:
            raise ValueError("Manifest contains a case-insensitive path collision")
        names.add(relative.casefold())
        if (type(metadata["bytes"]) is not int or metadata["bytes"] < 0
                or not re.fullmatch(r"[0-9a-f]{64}", metadata["sha256"])):
            raise ValueError("Invalid member size or SHA-256")
        if metadata["storage"] == "archive":
            if not archive_member(relative, metadata["bytes"], archive_stage):
                raise ValueError("Archive may restore only approved workshop assets")
            archive_path = safe_relative(metadata["archive_path"]).as_posix()
            encoding = metadata["archive_encoding"]
            expected_path = relative + ".payload" if encoding in {"gzip-mtime0-level9", PNG_ENCODING} else relative
            if (encoding not in {"identity", "gzip-mtime0-level9", PNG_ENCODING}
                    or archive_path != expected_path or archive_path in members
                    or type(metadata["payload_bytes"]) is not int or metadata["payload_bytes"] < 0
                    or not re.fullmatch(r"[0-9a-f]{64}", metadata["payload_sha256"])):
                raise ValueError("Invalid archive payload metadata")
            if encoding == PNG_ENCODING and (archive_stage != 3 or not relative.lower().endswith(".png")
                    or png_proof is None or metadata["sha256"] not in png_proof["common_original_sha256"]
                    or metadata["bytes"] > PNG_MAX_PNG_BYTES or metadata["payload_bytes"] > PNG_MAX_PAYLOAD_BYTES):
                raise ValueError("PNG archive member is not covered by the runtime proof matrix")
            members[archive_path] = {**metadata, "relative": relative}
        elif metadata["storage"] != "file":
            raise ValueError("Unknown storage mode")
    if (len(members) != archive_info["members"]
            or sum(value["bytes"] for value in members.values()) != archive_info["expanded_bytes"]):
        raise ValueError("Data archive inventory does not match its manifest")
    encoder = archive_info.get("gzip_encoder_runtime")
    png_count = sum(value["archive_encoding"] == PNG_ENCODING for value in members.values())
    if archive_stage == 3 and (type(archive_info.get("png_encoded_files")) is not int
            or archive_info.get("png_encoded_files") != png_count):
        raise ValueError("PNG encoded-file inventory differs")
    if any(value["archive_encoding"] == "gzip-mtime0-level9" for value in members.values()):
        current_encoder = gzip_encoder_runtime()
        if encoder and "package_version" in encoder and any(
                encoder.get(key) != current_encoder[key] for key in ("package", "package_version", "zlib_ng_runtime")):
            raise ValueError("Pinned gzip encoder does not match the archive. Install setup/restore-requirements.txt in the restore virtual environment.")
    restored, unchanged = 0, 0
    # This newly created temporary directory is verified below the export root
    # before its context manager may remove it. No existing customer file or
    # directory is ever deleted. Staging also keeps publication on one volume.
    with tempfile.TemporaryDirectory(prefix="customer-restore-", dir=root) as temporary:
        staging = Path(temporary).resolve()
        if staging.parent != root:
            raise ValueError("Restore staging directory escaped the customer folder")
        no_links(staging, root)
        with tarfile.open(root / ARCHIVE, "r:xz") as archive:
            infos = archive.getmembers()
            if len(infos) != len(members) or {entry.name for entry in infos} != set(members):
                raise ValueError("Data archive has duplicate, missing or unexpected members")
            # Verify every payload, reconstructed container and destination
            # before any file is published at its final workshop path.
            for entry in infos:
                archive_name = safe_relative(entry.name).as_posix()
                metadata = members[archive_name]
                relative = metadata["relative"]
                if not entry.isfile() or entry.size != metadata["payload_bytes"]:
                    raise ValueError("Unsafe or mismatched archive member")
                tarfile.data_filter(entry, str(staging))
                with archive.extractfile(entry) as handle:
                    payload = handle.read()
                if sha256(payload) != metadata["payload_sha256"]:
                    raise ValueError(f"Archive payload SHA-256 mismatch: {relative}")
                raw = restore_payload(payload, metadata["archive_encoding"])
                if len(raw) != metadata["bytes"] or sha256(raw) != metadata["sha256"]:
                    raise ValueError(f"Dataset SHA-256 mismatch: {relative}")
                target = root / relative
                no_links(target, root)
                if target.exists() and (not target.is_file() or sha256(target.read_bytes()) != metadata["sha256"]):
                    raise FileExistsError(f"Refusing to overwrite changed customer file: {relative}")
                staged = staging / relative
                staged.parent.mkdir(parents=True, exist_ok=True)
                with staged.open("xb") as handle:
                    handle.write(raw)
                if sha256(staged.read_bytes()) != metadata["sha256"]:
                    raise ValueError(f"Staged file SHA-256 mismatch: {relative}")
        for metadata in members.values():
            target = root / metadata["relative"]
            no_links(target, root)
            if target.exists():
                if not target.is_file() or sha256(target.read_bytes()) != metadata["sha256"]:
                    raise FileExistsError(f"Refusing to overwrite changed customer file: {metadata['relative']}")
                unchanged += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            # Same-volume hard-link publication is atomic and fails if the
            # destination appears concurrently. The staged payload is complete.
            os.link(staging / metadata["relative"], target)
            restored += 1
    return {"status": "diagnostic_restored" if report["status"] == "too_large" else "restored",
            "delivery_size_accepted": report["status"] == "complete",
            "restored_files": restored, "already_verified_files": unchanged,
            "restored_payload_bytes": archive_info["expanded_bytes"],
            "delivered_bytes": report["delivered_bytes"], "expanded_bytes": report["expanded_bytes"],
            "headroom_bytes": report["headroom_bytes"],
            "all_restored_sha256_verified": True}


def print_report(report: dict, destination: Path) -> None:
    print(f"Customer folder: {destination.resolve()}")
    print(f"Delivery: {report['delivered_bytes']:,} bytes ({report['delivered_bytes'] / 1_000_000:.2f} MB)")
    print(f"Expanded workspace: {report['expanded_bytes']:,} bytes before environment installation")
    if "headroom_bytes" in report:
        print(f"Headroom below 40,000,000 bytes: {report['headroom_bytes']:,}")
    if "files" in report:
        grouped = Counter()
        for relative, metadata in report["files"].items():
            grouped[relative.split("/")[0]] += metadata["bytes"]
        print("Retained payload bytes by folder: " + ", ".join(f"{name}={size:,}" for name, size in sorted(grouped.items())))
        print(f"Files retained: {len(report['files'])}; excluded tracked files: {len(report['excluded'])}")
        print(f"Guide/report links requiring restore: {len(report['guide_links_requiring_restore'])}; listed in {REPORT}")
        print("Prepare the data before setup or notebooks: python scripts/customer_copy.py restore --root .")
    else:
        print(f"Restored files: {report['restored_files']}; already verified: {report['already_verified_files']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export", help="Copy only tracked customer assets into a new folder")
    export.add_argument("--source", type=Path, default=ROOT)
    export.add_argument("--destination", type=Path)
    export.add_argument("--revision", help="Read exact blobs from this commit or ref, ignoring working-tree edits and staged additions")
    export.add_argument("--archive-stage", type=int, choices=(0, 1, 2),
                        help="Measure exactly one ordinary stage; omit to try stages 0, 1 and 2 before a proved PNG fallback")
    export.add_argument("--png-proof-matrix", type=Path,
                        help="Explicit complete per-runtime PNG proof matrix, used only after ordinary stages fail")
    export.add_argument("--png-proof-sha256", help="Exact SHA-256 of the supplied PNG proof matrix")
    restore = commands.add_parser("restore", help="Verify and restore archived data without Git or credentials")
    restore.add_argument("--root", type=Path, default=ROOT)
    restore.add_argument("--allow-over-budget", action="store_true",
                         help="Also restore an export marked too_large (diagnostic or repository publishing only)")
    args = parser.parse_args()
    try:
        if args.command == "export":
            destination = args.destination or args.source / "outputs/customer-copy"
            report = export_copy(args.source, destination, revision=args.revision, archive_stage=args.archive_stage,
                                 png_proof_matrix=args.png_proof_matrix, png_proof_sha256=args.png_proof_sha256)
            print_report(report, destination)
        else:
            report = restore_copy(args.root, allow_over_budget=args.allow_over_budget)
            print_report(report, args.root)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as exc:
        parser.exit(1, f"Customer copy failed: {exc}\n")


if __name__ == "__main__":
    main()
