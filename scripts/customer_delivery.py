"""Pack and restore an offline workshop core and ordered evidence volumes.

Only the export reads Git. Restore verifies all inputs and prepares a separate
workspace without changing the packet, a source checkout or an existing file.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import unquote, urlsplit

# A restore must leave its own verified bootstrap directory byte-identical.
if __name__ == "__main__":
    sys.dont_write_bytecode = True

if __package__:
    from . import customer_copy as cc
else:
    import customer_copy as cc

CORE = "core"
SUPPLEMENT = "offline-evidence-and-data-supplement"
RECORD = "WORKSHOP.json"
INVENTORY = "files.json.gz"
RUNS = "evidence/packaging/delivery-runs.json"
CORE_ARCHIVE = "workshop.tar.xz"
FIRST_VOLUME = "evidence.tar.xz.001"
VOLUME_BYTES = 39_000_000
ENCODER = "zlib-ng==1.1.0, DEFLATE level 9, mtime 0, no filename"
PLAIN = {"scripts/customer_copy.py", "scripts/customer_delivery.py",
         "setup/restore-requirements.txt", "setup/README.md", "LICENSE", "NOTICE"}
# This digest covers the reviewed list of omitted paths, never the files.
# A new citation must stop the build, even if it suppresses a scanner finding.
OMITTED_PATHS_SHA256 = "59a3905f3b96e16bf425cda5142aa9748052c8a8a7fb3a00ddc9fd0472adf68f"
OMISSION_REASON = ("The historical copy includes internal names or build notes. "
                   "The source repository retains the original. All results, rounds and charts are unchanged.")
HASH = re.compile("[0-9a-f]{64}")
LINK = re.compile(r'(?P<before>\]\(\s*<?|(?:href|src)=["\'])(?P<target>[^<>"\')\s]+)', re.I)


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate manifest key")
    return obj


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def binding(raw):
    return {"bytes": len(raw), "sha256": cc.sha256(raw)}


def verify(raw, expected, name):
    if (type(expected["bytes"]) is not int or len(raw) != expected["bytes"]
            or cc.sha256(raw) != expected["sha256"]):
        raise ValueError(f"Size or SHA-256 mismatch for {name}")
    return raw


def category(name):
    """Classify oversize evidence only. Unrecognized captures are compressed."""
    p = PurePosixPath(name)
    if name.startswith("evidence/lab04/t79/replay/") and p.name in {"test.jsonl", "validation.jsonl"}:
        return "replay dataset"
    if (p.name in {"intent.json", "spec.json", "state.json", "registration.json",
                   "plan.json", "byte-manifest.json", "manifest.json"}
            or "/selection/" in name):
        return "contract or provenance"
    if "/scoped/" in name and p.name == "report.json":
        return "aggregate report"
    return "raw run"


def blob_id(raw, revision):
    """Git hashes a typed object header and the original bytes together."""
    digest = hashlib.new({40: "sha1", 64: "sha256"}[len(revision)])
    digest.update(f"blob {len(raw)}\0".encode("ascii"))
    digest.update(raw)
    return digest.hexdigest()


def migrate(files, revision, originals=None):
    """Derive only the export. Leave the source and all logical digests intact."""
    runs, other = {}, {}
    seen = {p.casefold() for p in files}
    for name, raw in sorted(files.items()):
        if not (name.startswith("evidence/") and name.endswith((".json", ".jsonl"))
                and len(raw) > 1_000_000):
            continue
        kind = category(name)
        if kind != "raw run":
            other[name] = {"kind": kind, **binding(raw)}
            continue
        stored = name + ".gz"
        if stored.casefold() in seen:
            raise ValueError(f"Ambiguous logical input {name}")
        if originals is not None and originals.get(name) != raw:
            raise ValueError(f"Raw run differs from the pinned Git input at {name}")
        packed = cc.canonical_gzip(raw)
        verify(gzip.decompress(packed), binding(raw), name)
        runs[name] = {"logical_path": name, "payload": binding(raw),
                      "git_blob": blob_id(raw, revision),
                      "stored_path": stored, "container": binding(packed), "encoder": ENCODER}
        files[stored] = packed
        del files[name]
    if RUNS in files:
        raise ValueError("The generated run manifest already exists")
    files[RUNS] = encoded({"version": 1, "source_revision": revision, "runs": runs,
                           "other_large_evidence": other})
    return runs


def checked_run(root, logical, row):
    """Verify a migrated record without accepting a shadowing plain file."""
    if (not logical.startswith("evidence/") or not logical.endswith((".json", ".jsonl"))
            or row["logical_path"] != logical or row["stored_path"] != logical + ".gz"
            or row["encoder"] != ENCODER):
        raise ValueError("Invalid run metadata")
    src = root / cc.safe_relative(logical)
    gz = root / cc.safe_relative(row["stored_path"])
    for path in (src, gz):
        cc.no_links(path, root)
    if src.exists():
        raise ValueError(f"Ambiguous logical input {logical}")
    packed = verify(gz.read_bytes(), row["container"], row["stored_path"])
    raw = verify(gzip.decompress(packed), row["payload"], logical)
    if row["git_blob"] != blob_id(raw, row["git_blob"]):
        raise ValueError(f"Git blob mismatch for {logical}")
    return raw


def verify_runs(root, revision):
    info = parse((root / RUNS).read_bytes())
    if info["version"] != 1 or info["source_revision"] != revision:
        raise ValueError("Run manifest belongs to a different revision")
    for logical, row in info["runs"].items():
        if len(row["git_blob"]) != len(revision):
            raise ValueError(f"Git object format mismatch for {logical}")
        checked_run(root, logical, row)
    return info["runs"]


def read_logical(root, name):
    """Read a plain input or its verified export representation, without fallback on corruption."""
    plain = root / cc.safe_relative(name)
    compressed = plain.with_name(plain.name + ".gz")
    if not compressed.exists():
        return plain.read_bytes()
    info = parse((root / RUNS).read_bytes())
    if info["version"] != 1 or name not in info["runs"]:
        raise ValueError(f"Unregistered compressed input {name}")
    return checked_run(root, name, info["runs"][name])


@contextmanager
def logical_inputs(root, revision, scratch, *, links=None):
    """Provide verified original filenames to unmodified historical builders."""
    root = Path(root).resolve()
    scratch = Path(scratch).resolve()
    if scratch.is_relative_to(root):
        raise ValueError("Logical inputs must be separate from the workshop")
    runs = verify_runs(root, revision)
    with tempfile.TemporaryDirectory(dir=scratch, prefix="logical-") as tmp:
        view = Path(tmp) / "workshop"
        shutil.copytree(root, view, ignore=shutil.ignore_patterns(".venv", "__pycache__", ".git",
                                                                  "outputs", "node_modules", ".env", ".agents"))
        for logical, row in runs.items():
            raw = checked_run(view, logical, row)
            with (view / logical).open("xb") as dest:
                dest.write(raw)
            verify((view / logical).read_bytes(), row["payload"], logical)
            (view / row["stored_path"]).unlink()
        if links:
            # Frozen renderers still emit their original plain JSON links. Undo
            # only the recorded storage edits, checking BOTH document hashes.
            originals = {p: (view / cc.safe_relative(p)).read_bytes() for p in links}
            undone = fix_links(originals, runs, reverse=True)
            if undone != {p: {"before": row["after"], "after": row["before"]}
                          for p, row in links.items()}:
                raise ValueError("The logical view did not reproduce the original document links")
            for name, raw in originals.items():
                (view / name).write_bytes(raw)
        yield view


def referenced(files):
    """Direct evidence citations in the guides, site and notebooks belong in core."""
    refs = set()
    for name, raw in files.items():
        if name.startswith(("data/", "evidence/")) or not name.endswith((".md", ".mdx", ".ipynb", ".js", ".tsx")):
            continue
        text = raw.decode("utf-8")
        if name.endswith(".ipynb"):
            text = "\n".join("".join(c["source"]) for c in json.loads(text)["cells"])
        for match in re.finditer(r'evidence/[A-Za-z0-9._/-]+', unquote(text)):
            refs.add(match.group().rstrip("."))
    return refs


def in_core(name, cited):
    if name.startswith(("data/packs/", cc.PROVENANCE + "/")):
        return False
    if not name.startswith("evidence/"):
        return True
    return name in cited or name == RUNS or name.endswith((".md", ".html"))


def volume_name(index):
    return f"evidence.tar.xz.{index:03d}"


def write_archive(path, files, names, index):
    with cc.open_delivery_archive(path) as tar:
        for name in sorted(names):
            raw = files[name]
            payload, codec = cc.archive_payload(name, raw)
            member = tarfile.TarInfo(name)
            member.size = len(payload)
            member.mode = 0o644
            tar.addfile(member, io.BytesIO(payload))
            record = {"part": "core" if path.name == CORE_ARCHIVE else "supplement", **binding(raw)}
            if codec != "identity":
                record.update(encoding=codec, payload=binding(payload))
            index[name] = record
    return binding(path.read_bytes())


def write_volumes(archive, folder):
    folder.mkdir()
    volumes = []
    with archive.open("rb") as stream:
        while raw := stream.read(VOLUME_BYTES):
            name = volume_name(len(volumes) + 1)
            with (folder / name).open("xb") as handle:
                handle.write(raw)
            volumes.append({"name": name, **binding(raw)})
    return volumes


def read_volumes(folder, volumes):
    """The manifest order and names are canonical, independent of directory order."""
    if (not volumes or len(volumes) > 999 or
            [v["name"] for v in volumes] != [volume_name(i+1) for i in range(len(volumes))]):
        raise ValueError("Missing or reordered supplement volume list")
    cc.no_links(folder, folder.parent)
    if not folder.is_dir():
        raise FileNotFoundError(f"Missing {FIRST_VOLUME}. Obtain the offline evidence and data supplement.")
    unexpected = {p.name for p in folder.iterdir()} - {v["name"] for v in volumes}
    if unexpected:
        raise ValueError("Unexpected files in the supplement folder")
    for row in volumes:
        path = folder / row["name"]
        cc.no_links(path, folder)
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path.name}. Obtain the complete offline evidence and data supplement.")
        if not 0 < path.stat().st_size < cc.MAX_DELIVERY_BYTES:
            raise ValueError(f"Invalid volume size for {path.name}")
        yield verify(path.read_bytes(), row, path.name)


def fix_links(files, runs, *, preview=False, reverse=False):
    """Point migrated files at storage, and mark unavailable core-only citations."""
    changes = {}
    directories = {str(parent) for name in files for parent in PurePosixPath(name).parents}
    for name, raw in list(files.items()):
        if not name.endswith((".md", ".ipynb", ".mdx", ".html")):
            continue
        def replace(match):
            uri = match["target"]
            try:
                parts = urlsplit(uri)
            except ValueError:
                return match.group()
            if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("/"):
                return match.group()
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parts.path)))
            if reverse and target.endswith(".gz") and target[:-3] in runs:
                return match["before"] + parts._replace(path=parts.path[:-3]).geturl()
            if not reverse and target in runs:
                return match["before"] + parts._replace(path=parts.path + ".gz").geturl()
            if (preview and target not in files and target not in directories
                    and target.startswith(("evidence/", "data/packs/", cc.PROVENANCE + "/"))):
                return match["before"] + posixpath.relpath(cc.CONTENTS, posixpath.dirname(name))
            return match.group()

        if name.endswith(".ipynb"):
            notebook = json.loads(raw)
            modified = False
            for cell in notebook["cells"]:
                if cell["cell_type"] != "markdown":
                    continue
                before = "".join(cell["source"])
                after = LINK.sub(replace, before)
                if before != after:
                    cell["source"] = after.splitlines(keepends=True)
                    modified = True
            updated = encoded(notebook) if modified else raw
        else:
            updated = LINK.sub(replace, raw.decode("utf-8")).encode("utf-8")
        if updated != raw:
            files[name] = updated
            changes[name] = {"before": cc.sha256(raw), "after": cc.sha256(updated)}
    return changes


def write_tree(folder, files):
    for name, raw in files.items():
        path = folder / cc.safe_relative(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(raw)


def keep_redactions(files, safe, changes):
    """Keep reviewed private metadata redactions through the relabel stage."""
    record = parse(files["PUBLISHED-COPY.json"])
    replaced = []
    for name, raw in safe.items():
        current = files[name]
        source_hash = changes[name]["source_sha256"]
        safe_hash = cc.sha256(raw)
        if safe_hash != changes[name]["delivered_sha256"]:
            raise ValueError(f"Unverified redaction at {name}")
        if current == raw:
            continue
        current_hash = cc.sha256(current)
        # The publisher may also neutralize build references in already
        # redacted prose. Require the entire committed -> safe -> public
        # digest chain before accepting that second transformation.
        relabelled = [row for row in record["files"] if row["path"] == name]
        if relabelled:
            if (len(relabelled) != 1 or current_hash == source_hash
                    or relabelled[0].get("committed_sha256") != source_hash
                    or relabelled[0]["source_sha256"] != safe_hash
                    or relabelled[0]["published_sha256"] != current_hash):
                raise ValueError(f"Invalid redaction and relabel chain at {name}")
            continue
        if current_hash != source_hash:
            raise ValueError(f"Unexpected redacted member transformation at {name}")
        files[name] = raw
        for key in ("restored", "kept", "files", "rebound"):
            record[key] = [row for row in record[key] if row["path"] != name]
        record["rebound"].append({"path": name, "committed_sha256": cc.sha256(current),
                                  "published_sha256": cc.sha256(raw),
                                  "reason": "Reviewed private metadata redaction retained"})
        replaced.append(name)
    if replaced:
        record["redactions_retained"] = sorted(replaced)
        record["note"] += (" Private metadata redactions listed under redactions_retained remain "
                           "in force. Their rebound entries record differing source and delivered "
                           "hashes. Those entries are exceptions to byte-identity statements above.")
        files["PUBLISHED-COPY.json"] = encoded(record)
    return replaced


def apply_relabels(files, folder, changes):
    """Overlay the pinned publisher's recorded edits on the verified inputs.

    Unchanged members stay in memory. Do not import extra files that happen
    to appear in the working directory while the public relabel runs.
    """
    receipt = "PUBLISHED-COPY.json"
    if receipt in files:
        raise ValueError("Unexpected existing relabel receipt")
    files[receipt] = (folder / receipt).read_bytes()
    record = parse(files[receipt])
    renamed = {row["from"]: row["to"] for row in record["renamed"]}
    if (len(renamed) != len(record["renamed"]) or len(set(renamed.values())) != len(renamed)
            or any(name not in files or target in files for name, target in renamed.items())):
        raise ValueError("Invalid or ambiguous relabel rename")
    edited = set()
    for key in ("restored", "files"):
        for row in record[key]:
            name = row["path"]
            if name not in files or name == receipt or name in edited:
                raise ValueError(f"Unexpected relabel entry at {name}")
            edited.add(name)
            target = folder / cc.safe_relative(renamed.get(name, name))
            cc.no_links(target, folder)
            raw = target.read_bytes()
            if key == "restored":
                before, after = row["export_sha256"], row["sha256"]
                if after != changes[name]["source_sha256"]:
                    raise ValueError(f"Restored file differs from source at {name}")
            else:
                before, after = row["source_sha256"], row["published_sha256"]
            if before != cc.sha256(files[name]) or after != cc.sha256(raw):
                raise ValueError(f"Unverified publisher edit at {name}")
            files[name] = raw
    for old, new in renamed.items():
        cc.safe_relative(new)
        if cc.exclusion_reason(new):
            raise ValueError(f"Invalid public filename {new}")
        files[new] = files.pop(old)


def cited_originals(files, provenance):
    """Check the publisher's external citations against the actual delivered bytes."""
    record = parse(files["PUBLISHED-COPY.json"])
    cited = set()
    for row in record["restored"] + record["kept"]:
        name = row["path"]
        member = f"{cc.PROVENANCE}/{name}.original"
        if member not in provenance or not row.get("cited_by"):
            continue
        raw = files[member]
        if raw != files[name] or cc.sha256(raw) != row["sha256"]:
            raise ValueError(f"Cited original is not verbatim at {name}")
        identities = (row["sha256"].encode(), blob_id(raw, "0" * 40).encode())
        for ref in row["cited_by"]:
            if ref in (name, member, "PUBLISHED-COPY.json") or ref not in files:
                continue
            body = gzip.decompress(files[ref]) if ref.endswith(".gz") else files[ref]
            if any(value in body for value in identities):
                cited.add(member)
                break
        else:
            raise ValueError(f"Missing external binding for {name}")
    return cited


