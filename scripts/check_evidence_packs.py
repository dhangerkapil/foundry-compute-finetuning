"""Check every delivered evidence pack against its own manifests (task T97, F1067).

    python scripts/check_evidence_packs.py [--root <tree>] [--json <out>] [--self-test]

For every tracked-style manifest under evidence/ (any *manifest*.json) it extracts each
(file, sha256) binding, wherever it sits in the manifest:
  * an object with a sha256 field and a path field (path, file, source, target, source_path,
    rows_file); an object with rows_file and rows_sha256 (and rows) binds those too;
  * a mapping whose keys are file paths and whose values are a sha256 or an object with one.
Each binding resolves against the tree root, then the manifest's folder. When neither holds the
file, PRODUCER_BASES maps the manifest and key to the folder its producer wrote (for example
lab03a data_sha256 -> data/packs, replay runs.<run> -> the run folder, <prefix>-manifest.json
outputs -> <prefix>-<file> beside it). A file later compressed in place is checked through its
.gz copy, and when that copy was re-serialized, through the delivered original that
evidence/packaging/compression.json names (stored and content hashes; historical_verified).
Tracked files are listed with git's :(glob) pathspec so
patterns with ** match the same files as the fallback Path.glob. Then:
  * resolved: the SHA-256 of the file bytes must match; where the binding records rows, the
    JSONL row count must match too;
  * under a private_members list (for example evidence/v2/hc4/r1-90f/byte-manifest.json):
    private archive members are, by design, not in the repository. They are counted, never
    required, and checked only if a member is present;
  * unresolved: listed with its manifest and key; it fails the check only when the manifest
    entry is a delivered public report (keys reports, byte_preserved, receipts, files);
  * a manifest with a gzip "bundle" (for example evidence/packaging/amendment-inputs-*.manifest.json)
    delivers its "files" inside that bundle: once the bundle's own hash matches, a file not in the
    tree is verified against the bundle member's UTF-8 bytes.
Every .json, .jsonl and .gz file under evidence/ must also parse in its own format (gzip
decompresses, JSON loads, each JSONL line loads), including files no manifest binds, such as
evidence/v2/hc4/banking77/ledger.jsonl.

--self-test copies evidence/v2/hc4/r1-90f into a temporary tree, appends one space to one
listed report, and requires the check to fail there. It also tampers the lab03a producer data,
the replay rows_sha256, rows and input bytes, and a tracked top-level invalid JSON, and requires
each to fail. Prints counts and paths only.
"""

from __future__ import annotations

import argparse
import functools
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HEX = re.compile(r"^[0-9a-f]{64}$")
PATH_KEYS = ("path", "file", "target", "source", "source_path", "rows_file")
DELIVERED_KEYS = {"reports", "byte_preserved", "receipts", "files"}
PRIVATE_KEYS = {"private_members"}
EXTS = (".json", ".jsonl", ".md", ".py", ".csv", ".txt", ".gz", ".png", ".svg", ".ipynb", ".yaml", ".yml", ".html", ".log")


def looks_like_path(s: str) -> bool:
    return isinstance(s, str) and ("/" in s or s.lower().endswith(EXTS)) and "://" not in s and len(s) < 400


