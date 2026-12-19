"""Split delivery must verify every part before publishing any restored file."""
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import tarfile

import pytest

_spec = importlib.util.spec_from_file_location("customer_delivery", Path(__file__).parents[1] / "customer_delivery.py")
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
d = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d)


@pytest.fixture
def packet(tmp_path, monkeypatch):
    monkeypatch.setattr(d.cc, "XZ_DICTIONARY_BYTES", 1 << 20)
    monkeypatch.setattr(d, "VOLUME_BYTES", 1000)
    root = tmp_path / "packet"
    root.mkdir()
    files = {name: b"# Test fixture\n" for name in d.PLAIN}
    files["README.md"] = b"# Sample\n\n[Data](data/packs/a/rows.jsonl)\n"
    files["data/packs/a/rows.jsonl"] = d.encoded({"input": random.Random(4).randbytes(6000).hex()})
    files["evidence/example/raw.json"] = d.encoded({"raw": "x" * 1000010})
    files["evidence/example/summary.md"] = b"# Metrics\n\n[Raw](raw.json)\n"
    notebook = {"nbformat":4, "nbformat_minor":5, "metadata": {}, "cells":[
        {"cell_type":"code","execution_count":None,"outputs":[],"metadata":{},"source":["raise RuntimeError('must not execute in reading copy')"],"id":"code"},
        {"cell_type":"markdown","metadata":{},"source":["[Input](../../data/packs/a/rows.jsonl)"],"id":"note"}]}
    files["labs/labx/example.ipynb"] = d.encoded(notebook)
    rev = "a" * 40
    runs = d.migrate(files, rev)
    d.fix_links(files,runs)
    proof = {"source_revision": rev,"preserved":{}}
    report = d.pack(files,proof,set(),root)
    assert len(report["volumes"]) > 1
    return root, report, files, proof


def change_record(root, fn):
    core = root/d.CORE
    r=d.parse((core/d.RECORD).read_bytes())
    fn(r)
    d.finish(core,r)
    return r


def test_cited_original_requires_verbatim_bytes_and_an_external_receipt(monkeypatch):
    name = "evidence/report.md"
    member = f"{d.cc.PROVENANCE}/{name}.original"
    raw = b"Original measurement 0.27\n"
    digest = d.cc.sha256(raw)
    ref = "evidence/history.json"
    row = {"path": name, "sha256": digest, "cited_by": [ref]}
    files = {member: raw, name: raw, ref: d.encoded({name: digest}),
             "PUBLISHED-COPY.json": d.encoded({"kept": [row], "restored": []})}
    provenance = {member: name}
    cited = d.cited_originals(files, provenance)
    assert cited == {member}
    with pytest.raises(ValueError, match="external binding"):
        d.cited_originals({**files, ref: b"{}"}, provenance)
    with pytest.raises(ValueError, match="not verbatim"):
        d.cited_originals({**files, member: raw + b" "}, provenance)
    changes = {name: {"kind": "historical", "original_copy": member, "source_sha256": digest,
                      "delivered_sha256": digest}}
    monkeypatch.setattr(d, "OMITTED_PATHS_SHA256", d.cc.sha256(b"\n"))
    counts = d.omit_duplicates(files, changes, provenance, cited, {})
    assert counts["cited_verbatim"] == counts["kept"] == 1
    assert d.public_changes(files, changes)[name]["cited_verbatim"]


def test_complete_restore_and_no_changes_on_repeat(packet,tmp_path):
    root,report,files,_=packet
    dst=tmp_path/"restored"
    out=d.restore(root,dst)
    assert out["files_verified"]==len(files)
    for name, raw in files.items():
        assert (dst/name).read_bytes()==raw
    assert d.restore(root,dst)["unchanged"] is True
    assert report["core_bytes"]==d.cc.directory_size(root/d.CORE)
    assert report["combined_bytes"]==d.cc.directory_size(root)