def scan_duplicates(source, files, candidates):
    """Use the public scanner on a scratch copy of the uncited duplicates alone."""
    if not candidates:
        return {}
    terms = source / "outputs/publish-terms.txt"
    if not terms.is_file() or not terms.read_text(encoding="utf-8-sig").strip():
        raise ValueError("A nonempty local publish terms file is required")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "duplicates"
        report = Path(tmp) / "findings.json"
        write_tree(folder, {name: files[name] for name in candidates})
        scan = subprocess.run(["node", source / "scripts/scan_publish.mjs", folder,
                               "--extra-terms", terms], env={**os.environ, "SCAN_REPORT": str(report)},
                              capture_output=True)
        if scan.returncode == 0 and not report.exists():
            return {}
        if scan.returncode != 1 or not report.is_file():
            raise ValueError("Historical copy scan did not complete")
        findings = parse(report.read_bytes())
        if not isinstance(findings, list) or not findings:
            raise ValueError("Historical copy scan produced no usable findings")
        flagged = {}
        for finding in findings:
            name, rule = finding["rel"], finding["id"]
            if name not in candidates or rule not in {"internal-name", "internal-file"}:
                raise ValueError("Unexpected confidentiality finding in historical evidence")
            flagged.setdefault(name, cc.Counter())[rule] += 1
        return flagged