def bindings(obj, chain=(), pack=None):
    """Yield (path, sha256, rows, chain, compressed_sha256, pack) for every file binding in a manifest.

    pack is the nearest enclosing "pack" value (for example contract.pack): frozen_hashes keys are
    relative to data/packs/<pack>.

    A delivered copy (target) is bound in preference to the source it was copied from. A gzip
    target that records compressed_sha256 is bound to both its raw and decompressed hashes.
    """
    if isinstance(obj, dict):
        if isinstance(obj.get("pack"), str) and re.fullmatch(r"[A-Za-z0-9._-]+", obj["pack"]):
            pack = obj["pack"]
        sha = obj.get("sha256")
        rows_sha = obj.get("rows_sha256")
        if (not (isinstance(sha, str) and HEX.match(sha)) and isinstance(rows_sha, str) and HEX.match(rows_sha)
                and looks_like_path(obj.get("rows_file"))):
            # F1125: a replay run binds its input as rows_file + rows_sha256 (+ rows).
            rows = obj.get("rows") if isinstance(obj.get("rows"), int) else None
            yield obj["rows_file"], rows_sha, rows, chain + ("rows_file",), None, pack
        if isinstance(sha, str) and HEX.match(sha):
            for k in PATH_KEYS:
                v = obj.get(k)
                if looks_like_path(v):
                    rows = obj.get("rows") if isinstance(obj.get("rows"), int) else None
                    packed = obj.get("compressed_sha256")
                    packed = packed if isinstance(packed, str) and HEX.match(packed) and v.lower().endswith(".gz") else None
                    yield v, sha, rows, chain + (k,), packed, pack
                    break
        in_frozen = bool(chain) and chain[-1] == "frozen_hashes"
        for k, v in obj.items():
            if in_frozen and looks_like_path(k) and not (isinstance(v, str) and HEX.match(v)):
                yield k, None, None, chain, None, pack  # malformed frozen hash: check() fails it
                continue
            if looks_like_path(k):
                if isinstance(v, str) and HEX.match(v):
                    yield k, v, None, chain, None, pack
                    continue
                if isinstance(v, dict) and isinstance(v.get("sha256"), str) and HEX.match(v["sha256"]):
                    rows = v.get("rows") if isinstance(v.get("rows"), int) else None
                    yield k, v["sha256"], rows, chain, None, pack
                    continue
            if isinstance(v, (dict, list)):
                yield from bindings(v, chain + (k,), pack)
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, (dict, list)):
                yield from bindings(v, chain, pack)


def listed_files(root: Path, pattern: str) -> list[Path]:
    try:
        # F1126: explicit glob magic, so evidence/**/*.json also matches files directly under evidence/.
        out = subprocess.run(["git", "-C", str(root), "ls-files", f":(glob){pattern}"], capture_output=True, text=True, check=True).stdout
        files = [root / p for p in out.splitlines() if p]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    glob = pattern.replace("evidence/", "", 1)
    return sorted((root / "evidence").glob(glob))


# F1124: where each producer wrote or read the files its manifest names. Each rule is
# (manifest path regex, binding chain regex, base folder). In a base, {mdir} is the manifest's
# folder and {run} the second element of the chain (runs.<run>). A file found under one of these
# bases must match its hash; a mismatch fails the check.
PRODUCER_BASES = (
    # labs/lab02/preview_rft.py reads data/packs/a-code (its ../../ keys reach data/prompts and data/schemas).
    (r"^evidence/lab02/preview/", r"(^|/)source_sha256$", "data/packs/a-code"),
    # The all-label pilot's prepared outputs are delivered in its preparation/ folder.
    (r"^evidence/lab02/preview/oss120b-pilot-v3/prepared-manifest\.json$", r"(^|/)(original_)?output_sha256$", "{mdir}/preparation"),
    # labs/lab03_common/run.py lines 263-264: data beneath data/packs, prompts and schemas beneath data.
    (r"^evidence/lab03[ab]/manifest\.json$", r"^data_sha256$", "data/packs"),
    (r"^evidence/lab03[ab]/manifest\.json$", r"^prompts_and_schemas_sha256$", "data"),
    # labs/lab04 (T75): the frozen pack and the run_key folder that holds the accounting receipts.
    (r"^evidence/lab04/manifest\.json$", r"^(data_sha256|input_sha256)$", "data/packs/mai-code-repair"),
    (r"^evidence/lab04/manifest\.json$", r"^accounting/", "{mdir}/t75-retry1"),
    # labs/lab04/r2/replay_bundle.py: each run's files sit in replay/<run>/, the code in labs/lab04/r2.
    (r"^evidence/lab04/t79/replay/manifest\.json$", r"^runs/[^/]+(/|$)", "{mdir}/{run}"),
    (r"^evidence/lab04/t79/replay/manifest\.json$", r"^code_sha256_lf$", "labs/lab04/r2"),
)