@pytest.mark.parametrize("fault",["missing","extra","corrupt","swapped","reordered","duplicate","traversal","manifest","core-extra"])
def test_faults_publish_nothing(packet,tmp_path,fault):
    root,r,_,_=packet
    folder=root/d.SUPPLEMENT
    one,two=[folder/v["name"] for v in r["volumes"][:2]]
    if fault=="missing":
        one.unlink()
    elif fault=="extra":
        (folder/"extra").write_bytes(b"x")
    elif fault=="corrupt":
        raw=one.read_bytes();one.write_bytes(bytes([raw[0]^1])+raw[1:])
    elif fault=="swapped":
        a,b=one.read_bytes(),two.read_bytes();one.write_bytes(b);two.write_bytes(a)
    elif fault=="reordered":
        change_record(root, lambda v:v["volumes"].reverse())
    elif fault=="duplicate":
        change_record(root,lambda v:v["volumes"].append(v["volumes"][0]))
    elif fault=="traversal":
        change_record(root,lambda v:v["volumes"][0].update(name="../evil"))
    elif fault=="manifest":
        change_record(root,lambda v:v.update(files=1))
    else:
        (root/d.CORE/"unexpected").write_bytes(b"x")
    dst=tmp_path/"should-not-exist"
    with pytest.raises((ValueError,OSError)):
        d.restore(root,dst)
    assert not dst.exists()


def test_core_only_is_a_reading_copy_and_lists_missing_volume(packet,tmp_path):
    root,_,_,_=packet
    for path in (root/d.SUPPLEMENT).iterdir():
        path.unlink()
    (root/d.SUPPLEMENT).rmdir()
    dst=tmp_path/"reading"
    result=d.restore(root,dst,core_only=True)
    assert result["core_only"] is True
    book=json.loads((dst/"labs/labx/example.ipynb").read_bytes())
    cells=[cell for cell in book["cells"] if cell["cell_type"]=="code"]
    assert len(cells)==1 and d.FIRST_VOLUME in cells[0]["source"][0]
    exec(cells[0]["source"][0],{})
    assert "raise RuntimeError" in "".join(book["cells"][1]["source"])
    assert not (dst/"data/packs/a/rows.jsonl").exists()
    assert "(CONTENTS.md)" in (dst/"README.md").read_text()
    assert "../../CONTENTS.md" in "".join(book["cells"][2]["source"])


def test_changed_existing_file_not_overwritten(packet,tmp_path):
    root,_,_,_=packet
    dst=tmp_path/"workspace"
    d.restore(root,dst)
    target=dst/"README.md";target.write_bytes(b"my notes")
    with pytest.raises(FileExistsError):
        d.restore(root,dst)
    assert target.read_bytes()==b"my notes"


@pytest.mark.parametrize("suffix,link", [
    ("md", "[rule]({})"),
    ("html", "<a href='{}'>rule</a>"),
])
def test_reading_evidence_labels_only_omitted_internal_notes(suffix, link):
    name = "evidence/lab/summary." + suffix
    omitted = "../../docs/" + "T123-PLAN.md#rule"
    included = "../../docs/labs/lab01.md"
    url = "https://example.com/" + omitted
    original = " ".join(link.format(target) for target in (omitted, included, url)).encode()
    public = d.cc.reading_evidence(name, original)
    assert public == ("rule (build note omitted) " + link.format(included) + " " + link.format(url)).encode()
    assert d.cc.reading_evidence("labs/lab/summary." + suffix, original) == original


def test_preview_bytes_are_independently_bound(packet, tmp_path):
    root, _, _, _ = packet
    _, index, archives = d.check_packet(root, True)
    stage = tmp_path / "preview"
    stage.mkdir()
    d.unpack(archives[d.CORE], d.CORE, index, stage)
    contents = (root / d.CORE / d.cc.CONTENTS).read_bytes()
    row = index["README.md"]
    assert row["reading"]["sha256"] != row["sha256"]
    row["reading"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="mismatch"):
        d.reading_view(stage, index, contents)