def omit_duplicates(files, changes, provenance, cited, flagged):
    """An omitted duplicate keeps its source binding. Never edit an original."""
    if cited.intersection(flagged):
        raise ValueError("A flagged historical copy has an external citation")
    omitted = sorted(provenance[member] for member in flagged)
    if cc.sha256(("\n".join(omitted) + "\n").encode()) != OMITTED_PATHS_SHA256:
        raise ValueError("Historical copy omissions changed. Check for new citations or findings.")
    for member, name in provenance.items():
        row = changes[name]
        if (member != row["original_copy"] or member != f"{cc.PROVENANCE}/{name}.original"
                or cc.sha256(files[member]) != row["source_sha256"]):
            raise ValueError(f"Historical copy differs from its source at {name}")
        if member in cited:
            row["cited_verbatim"] = True
    for member, counts in flagged.items():
        name = provenance.pop(member)
        row = changes[name]
        del files[member], row["original_copy"]
        row["original_copy_omitted_reason"] = OMISSION_REASON
        row["original_copy_findings"] = dict(counts)
    return {"before": len(provenance) + len(flagged), "kept": len(provenance),
            "cited_verbatim": len(cited), "omitted": len(flagged)}


def public_changes(files, changes):
    """Record the final bytes and change lists without disclosing omitted link targets."""
    result = {}
    for name, change in changes.items():
        row = {key: change[key] for key in ("kind", "source_sha256", "original_copy", "cited_verbatim",
               "original_copy_omitted_reason", "original_copy_findings", "bindings",
               "links_rebased_from", "redacted_fields", "retained_sections") if key in change}
        row["delivered_sha256"] = cc.sha256(files[name])
        if row["delivered_sha256"] != change["delivered_sha256"]:
            row["before_publisher_sha256"] = change["delivered_sha256"]
        for key in ("coordination_changes", "code_changes"):
            if key in change:
                row[key] = [{"rule": item["rule"], "count": item["count"]} for item in change[key]]
        if change.get("removed_targets"):
            row["removed_targets"] = [
                {"target_sha256": cc.sha256(item["target"].encode()),
                 "resolved_path_sha256": cc.sha256(item["resolved_path"].encode()), "count": item["count"]}
                for item in change["removed_targets"]]
        result[name] = row
    return result