def producer_bases(root: Path, manifest: Path, chain=()) -> list[Path]:
    mrel = manifest.relative_to(root).as_posix()
    mdir = manifest.parent.relative_to(root).as_posix()
    c = "/".join(map(str, chain))
    out = []
    for mpat, cpat, base in PRODUCER_BASES:
        if re.search(mpat, mrel) and re.search(cpat, c):
            if "{run}" in base and len(chain) < 2:
                continue
            out.append(root / base.format(mdir=mdir, run=chain[1] if len(chain) > 1 else ""))
    # A copied output named <prefix>-<file> beside a <prefix>-manifest.json (prepared-grader.json).
    if manifest.name.endswith("-manifest.json") and re.search(r"(^|/)(original_)?output_sha256$", c):
        out.append(("prefix", manifest.parent, manifest.name[: -len("manifest.json")]))
    return out


def candidates(root: Path, manifest: Path, rel: str, pack: str | None = None, chain=()) -> list[Path]:
    bases = [manifest.parent, root] if "/" not in rel else [root, manifest.parent]
    if pack:
        bases.insert(0, root / "data" / "packs" / pack)
    parts = manifest.relative_to(root).parts
    if "/" not in rel and len(parts) > 2:
        bases.append(root / "data" / parts[1])  # data_hashes of evidence/<lab>/ name data/<lab>/ files
    found = [b / rel for b in bases if (b / rel).is_file()]
    if not found and not pack:
        for b in producer_bases(root, manifest, chain):
            p = b[1] / (b[2] + rel) if isinstance(b, tuple) else b / rel
            if p.is_file():
                found.append(p)
    return found


def resolve(root: Path, manifest: Path, rel: str, sha: str | None = None, pack: str | None = None, chain=()) -> Path | None:
    found = candidates(root, manifest, rel, pack, chain)
    if sha is not None:
        for p in found:
            if sha in digests(p.read_bytes()):
                return p
    return found[0] if found else None


def digests(data: bytes) -> set[str]:
    """Raw bytes, and the LF form for text checked out with CRLF line endings."""
    out = {hashlib.sha256(data).hexdigest()}
    if b"\r\n" in data:
        out.add(hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest())
    return out