def test_deterministic_packet_including_self_sized_metadata(packet,tmp_path):
    root,r,files,proof=packet
    other=tmp_path/"again";other.mkdir()
    d.pack(files,proof,set(),other)
    before={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
    after={p.relative_to(other).as_posix():p.read_bytes() for p in other.rglob("*") if p.is_file()}
    assert before==after


def test_materialized_inputs_are_verified_and_separate(packet,tmp_path):
    root,r,files,_=packet
    dst=tmp_path/"workspace";d.restore(root,dst)
    digest=hashlib.sha256((dst/d.RUNS).read_bytes()).hexdigest()
    with d.logical_inputs(dst,r["source_revision"],tmp_path) as view:
        assert view != dst
        assert (view/"evidence/example/raw.json").stat().st_size > 1000000
        assert not (view/"evidence/example/raw.json.gz").exists()
    assert not view.exists()
    assert (dst/"evidence/example/raw.json.gz").is_file()
    assert not (dst/"evidence/example/raw.json").exists()
    assert hashlib.sha256((dst/d.RUNS).read_bytes()).hexdigest()==digest
    with pytest.raises(ValueError):
        with d.logical_inputs(dst,r["source_revision"],dst):pass


def test_plain_and_compressed_reads_and_link_recovery(packet, tmp_path):
    root, report, files, _ = packet
    dst = tmp_path / "combined"
    d.restore(root, dst)
    name = "evidence/example/raw.json"
    doc = "evidence/example/summary.md"
    original = b"# Metrics\n\n[Raw](raw.json)\n"
    edits = {doc: {"before": d.cc.sha256(original), "after": d.cc.sha256(files[doc])}}
    raw = d.read_logical(dst, name)
    with d.logical_inputs(dst, report["source_revision"], tmp_path, links=edits) as view:
        assert (view / doc).read_bytes() == original
        assert d.read_logical(view, name) == raw
    assert (dst / doc).read_bytes() == files[doc]
    edits[doc]["before"] = "0" * 64
    with pytest.raises(ValueError, match="original document links"):
        with d.logical_inputs(dst, report["source_revision"], tmp_path, links=edits):
            pytest.fail("A changed report must never reach a builder")
    (dst / name).write_bytes(raw)
    with pytest.raises(ValueError, match="Ambiguous"):
        d.read_logical(dst, name)
    (dst / name).unlink()
    (dst / (name + ".gz")).write_bytes(gzip.compress(b"changed"))
    with pytest.raises(ValueError, match="mismatch"):
        d.read_logical(dst, name)


@pytest.mark.parametrize("fault",["shadow","payload","container","revision","blob"])
def test_run_identity_fails_closed(packet,tmp_path,fault):
    root,r,_,_=packet
    dst=tmp_path/"workspace";d.restore(root,dst)
    runs=d.parse((dst/d.RUNS).read_bytes())
    row=runs["runs"]["evidence/example/raw.json"]
    if fault=="shadow":
        (dst/row["logical_path"]).write_bytes(b"{}")
    elif fault=="revision":
        r["source_revision"]="b"*40
    elif fault=="blob":
        row["git_blob"]="0"*40
        (dst/d.RUNS).write_bytes(d.encoded(runs))
    else:
        row[fault]["sha256"]="0"*64
        (dst/d.RUNS).write_bytes(d.encoded(runs))
    with pytest.raises(ValueError):
        d.verify_runs(dst,r["source_revision"])


def test_migration_preserves_logical_bytes_and_never_compresses_contracts():
    files={"evidence/a/candidate.json":d.encoded({"x":"q"*1000000}),
           "evidence/a/plan.json":d.encoded({"x":"q"*1000000}),
           "evidence/lab04/t79/replay/main1/test.jsonl":d.encoded({"x":"q"*1000000})}
    original=dict(files)
    mapping=d.migrate(files,"e"*40)
    assert set(mapping)=={"evidence/a/candidate.json"}
    row=mapping["evidence/a/candidate.json"]
    assert row["payload"]==d.binding(original[row["logical_path"]])
    raw = original[row["logical_path"]]
    assert row["git_blob"] == hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    assert files[row["stored_path"]]==d.cc.canonical_gzip(original[row["logical_path"]])
    assert files["evidence/a/plan.json"]==original["evidence/a/plan.json"]


def test_migration_refuses_ambiguous_paths():
    files={"evidence/a/raw.json":d.encoded({"x":"q"*1000000}),"evidence/a/raw.json.gz":b"bad"}
    with pytest.raises(ValueError, match="Ambiguous"):
        d.migrate(files,"e"*40)


def test_migration_refuses_rewritten_originals():
    files = {"evidence/a/raw.json": d.encoded({"x": "q" * 1000000})}
    with pytest.raises(ValueError, match="pinned Git input"):
        d.migrate(files, "e" * 40, {"evidence/a/raw.json": b"{}"})


@pytest.mark.parametrize("fault", [None, "committed_sha256", "source_sha256", "published_sha256",
                                   "changed", "duplicate", "missing", "raw", "safe"])
def test_redacted_prose_requires_complete_relabel_chain(fault):
    name = "evidence/SPEND.md"
    original, safe, final = b"internal names and policy", b"internal names", b"public labels"
    changes = {name: {"source_sha256": d.cc.sha256(original), "delivered_sha256": d.cc.sha256(safe)}}
    row = {"path": name, "committed_sha256": d.cc.sha256(original), "source_sha256": d.cc.sha256(safe),
           "published_sha256": d.cc.sha256(final)}
    if fault in row:
        row[fault] = "0" * 64
    if fault == "safe":
        safe = b"unverified"
    if fault == "raw":
        final = original
        row["published_sha256"] = d.cc.sha256(original)
    if fault == "changed":
        final += b"!"
    entries = {"duplicate": [row, row], "missing": []}.get(fault, [row])
    files = {name: final, "PUBLISHED-COPY.json": d.encoded({"files": entries})}
    if fault:
        with pytest.raises(ValueError):
            d.keep_redactions(files, {name: safe}, changes)
    else:
        assert d.keep_redactions(files, {name: safe}, changes) == []
        assert files[name] == final


@pytest.mark.parametrize("fault", [None, "restored", "input", "output", "collision", "unknown", "duplicate"])
def test_relabel_overlay_imports_only_bound_edits(tmp_path, fault):
    files = {"labs/old.py": b"source", "evidence/input.md": b"safe", "NOTICE": b"same"}
    change = {"path": "labs/old.py", "source_sha256": d.cc.sha256(b"source"),
              "published_sha256": d.cc.sha256(b"public")}
    restored = {"path": "evidence/input.md", "export_sha256": d.cc.sha256(b"safe"),
                "sha256": d.cc.sha256(b"original")}
    record = {"files": [change], "restored": [restored],
              "renamed": [{"from": "labs/old.py", "to": "labs/new.py"}]}
    if fault == "restored":
        restored["sha256"] = "0" * 64
    if fault in ("input", "output"):
        change["source_sha256" if fault == "input" else "published_sha256"] = "0" * 64
    if fault == "collision":
        record["renamed"][0]["to"] = "NOTICE"
    if fault == "unknown":
        change["path"] = "extra"
    if fault == "duplicate":
        record["files"].append(change)
    d.write_tree(tmp_path, {"labs/new.py": b"public", "evidence/input.md": b"original",
                            "extra": b"ignore me", "PUBLISHED-COPY.json": d.encoded(record)})
    changes = {"evidence/input.md": {"source_sha256": d.cc.sha256(b"original")}}
    if fault:
        with pytest.raises(ValueError):
            d.apply_relabels(files, tmp_path, changes)
    else:
        d.apply_relabels(files, tmp_path, changes)
        assert files == {"labs/new.py": b"public", "evidence/input.md": b"original", "NOTICE": b"same",
                         "PUBLISHED-COPY.json": d.encoded(record)}


def test_private_metadata_restored_by_publisher_is_redacted_again():
    name = "evidence/example.json"
    original, safe = b"original", b"redacted"
    changes = {name: {"source_sha256": d.cc.sha256(original), "delivered_sha256": d.cc.sha256(safe)}}
    record = {"note": "Original hashes", "files": [], "restored": [{"path": name}],
              "kept": [{"path": name}], "rebound": []}
    files = {name: original, "PUBLISHED-COPY.json": d.encoded(record)}
    assert d.keep_redactions(files, {name: safe}, changes) == [name]
    assert files[name] == safe
    updated = d.parse(files["PUBLISHED-COPY.json"])
    assert not updated["restored"] and not updated["kept"]
    assert updated["rebound"][0]["published_sha256"] == d.cc.sha256(safe)
    assert d.keep_redactions(files, {name: safe}, changes) == []


@pytest.mark.parametrize("mode",["symlink","duplicate","extra","wrong-data","too-large"])
def test_tar_member_validation(packet,tmp_path,mode):
    root,r,_,_=packet
    _,index,archive=d.check_packet(root,False)
    names=sorted(n for n,row in index.items() if row["part"]=="core")
    buffer=io.BytesIO()
    with tarfile.open(fileobj=buffer,mode="w:xz") as tar:
        for i,name in enumerate(names):
            row=index[name]
            content=b"x"
            member=tarfile.TarInfo(name)
            member.size=len(content)
            if i==0:
                if mode=="symlink":
                    member.type=tarfile.SYMTYPE;member.linkname="../../outside"
                elif mode=="duplicate":
                    member.name=names[-1]
                elif mode=="extra":
                    member.name="../out"
                elif mode=="too-large":
                    member.size=2000000000
                    with pytest.raises(OSError):
                        tar.addfile(member,io.BytesIO(content))
                    break
            tar.addfile(member,io.BytesIO(content))
    dst=tmp_path/"scratch";dst.mkdir()
    with pytest.raises((ValueError,OSError)):
        d.unpack(buffer.getvalue(),"core",index,dst)


def test_restoration_requires_separate_target(packet):
    root,_,_,_=packet
    for destination in (root,root/d.CORE/"nested",root/d.SUPPLEMENT/"nested"):
        with pytest.raises(ValueError):
            d.restore(root,destination)


@pytest.mark.parametrize("location", ["none", "capture", "original", "notebook", "metadata", "compressed"])
def test_inspect_decoded_archive_layers(tmp_path, monkeypatch, location):
    import check_sealed_absent as sealed
    import validate_customer_copy as validator

    item = {"input": "synthetic withheld example", "label": 5}
    raw = d.encoded(item)
    safe = d.encoded({"input": "ordinary sample"})
    source, workspace, core, scratch = [tmp_path / n for n in ("source", "tree", "core", "scratch")]
    for folder in (workspace, core, scratch):
        folder.mkdir()
    sample = source / "data/packs/a-code/sealed-v3/sealed.jsonl"
    sample.parent.mkdir(parents=True)
    sample.write_bytes(raw)
    monkeypatch.setattr(sealed, "load_sealed",
                        lambda root: ({sealed.canonical(item)}, {item["input"]}, 1, 1))
    monkeypatch.setattr(d, "scan_tree", lambda *a, **kw: None)
    monkeypatch.setattr(validator, "amendment_inputs",
                        lambda root: ({}, {"case": raw if location == "capture" else safe}, {}))
    for name in (d.RECORD, "README.md", d.cc.CONTENTS):
        (core / name).write_bytes(safe)
    (core / d.INVENTORY).write_bytes(gzip.compress(raw if location == "metadata" else safe))
    (workspace / "sample.jsonl").write_bytes(safe)
    (workspace / "values.json.gz").write_bytes(gzip.compress(raw if location == "compressed" else safe))
    (workspace / "history.json.original").write_bytes(raw if location == "original" else safe)
    (workspace / "lab.ipynb").write_bytes(raw if location == "notebook" else safe)
    if location == "none":
        d.check_objects(source, workspace, core, scratch, {})
    else:
        with pytest.raises(ValueError, match="Sealed content"):
            d.check_objects(source, workspace, core, scratch, {})


def test_compressed_negative_control_fails_when_scanner_misses_row(tmp_path):
    import check_sealed_absent as sealed
    with pytest.raises(ValueError, match="not detected"):
        d.require_gzip_detection(sealed, tmp_path, b'{"input":"sample"}', set(), set())