def prepare(source, revision, folder):
    """Use the public export boundary, then bind exact containers to logical runs."""
    revision, originals, excluded = cc.committed_files(source, revision)
    print(f"Read {len(originals)} public source files at {revision}", flush=True)
    for name in ("scripts/customer_delivery.py", "scripts/customer_copy.py",
                 "scripts/relabel_publish.mjs", "scripts/scan_publish.mjs"):
        if (source / name).read_bytes() != originals[name]:
            raise ValueError(f"Use the pinned version of {name} in a clean checkout")
    files, changes, provenance = cc.prepare_delivery(originals, excluded)
    redacted = {path: files[path] for path, row in changes.items() if row.get("original_copy_omitted_reason")}
    if changes.keys() & provenance.keys():
        raise ValueError("Ambiguous original evidence path")
    proof = {"source_revision": revision, "preserved": provenance,
             "exclusions": dict(cc.Counter(excluded.values()))}
    original_runs = {path: raw for path, raw in originals.items() if path.startswith("evidence/")
                     and path.endswith((".json", ".jsonl")) and len(raw) > 1_000_000}
    del originals
    # The public relabel utility operates only on a new, private scratch copy.
    write_tree(folder, files)
    # The public relabel tool uses HEAD to restore files cited by frozen receipts.
    def require_pin():
        head = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
        if head != revision:
            raise ValueError("Run the export from a checkout at the selected revision")
    require_pin()
    subprocess.run(["node", source / "scripts/relabel_publish.mjs", folder, "--source", source], check=True)
    require_pin()
    apply_relabels(files, folder, changes)
    proof["redactions_retained"] = keep_redactions(files, redacted, changes)
    bound = cited_originals(files, provenance)
    flagged = scan_duplicates(source, files, provenance.keys() - bound)
    proof["historical_copies"] = omit_duplicates(files, changes, provenance, bound, flagged)
    print(f"Historical copies {proof['historical_copies']}", flush=True)
    cited = referenced(files)
    runs = migrate(files, revision, original_runs)
    proof["links"] = fix_links(files, runs)
    proof["changed"] = public_changes(files, changes)
    proof["links_requiring_restore"] = cc.archived_link_targets(
        files, {p: {"storage": "archive"} for p in files},
        frozenset(p for p, row in changes.items() if row.get("links_rebased_from")))
    # Text citations are not part of the public machine receipt. Keep file pairs only.
    proof["links_requiring_restore"] = sorted({(row["guide"], row["restored_path"])
                                                for row in proof["links_requiring_restore"]})
    print(f"Mapped {len(runs)} new raw outputs across {len(files)} files", flush=True)
    return files, proof, cited