@functools.lru_cache(maxsize=None)
def historical_commit(root: Path, path: Path, sha: str) -> str | None:
    """The newest commit whose copy of a code file has the bound hash (code changed after the run)."""
    rel = path.relative_to(root).as_posix()
    try:
        commits = subprocess.run(["git", "-C", str(root), "log", "--format=%h", "--", rel],
                                 capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return None
    for commit in commits[:200]:
        blob = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{rel}"], capture_output=True).stdout
        if sha in digests(blob):
            return commit
    return None


def receipt_original(root: Path, rel: str, sha: str) -> str | None:
    """Verify a bound hash against the delivered original in evidence/packaging/compression.json.

    Exactly one receipt entry must name the logical path and original content hash; its
    original archive must stay under evidence/packaging/originals, and both its stored (gzip)
    hash and its decompressed content hash must match. Returns None when verified, else why not.
    """
    receipt_path = root / "evidence/packaging/compression.json"
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return f"packaging receipt unreadable ({type(exc).__name__})"
    entries = [e for key in ("files", "historical_manifests", "historical_documents")
               for e in (receipt.get(key) or []) if isinstance(e, dict)]
    matches = [e for e in entries if e.get("logical_path") == rel and e.get("original_content_sha256") == sha]
    if len(matches) != 1:
        return "no unique packaging-receipt entry"
    entry = matches[0]
    original = entry.get("original_path")
    if not isinstance(original, str) or Path(original).is_absolute():
        return "receipt original_path is not repository-relative"
    archive = (root / original).resolve()
    if not archive.is_relative_to((root / "evidence/packaging/originals").resolve()) or archive.suffix != ".gz":
        return "receipt original is outside evidence/packaging/originals"
    if not archive.is_file():
        return f"original {original} is missing"
    raw = archive.read_bytes()
    if entry.get("original_stored_sha256") not in digests(raw):
        return f"original {original} stored sha256 mismatch"
    try:
        body = gzip.decompress(raw)
    except Exception:  # noqa: BLE001
        return f"original {original} does not decompress"
    if sha not in digests(body):
        return f"original {original} content sha256 mismatch"
    return None


def parse_ok(path: Path) -> str | None:
    try:
        data = path.read_bytes()
        name = path.name.lower()
        if name.endswith(".gz"):
            data = gzip.decompress(data)
            name = name[:-3]
        if name.endswith(".jsonl"):
            for i, line in enumerate(data.decode("utf-8").splitlines(), 1):
                if line.strip():
                    json.loads(line)
        elif name.endswith(".json"):
            json.loads(data.decode("utf-8"))
        return None
    except Exception as exc:  # noqa: BLE001 - report every format failure
        return f"{type(exc).__name__}: {str(exc)[:120]}"


def bundle_members(root: Path, manifest: Path, doc: dict) -> tuple[dict[str, bytes], str | None]:
    """Files a manifest delivers inside its own gzip bundle ({"bundle": {path, sha256}}).

    The bundle payload is {"files": {path: {"utf8": text, ...}}}. The bundle's own hash must
    match before any member counts, so a member resolves only from the reviewed bundle bytes.
    """
    b = doc.get("bundle")
    if not (isinstance(b, dict) and looks_like_path(b.get("path")) and str(b["path"]).endswith(".gz")
            and isinstance(b.get("sha256"), str) and HEX.match(b["sha256"])):
        return {}, None
    path = resolve(root, manifest, b["path"], b["sha256"])
    if path is None:
        return {}, f"bundle {b['path']} is missing"
    raw = path.read_bytes()
    if b["sha256"] not in digests(raw):
        return {}, f"bundle {b['path']} sha256 mismatch"
    try:
        files = json.loads(gzip.decompress(raw).decode("utf-8")).get("files") or {}
        return {k: v["utf8"].encode("utf-8") for k, v in files.items()
                if isinstance(v, dict) and isinstance(v.get("utf8"), str)}, None
    except Exception as exc:  # noqa: BLE001
        return {}, f"bundle {b['path']} does not load ({type(exc).__name__})"


def check_student(manifest: Path, doc: dict) -> list[str]:
    """A distillation student manifest: the delivered train file, its rows and the decision totals."""
    errs = []
    train = manifest.parent / "student.train.jsonl"
    if not train.is_file():
        return ["student.train.jsonl missing beside the manifest"]
    data = train.read_bytes()
    if doc["student_train_sha256"] not in digests(data):
        errs.append("student.train.jsonl sha256 does not match student_train_sha256")
    captured, accepted, rejected = doc.get("captured"), doc.get("accepted"), doc.get("rejected")
    if not all(isinstance(n, int) for n in (captured, accepted, rejected)) or captured != accepted + rejected:
        errs.append(f"captured {captured} != accepted {accepted} + rejected {rejected}")
    decisions = doc.get("decisions") or []
    if len(decisions) != captured or sum(1 for d in decisions if d.get("accepted")) != accepted:
        errs.append(f"decisions list ({len(decisions)}) does not match captured/accepted totals")
    lines = [line for line in data.decode("utf-8").splitlines() if line.strip()]
    if len(lines) != accepted:
        errs.append(f"student.train.jsonl has {len(lines)} rows, accepted is {accepted}")
    for i, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            errs.append(f"student.train.jsonl row {i} does not parse")
            continue
        msgs = row.get("messages") if isinstance(row, dict) else None
        if not (isinstance(msgs, list) and msgs and msgs[-1].get("role") == "assistant"):
            errs.append(f"student.train.jsonl row {i} is not a chat row ending in an assistant turn")
    return errs


def check(root: Path) -> dict:
    root = root.resolve()
    rep = {"manifests": 0, "bindings": 0, "verified": 0, "rows_verified": 0, "private_absent": 0,
           "private_verified": 0, "unresolved_other": 0, "unresolved_other_list": [], "failures": [], "code_drift": [], "unresolved_delivered": [],
           "parsed": 0, "parse_failures": [], "gzip_pairs_verified": 0, "student_manifests": 0,
           "bundle_members_verified": 0, "gz_copies_verified": 0, "historical_verified": [], "frozen_verified": 0, "unresolved_frozen": []}
    for manifest in listed_files(root, "evidence/**/*manifest*.json"):
        try:
            doc = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            rep["failures"].append(f"{manifest.relative_to(root).as_posix()}: manifest does not parse ({exc})")
            continue
        rep["manifests"] += 1
        mrel = manifest.relative_to(root).as_posix()
        if "student_train_sha256" in doc:
            rep["student_manifests"] += 1
            rep["failures"].extend(f"{mrel}: {e}" for e in check_student(manifest, doc))
        members, err = bundle_members(root, manifest, doc)
        if err:
            rep["failures"].append(f"{mrel}: {err}")
        for rel, sha, rows, chain, packed, pack in bindings(doc):
            rep["bindings"] += 1
            private = bool(set(chain) & PRIVATE_KEYS)
            frozen = "frozen_hashes" in chain
            if frozen and sha is None:
                rep["failures"].append(f"{mrel}: malformed frozen sha256 for {rel}")
                continue
            if frozen and not pack:
                rep["unresolved_frozen"].append(f"{mrel} [{'/'.join(map(str, chain))}] {rel} (no declared pack)")
                continue
            path = resolve(root, manifest, rel, packed or sha, pack if frozen else None, chain)
            if path is None and rel in members:
                body = members[rel]
                if sha in digests(body):
                    rep["bundle_members_verified"] += 1
                else:
                    rep["failures"].append(f"{mrel}: bundle member sha256 mismatch for {rel}")
                continue
            gz_copy = False
            if path is None and not private and not frozen and not rel.lower().endswith(".gz"):
                # Raw evidence compressed in place (commit 4dc53232): <file>.gz holds the bound bytes.
                path = resolve(root, manifest, rel + ".gz", None, None, chain)
                gz_copy = path is not None
            if path is None:
                if private:
                    rep["private_absent"] += 1
                elif frozen:
                    rep["unresolved_frozen"].append(f"{mrel} [{'/'.join(map(str, chain))}] data/packs/{pack}/{rel}")
                elif set(chain) & DELIVERED_KEYS:
                    rep["unresolved_delivered"].append(f"{mrel} [{'/'.join(map(str, chain))}] {rel}")
                else:
                    rep["unresolved_other"] += 1
                    rep["unresolved_other_list"].append(f"{mrel} [{'/'.join(map(str, chain))}] {rel}")
                continue
            data = path.read_bytes()
            if gz_copy:
                try:
                    data = gzip.decompress(data)
                except Exception:  # noqa: BLE001
                    rep["failures"].append(f"{mrel}: {rel}.gz does not decompress")
                    continue
                rep["gz_copies_verified"] += 1 if sha in digests(data) else 0
                if sha not in digests(data):
                    # F1124: a re-serialized successor verifies only through the packaging receipt's
                    # delivered original (stored and content hashes), as fsi_ft.artifacts.resolve_historical does.
                    err = receipt_original(root, rel, sha)
                    if err is None:
                        rep["historical_verified"].append(f"{mrel}: {rel} verified via evidence/packaging/compression.json original")
                    else:
                        rep["failures"].append(f"{mrel}: sha256 mismatch for {rel} (and its .gz successor): {err}")
                    continue
            if packed is not None:
                if packed not in digests(data):
                    rep["failures"].append(f"{mrel}: compressed sha256 mismatch for {rel}")
                    continue
                try:
                    data = gzip.decompress(data)
                except Exception:  # noqa: BLE001
                    rep["failures"].append(f"{mrel}: {rel} does not decompress")
                    continue
                if sha not in digests(data):
                    rep["failures"].append(f"{mrel}: decompressed sha256 mismatch for {rel}")
                    continue
                rep["gzip_pairs_verified"] += 1
            if sha not in digests(data):
                if private:
                    rep["private_absent"] += 1
                    continue
                if any("code" in str(k) for k in chain):
                    commit = historical_commit(root, path, sha)
                    if commit:
                        rep["code_drift"].append(f"{mrel}: {rel} bound at {commit}, changed since")
                        continue
                rep["failures"].append(f"{mrel}: sha256 mismatch for {rel}")
                continue
            if frozen:
                rep["frozen_verified"] += 1
            rep["private_verified" if private else "verified"] += 1
            if rows is not None and rel.lower().endswith(".jsonl"):
                n = sum(1 for line in data.decode("utf-8").splitlines() if line.strip())
                if n != rows:
                    rep["failures"].append(f"{mrel}: {rel} has {n} rows, manifest says {rows}")
                else:
                    rep["rows_verified"] += 1
    for pattern in ("evidence/**/*.json", "evidence/**/*.jsonl", "evidence/**/*.gz"):
        for path in listed_files(root, pattern):
            if not path.is_file():
                continue
            rep["parsed"] += 1
            err = parse_ok(path)
            if err:
                rep["parse_failures"].append(f"{path.relative_to(root).as_posix()}: {err}")
    rep["code_drift"] = sorted(set(rep["code_drift"]))
    rep["unresolved_other_list"] = sorted(set(rep["unresolved_other_list"]))
    rep["pass"] = not (rep["failures"] or rep["unresolved_delivered"] or rep["unresolved_frozen"] or rep["parse_failures"])
    return rep


def self_test(root: Path) -> bool:
    src = root / "evidence/v2/hc4/r1-90f"
    manifest = json.loads((src / "byte-manifest.json").read_text(encoding="utf-8"))
    reports = manifest["reports"]
    rel = next(iter(reports)) if isinstance(reports, dict) else reports[0]["path"]
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "evidence/v2/hc4/r1-90f"
        shutil.copytree(src, dst)
        target = resolve(Path(tmp), dst / "byte-manifest.json", rel)
        if target is None:
            print(f"self-test: listed report {rel} not found in the copy")
            return False
        with target.open("ab") as fh:
            fh.write(b" ")
        rep = check(Path(tmp))
    caught = any("mismatch" in f for f in rep["failures"])
    print(f"self-test: appended one space to {rel} in a copy of r1-90f: {'detected' if caught else 'MISSED'}")
    return caught and self_test_isolated(root)


def self_test_isolated(root: Path) -> bool:
    """Delivered packs must verify with no ignored outputs/ inputs, and a padded student file must fail."""
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "evidence/v2/hc4"
        shutil.copytree(root / "evidence/v2/hc4", dst, ignore=shutil.ignore_patterns("r1-90f"))
        rep = check(Path(tmp))
        doc = json.loads((dst / "report-manifest.json").read_text(encoding="utf-8"))
        n = len(doc["byte_preserved"])
        good = rep["pass"] and rep["verified"] >= n and rep["gzip_pairs_verified"] >= 1
        print(f"self-test: hc4 alone (no outputs/): {rep['verified']} verified of {n} delivered, "
              f"{rep['gzip_pairs_verified']} gzip pair(s), {len(rep['unresolved_delivered'])} unresolved: {'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "evidence/v2/mc/mc03/live/student"
        shutil.copytree(root / "evidence/v2/mc/mc03/live/student", dst)
        clean = check(Path(tmp))
        with (dst / "student.train.jsonl").open("ab") as fh:
            fh.write(b"{}\n")
        padded = check(Path(tmp))
        good = clean["pass"] and clean["student_manifests"] == 1 and not padded["pass"]
        print(f"self-test: mc03 student alone passes ({clean['pass']}), with one extra {{}} row fails ({not padded['pass']}): "
              f"{'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "evidence/packaging"
        dst.mkdir(parents=True)
        for name in ("amendment-inputs-r1-medium-4096.manifest.json", "amendment-inputs-r1-medium-4096.json.gz"):
            shutil.copy2(root / "evidence/packaging" / name, dst / name)
        clean = check(Path(tmp))
        with (dst / "amendment-inputs-r1-medium-4096.json.gz").open("ab") as fh:
            fh.write(b"\0")
        tampered = check(Path(tmp))
        good = (clean["pass"] and clean["bundle_members_verified"] >= 400 and not clean["unresolved_delivered"]
                and not tampered["pass"])
        print(f"self-test: amendment bundle alone verifies {clean['bundle_members_verified']} members, "
              f"tampered bundle fails ({not tampered['pass']}): {'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        # F1121: frozen input hashes resolve under data/packs/<contract.pack>; a wrong one must fail.
        mrel = "evidence/lab02/trackB/manifest.json"
        doc = json.loads((root / mrel).read_text(encoding="utf-8"))
        pack = doc["runs"]["base"]["contract"]["pack"]
        shutil.copytree(root / "data/packs" / pack, Path(tmp) / "data/packs" / pack)
        (Path(tmp) / mrel).parent.mkdir(parents=True)
        (Path(tmp) / mrel).write_text(json.dumps(doc), encoding="utf-8")
        clean = check(Path(tmp))
        frozen = doc["runs"]["base"]["contract"]["frozen_hashes"]
        key = "test.jsonl" if "test.jsonl" in frozen else next(iter(frozen))
        frozen[key] = "0" * 64
        (Path(tmp) / mrel).write_text(json.dumps(doc), encoding="utf-8")
        tampered = check(Path(tmp))
        caught = any(f"sha256 mismatch for {key}" in f for f in tampered["failures"]) and not tampered["pass"]
        clean_hash = json.loads((root / mrel).read_text(encoding="utf-8"))["runs"]["base"]["contract"]["frozen_hashes"][key]
        frozen[key] = clean_hash[:63]
        (Path(tmp) / mrel).write_text(json.dumps(doc), encoding="utf-8")
        short = check(Path(tmp))
        short_caught = any(f"malformed frozen sha256 for {key}" in f for f in short["failures"]) and not short["pass"]
        frozen[key] = clean_hash
        (Path(tmp) / mrel).write_text(json.dumps(doc), encoding="utf-8")
        shutil.rmtree(Path(tmp) / "data/packs" / pack)
        absent = check(Path(tmp))
        absent_caught = not absent["pass"] and len(absent["unresolved_frozen"]) >= 100
        good = clean["frozen_verified"] >= 100 and not clean["failures"] and caught and short_caught and absent_caught
        print(f"self-test: {mrel} frozen inputs verified {clean['frozen_verified']}, zeroed {key} hash fails ({caught}), "
              f"63-char hash fails ({short_caught}), absent data/packs/{pack} fails ({absent_caught}): "
              f"{'ok' if good else 'FAILED'}")
        ok = ok and good
    ok = self_test_producers(root) and ok
    return ok


def self_test_producers(root: Path) -> bool:
    """F1124-F1126: producer-folder bindings, replay inputs and top-level evidence files."""
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        mrel = "evidence/lab03a/manifest.json"
        for d in ("data/packs/a-extract", "data/prompts", "data/schemas"):
            shutil.copytree(root / d, t / d)
        (t / mrel).parent.mkdir(parents=True)
        doc = json.loads((root / mrel).read_text(encoding="utf-8"))
        (t / mrel).write_text(json.dumps(doc), encoding="utf-8")
        clean = check(t)
        doc["data_sha256"]["a-extract/test.jsonl"] = "0" * 64
        (t / mrel).write_text(json.dumps(doc), encoding="utf-8")
        bad = check(t)
        good = (clean["pass"] and clean["verified"] >= 8
                and not any("[data_sha256]" in u or "[prompts_and_schemas_sha256]" in u for u in clean["unresolved_other_list"])
                and any("sha256 mismatch for a-extract/test.jsonl" in f for f in bad["failures"]) and not bad["pass"])
        print(f"self-test: {mrel} data, prompt and schema bindings verify {clean['verified']} from producer folders, "
              f"zeroed a-extract/test.jsonl fails ({not bad['pass']}): {'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        mrel = "evidence/lab04/t79/replay/manifest.json"
        shutil.copytree(root / "evidence/lab04/t79/replay", t / "evidence/lab04/t79/replay")
        shutil.copytree(root / "labs/lab04/r2", t / "labs/lab04/r2", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        doc = json.loads((root / mrel).read_text(encoding="utf-8"))
        runs = [r for r, v in doc["runs"].items() if isinstance(v, dict) and v.get("rows_file")]
        clean = check(t)
        results = []
        for field, value in (("rows_sha256", "0" * 64), ("rows", doc["runs"]["probe1"]["rows"] + 1)):
            d2 = json.loads(json.dumps(doc))
            d2["runs"]["probe1"][field] = value
            (t / mrel).write_text(json.dumps(d2), encoding="utf-8")
            results.append(not check(t)["pass"])
        (t / mrel).write_text(json.dumps(doc), encoding="utf-8")
        with (t / "evidence/lab04/t79/replay/probe1/validation.jsonl").open("ab") as fh:
            fh.write(b" ")
        results.append(not check(t)["pass"])
        good = (clean["pass"] and clean["rows_verified"] >= len(runs) == 6 and clean["unresolved_other"] == 0
                and clean["verified"] >= 18 and all(results))
        print(f"self-test: {mrel} verifies {clean['verified']} bindings, {clean['rows_verified']} input row counts "
              f"(unresolved {clean['unresolved_other']}); zeroed rows_sha256, wrong rows, changed input bytes fail "
              f"{results}: {'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "evidence/sub").mkdir(parents=True)
        (t / "evidence/top.json").write_text("{not json", encoding="utf-8")
        (t / "evidence/sub/ok.json").write_text("{}", encoding="utf-8")
        git = ["git", "-C", str(t), "-c", "core.autocrlf=false"]
        subprocess.run(git[:3] + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "evidence"], check=True)
        rep = check(t)
        good = rep["parsed"] == 2 and any(p.startswith("evidence/top.json") for p in rep["parse_failures"]) and not rep["pass"]
        print(f"self-test: tracked invalid evidence/top.json is parsed ({rep['parsed']} of 2) and fails: {'ok' if good else 'FAILED'}")
        ok = ok and good
    with tempfile.TemporaryDirectory() as tmp:
        # F1124: Lab 2 preview saved_baselines verify only through the packaging receipt's originals.
        t = Path(tmp)
        mrel = "evidence/lab02/preview/trackA/manifest.json"
        names = ("oss120b", "tuned")
        files = [mrel, "evidence/packaging/compression.json"]
        for n in names:
            files += [f"evidence/lab02/trackA/runs/{n}.json.gz",
                      f"evidence/packaging/originals/evidence/lab02/trackA/runs/{n}.json.gz"]
        for f in files:
            (t / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / f, t / f)
        doc = json.loads((t / mrel).read_text(encoding="utf-8"))
        (t / mrel).write_text(json.dumps({"saved_baselines": doc["saved_baselines"]}), encoding="utf-8")
        clean = check(t)
        results = []
        for n in names:
            orig = t / f"evidence/packaging/originals/evidence/lab02/trackA/runs/{n}.json.gz"
            keep = orig.read_bytes()
            orig.write_bytes(gzip.compress(gzip.decompress(keep) + b" ", mtime=0))
            bad = check(t)
            results.append(not bad["pass"] and any(f"sha256 mismatch for evidence/lab02/trackA/runs/{n}.json" in f for f in bad["failures"]))
            orig.write_bytes(keep)
        good = clean["pass"] and len(clean["historical_verified"]) == 2 and all(results)
        print(f"self-test: {mrel} saved_baselines verify via the packaging receipt "
              f"({len(clean['historical_verified'])} of 2); a changed original fails {results}: {'ok' if good else 'FAILED'}")
        ok = ok and good
    return ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--json", type=Path)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    rep = check(a.root)
    print(f"manifests {rep['manifests']}, bindings {rep['bindings']}, verified {rep['verified']} (rows {rep['rows_verified']}), "
          f"private members absent {rep['private_absent']} / present and verified {rep['private_verified']}, "
          f"other unresolved {rep['unresolved_other']}, files parsed {rep['parsed']}")
    print(f"frozen input hashes verified against data/packs/<pack>: {rep['frozen_verified']}; "
          f"compressed-in-place copies verified: {rep['gz_copies_verified']}")
    for key in ("failures", "unresolved_delivered", "unresolved_frozen", "parse_failures", "code_drift", "historical_verified", "unresolved_other_list"):
        print(f"{key}: {len(rep[key])}")
        for line in rep[key][:40]:
            print(f"  {line}")
    ok = rep["pass"]
    if a.self_test:
        ok = self_test(a.root.resolve()) and ok
    if a.json:
        a.json.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