def index_text(files, core_names, omitted=0):
    lines = ["# Workshop contents", "", "Use the core and all offline evidence and data supplement volumes for a full restore.",
             "The supplement starts with " + FIRST_VOLUME + ". The last column gives the document title or filename."]
    if omitted:
        lines += ["", f"We omitted {omitted} uncited historical copies containing internal names or build notes. "
                      "The manifest retains their source hashes and all reports remain available."]
    lines += ["", "| Part | Path | Bytes | SHA-256 | Title |", "|---|---|---:|---|---|"]
    for name, raw in sorted(files.items()):
        title = cc.content_title(name, raw)
        if title == name:
            title = PurePosixPath(name).name
        title = re.sub(r"[\r\n|<>\[\]{}]", " ", title).replace("&", "&amp;")
        part = CORE if name in core_names else "supplement"
        lines.append(f"| {part} | {name} | {len(raw)} | {cc.sha256(raw)} | {title} |")
    return ("\n".join(lines) + "\n").encode()


def instructions(report):
    count = len(report["volumes"])
    return f"""# Fine-tuning workshop on Microsoft Foundry

This is the core. Keep the offline evidence and data supplement beside it.
The core is below 40 MB. The complete workshop needs the core and {count}
supplement volumes, {report['combined_bytes']:,} bytes combined.
[CONTENTS.md](CONTENTS.md) lists every file by part. WORKSHOP.json lists each
volume in order with its size and SHA-256.

## Prepare the full workshop

All labs need the supplement for execution. For a reading copy without it,
add --core-only to the last command and use a separate destination.
The reading copy shows the guides, notebook steps and summary evidence.
Its notebooks name the first volume they need and make no service calls.

**Do this.** Start in the folder containing core and {SUPPLEMENT}.
Use Python 3.12 or 3.14 and install the pinned restore requirement from your
local wheel folder. The following PowerShell commands use a folder named wheels.

    python -m venv .restore
    .\\.restore\\Scripts\\python.exe -m pip install --no-index --find-links wheels -r core/setup/restore-requirements.txt
    .\\.restore\\Scripts\\python.exe -B core/scripts/customer_delivery.py restore --packet . --workspace workshop

**You should see** the number of verified files. Open workshop/README.md
and follow workshop/setup/README.md in that workspace.

**What just happened.** The command verified the parts, restored the original
charts and data, and checked compressed runs against their original hashes.
The restore uses only local files.

**If it goes wrong**, replace a missing or damaged volume with the matching
copy from your facilitator. Use a new directory if you edited existing files.
""".encode()


def finish(core, report):
    for _ in range(10):
        (core / "README.md").write_bytes(instructions(report))
        report["bootstrap"] = {name: binding((core / name).read_bytes())
                               for name in sorted(PLAIN | {cc.CONTENTS, "README.md", INVENTORY})}
        (core / RECORD).write_bytes(encoded(report))
        size = cc.directory_size(core)
        if size == report["core_bytes"]:
            return
        report["core_bytes"] = size
        report["combined_bytes"] = size + sum(v["bytes"] for v in report["volumes"])
    raise RuntimeError("Could not fix the self-inclusive packet size")


def pack(files, proof, cited, target):
    """Write only inside a fresh build directory. Never publish oversized parts."""
    core = target / CORE
    core.mkdir()
    write_tree(core, {name: files[name] for name in PLAIN})
    names = {name for name in files if in_core(name, cited)}
    (core / cc.CONTENTS).write_bytes(index_text(files, names, proof.get("historical_copies", {}).get("omitted", 0)))
    index = {}
    archive = write_archive(core / CORE_ARCHIVE, files, names, index)
    # Bind the disconnected view separately. Its links, display text and
    # non-executable examples are not the evidence a full restore verifies.
    preview = reading_files({p: files[p] for p in names}, (core / cc.CONTENTS).read_bytes())
    for name, raw in preview.items():
        if name != cc.CONTENTS and raw != files[name]:
            index[name]["reading"] = binding(raw)
    del preview
    print(f"Core archive {archive['bytes']:,} bytes, {len(names):,} members", flush=True)
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        path = Path(tmp) / "supplement.tar.xz"
        supplemental = write_archive(path, files, set(files) - names, index)
        volumes = write_volumes(path, target / SUPPLEMENT)
    (core / INVENTORY).write_bytes(cc.canonical_gzip(encoded({"files": index, "provenance": proof})))
    report = {"schema": 2, "source_revision": proof["source_revision"], "volumes": volumes,
              "core_archive": archive, "supplement": supplemental, "files": len(index),
              "restored_bytes": sum(item["bytes"] for item in index.values()),
              "core_bytes": 0, "combined_bytes": 0, "encoder": ENCODER}
    finish(core, report)
    print(f"Core {report['core_bytes']:,} bytes. Volumes {[v['bytes'] for v in volumes]}. "
          f"Combined {report['combined_bytes']:,}. Restored {report['restored_bytes']:,}.", flush=True)
    if any(n >= cc.MAX_DELIVERY_BYTES for n in [report["core_bytes"], *(r["bytes"] for r in volumes)]):
        raise ValueError(f"Delivery part exceeds size gate. Core measured {report['core_bytes']:,} bytes")
    return report


def checked_part(folder, name, row):
    path = folder / cc.safe_relative(name)
    cc.no_links(path, folder)
    if not path.is_file() or path.stat().st_size >= cc.MAX_DELIVERY_BYTES:
        raise ValueError(f"Missing or oversized delivery part {name}")
    return verify(path.read_bytes(), row, name)


def check_packet(packet, core_only):
    core = packet / CORE
    cc.no_links(core, packet)
    cc.no_links(core / RECORD, core)
    report = parse((core / RECORD).read_bytes())
    if (report.get("schema") != 2 or report.get("encoder") != ENCODER
            or not re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", report["source_revision"])):
        raise ValueError("Unsupported workshop record or revision")
    bootstrap = report["bootstrap"]
    if set(bootstrap) != PLAIN | {cc.CONTENTS, "README.md", INVENTORY}:
        raise ValueError("Unexpected core bootstrap inventory")
    expected = set(bootstrap) | {RECORD, CORE_ARCHIVE}
    actual = set()
    for path in core.rglob("*"):
        cc.no_links(path, core)
        if path.is_file():
            actual.add(path.relative_to(core).as_posix())
    if actual != expected or cc.directory_size(core) != report["core_bytes"] or report["core_bytes"] >= cc.MAX_DELIVERY_BYTES:
        raise ValueError("Core inventory or size mismatch")
    for name, item in bootstrap.items():
        checked_part(core, name, item)
    files = parse(gzip.decompress((core / INVENTORY).read_bytes()))
    index = files["files"]
    proof = files["provenance"]
    if "historical_copies" in proof:
        kept = {name for name in index if name.startswith(cc.PROVENANCE + "/")}
        counts = proof["historical_copies"]
        omitted = sorted(name for name, change in proof["changed"].items()
                         if change.get("original_copy_omitted_reason") == OMISSION_REASON)
        cited = {name for name, change in proof["changed"].items() if change.get("cited_verbatim")}
        if (kept != set(proof["preserved"]) or len(kept) != counts["kept"]
                or len(cited) != counts["cited_verbatim"] or not cited <= set(proof["preserved"].values())
                or len(omitted) != counts["omitted"] or len(kept) + len(omitted) != counts["before"]
                or cc.sha256(("\n".join(omitted) + "\n").encode()) != OMITTED_PATHS_SHA256):
            raise ValueError("Invalid historical copy inventory")
        for name, change in proof["changed"].items():
            if (not HASH.fullmatch(change["source_sha256"])
                    or index[name]["sha256"] != change["delivered_sha256"]
                    or (name in cited and change["source_sha256"] != change["delivered_sha256"])
                    or (change.get("original_copy") and proof["preserved"].get(change["original_copy"]) != name)
                    or (change.get("original_copy_omitted_reason")
                        and f"{cc.PROVENANCE}/{name}.original" in kept)):
                raise ValueError(f"Invalid transformation at {name}")
    if (len(index) != report["files"] or report["source_revision"] != files["provenance"]["source_revision"]
            or sum(row["bytes"] for row in index.values()) != report["restored_bytes"]
            or len(set(p.casefold() for p in index)) != len(index)):
        raise ValueError("Inconsistent inventory or duplicate path")
    for name, row in index.items():
        cc.safe_relative(name)
        original = files["provenance"]["preserved"].get(name)
        if original:
            if (not original.startswith("evidence/") or cc.exclusion_reason(original)
                    or name != f"{cc.PROVENANCE}/{original}.original"
                    or row["sha256"] != files["provenance"]["changed"][original]["source_sha256"]):
                raise ValueError("Invalid historical member")
        elif cc.exclusion_reason(name) and name != "PUBLISHED-COPY.json":
            raise ValueError(f"Private member {name}")
        if (row["part"] not in ("core", "supplement")
                or type(row["bytes"]) is not int or row["bytes"] < 0
                or not HASH.fullmatch(row["sha256"])
                or row.get("encoding", "identity") not in ("identity", "gzip-mtime0-level9")):
            raise ValueError("Invalid archive member metadata")
    volumes = report["volumes"]
    if (not volumes or [v["name"] for v in volumes] != [volume_name(i+1) for i in range(len(volumes))]
            or any(not 0 < v["bytes"] < cc.MAX_DELIVERY_BYTES or not HASH.fullmatch(v["sha256"]) for v in volumes)
            or sum(v["bytes"] for v in volumes) != report["supplement"]["bytes"]
            or report["combined_bytes"] != report["core_bytes"] + report["supplement"]["bytes"]):
        raise ValueError("Missing, oversized or reordered supplement volumes")
    archives = {"core": checked_part(core, CORE_ARCHIVE, report["core_archive"])}
    if not core_only:
        archive = b"".join(read_volumes(packet / SUPPLEMENT, volumes))
        archives["supplement"] = verify(archive, report["supplement"], "supplement")
    return report, index, archives


def unpack(archive, part, index, stage):
    """No tar paths are extracted directly. Each regular file has an exact slot."""
    expected = sorted(name for name, row in index.items() if row["part"] == part)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r|xz") as tar:
        for name, member in zip(expected, tar, strict=True):
            if member.name != name or not member.isfile() or member.issparse():
                raise ValueError("Archive layout or member type changed")
            tarfile.data_filter(member, str(stage))
            row = index[name]
            payload = row.get("payload", row)
            if member.size != payload["bytes"]:
                raise ValueError(f"Archive member size mismatch for {name}")
            with tar.extractfile(member) as stream:
                raw = verify(stream.read(), payload, name)
            data = verify(cc.restore_payload(raw, row.get("encoding", "identity")), row, name)
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as dest:
                dest.write(data)
            verify(path.read_bytes(), row, name)


def reading_files(selected, contents):
    """Render notebook code as readable examples in a disconnected core preview."""
    selected[cc.CONTENTS] = contents
    fix_links(selected, {}, preview=True)
    message = (f"Reading copy. Add {FIRST_VOLUME} and all remaining supplement volumes, "
               "then run a full restore to execute this lab.")
    for name, raw in selected.items():
        if not name.endswith(".ipynb"):
            selected[name] = cc.reading_evidence(name, raw)
            continue
        notebook = json.loads(raw)
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                source = "".join(cell["source"])
                cell.clear()
                cell.update(cell_type="markdown", metadata={}, source=["~~~python\n", source, "\n~~~\n"],
                            id=f"sample-{cc.sha256(source.encode())[:10]}")
        for i, cell in enumerate(notebook["cells"]):
            cell["id"] = f"reading-{i}"
        notebook["cells"].insert(0, {"id": "supplement", "cell_type": "code", "metadata": {},
                                     "execution_count": None, "outputs": [], "source": [f"print({message!r})"]})
        selected[name] = encoded(notebook)
    selected["README.md"] = (("# Core reading copy\n\n" + message + "\n\n"
                              "Links to supplemental inputs point to the [file list](CONTENTS.md). "
                              "Reading copies label omitted build notes and use neutral tool names. "
                              "Use the full restore for evidence verification.\n\n").encode()
                             + selected["README.md"])
    return selected


def reading_view(stage, index, contents):
    original = {name: (stage / name).read_bytes() for name, row in index.items() if row["part"] == CORE}
    reading = reading_files(original.copy(), contents)
    for name, raw in original.items():
        row = index[name]
        verify(reading[name], row.get("reading", row), name)
        if reading[name] != raw:
            (stage / name).write_bytes(reading[name])
    (stage / cc.CONTENTS).write_bytes(contents)


def restore(packet, workspace, *, core_only=False):
    packet, workspace = checked_folder(packet), checked_folder(workspace)
    if workspace.is_relative_to(packet / CORE) or workspace.is_relative_to(packet / SUPPLEMENT) or packet.is_relative_to(workspace):
        raise ValueError("Use a separate workspace for restoration")
    report, index, archives = check_packet(packet, core_only)
    workspace.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=workspace.parent, prefix="restore-") as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir()
        for part, archive in archives.items():
            unpack(archive, part, index, stage)
        if core_only:
            reading_view(stage, index, (packet / CORE / cc.CONTENTS).read_bytes())
        else:
            verify_runs(stage, report["source_revision"])
        expected = {p.relative_to(stage) for p in stage.rglob("*") if p.is_file()}
        if workspace.exists():
            if not workspace.is_dir():
                raise FileExistsError("Existing workspace is not a directory")
            for path in expected:
                dest = workspace / path
                cc.no_links(dest, workspace)
                if not dest.is_file() or dest.read_bytes() != (stage / path).read_bytes():
                    raise FileExistsError(f"Existing workspace differs at {path}. Choose a new directory.")
            if not core_only:
                verify_runs(workspace, report["source_revision"])
            unchanged = True
        else:
            stage.rename(workspace)
            unchanged = False
    return {"files_verified": len(expected), "unchanged": unchanged, "core_only": core_only}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    build = sub.add_parser("export")
    build.add_argument("--source", type=Path, default=cc.ROOT)
    build.add_argument("--revision", default="HEAD")
    build.add_argument("--destination", type=Path, required=True)
    install = sub.add_parser("restore")
    install.add_argument("--packet", type=Path, default=Path.cwd())
    install.add_argument("--workspace", type=Path, required=True)
    install.add_argument("--core-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.operation == "restore":
            print(json.dumps(restore(args.packet, args.workspace, core_only=args.core_only)))
        else:
            report = export(args.source, args.revision, args.destination)
            print(json.dumps({k: report[k] for k in ("core_bytes", "volumes", "combined_bytes",
                                                     "restored_bytes", "source_revision")}, indent=2))
    except (KeyError, TypeError, ValueError, RuntimeError, OSError, EOFError, tarfile.TarError,
            subprocess.CalledProcessError) as error:
        parser.exit(1, f"Workshop {args.operation} failed. {error}\n")


def checked_folder(path):
    path = Path(path).absolute()
    cc.no_links(path, Path(path.anchor))
    return path.resolve()


def scan_tree(source, folder, *, links=True):
    """The public scanner requires the complete local terms file."""
    terms = source / "outputs/publish-terms.txt"
    if not terms.is_file() or not terms.read_text(encoding="utf-8-sig").strip():
        raise ValueError("A nonempty local publish terms file is required")
    subprocess.run(["node", source / "scripts/scan_publish.mjs", folder, "--extra-terms", terms], check=True)
    if links:
        subprocess.run(["node", source / "scripts/check-repo-links.mjs", folder], check=True)


def check_objects(source, workspace, core, temp, identifiers):
    """Scan verified decoded members and the JSON embedded inside the capture bundle.

    Never write to a path supplied by a nested record. The receipt validator binds
    all 400 UTF-8 strings to their original byte counts, filenames and digests.
    """
    if __package__:
        from . import check_sealed_absent as sealed, validate_customer_copy as validator
    else:
        import check_sealed_absent as sealed
        import validate_customer_copy as validator

    nested = temp / "nested"
    nested.mkdir()
    _, captures, _ = validator.amendment_inputs(workspace)
    for i, raw in enumerate(captures.values()):
        name = f"capture-{i:03d}.json"
        parse(raw)
        cc.confidentiality_check(name, raw, identifiers)
        (nested / name).write_bytes(raw)
    # The two archives have already been verified and decoded by restore.
    # Inspect generated metadata as well as the payloads it describes.
    for name in (RECORD, INVENTORY, "README.md", cc.CONTENTS):
        (nested / name).write_bytes((core / name).read_bytes())
    scan_tree(source, nested, links=False)
    # The public scanner visits .json[.gz] and .jsonl[.gz]. Give JSON with
    # notebook and historical suffixes their correct types in isolated scratch.
    for i, path in enumerate(sorted(workspace.rglob("*"))):
        if not path.is_file():
            continue
        logical = path.name.removesuffix(".original")
        if logical.endswith(".ipynb"):
            suffix = ".json"
        elif logical != path.name and sealed.eligible(Path(logical)):
            suffix = ".jsonl" if ".jsonl" in logical else ".json"
        else:
            continue
        raw = path.read_bytes()
        if logical.endswith(".gz"):
            raw = gzip.decompress(raw)
        if suffix == ".json":
            parse(raw)
        else:
            for line in raw.splitlines():
                if line.strip():
                    parse(line)
        (nested / f"record-{i}{suffix}").write_bytes(raw)
    hashes, inputs, count, rows = sealed.load_sealed(source)
    for root in (workspace, nested):
        report = sealed.scan(root, hashes, inputs)
        if any(report[key] for key in ("row_hits", "input_hits", "path_hits")):
            raise ValueError(f"Sealed content detected in {root.name}")
        print(f"Checked {report['files']} JSON files and {report['objects']} objects "
              f"in {root.name} against {rows} rows from {count} sealed files.", flush=True)
    if not sealed.self_test(source, workspace, hashes, inputs):
        raise ValueError("Sealed row self-test failed")
    # A second independent negative control exercises the compressed path.
    # Keep the private test material in disposable scratch outside the packet.
    with tempfile.TemporaryDirectory(dir=temp) as tmp:
        row = (source / "data/packs/a-code/sealed-v3/sealed.jsonl").read_bytes().splitlines()[0]
        if sealed.canonical(parse(row)) not in hashes:
            raise ValueError("Sealed self-test row does not belong to a pinned manifest")
        require_gzip_detection(sealed, Path(tmp), row, hashes, inputs)
    print(f"Verified {len(captures)} embedded amendment records. Compressed negative control passed.", flush=True)


def require_gzip_detection(sealed, scratch, row, hashes, inputs):
    path = scratch / "planted.json.gz"
    with path.open("xb") as stream:
        stream.write(gzip.compress(encoded({"items": [parse(row)]}), mtime=0))
    if sealed.scan(scratch, hashes, inputs)["row_hits"] != [path.name]:
        raise ValueError("Compressed sealed row was not detected")


def export(source, revision, destination):
    source, destination = checked_folder(source), checked_folder(destination)
    if destination.exists() or source.is_relative_to(destination):
        raise FileExistsError("Choose a new delivery directory")
    cc.check_stop_switch(source)
    cc.pinned_encoder()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix="delivery-") as tmp:
        work = Path(tmp)
        stage, packet = work / "input", work / "packet"
        stage.mkdir()
        packet.mkdir()
        files, proof, cited = prepare(source, revision, stage)
        identifiers = cc.private_identifiers(source)
        for name, raw in files.items():
            cc.confidentiality_check(name, raw, identifiers)
        cc.check_stop_switch(source)
        report = pack(files, proof, cited, packet)
        del files
        for path in (packet / CORE).rglob("*"):
            if path.is_file() and path.name != CORE_ARCHIVE:
                cc.confidentiality_check(path.relative_to(packet / CORE).as_posix(), path.read_bytes(), identifiers)
        for only, name in [(True, "reading"), (False, "workshop")]:
            cc.check_stop_switch(source)
            tree = work / name
            restore(packet, tree, core_only=only)
            scan_tree(source, tree)
        check_objects(source, work / "workshop", packet / CORE, work, identifiers)
        if destination.exists():
            raise FileExistsError("Destination appeared during packaging")
        packet.rename(destination)
    return report


if __name__ == "__main__":
    main()
