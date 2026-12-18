"""Mixed-source selector handoff fixtures. No real replay or held-out items."""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.round3 import recovery_select as select, heldout_recovery
from labs.round3.tests.test_recovery_select_continuation import selection_world


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@pytest.fixture
def mixed(selection_world, monkeypatch):
    w = selection_world
    # This fixture isolates the legacy replay/current-continuation handoff.
    monkeypatch.setattr(select, "HISTORICAL_IDS", select.LEGACY_HISTORICAL_IDS)
    values = [w.candidate(1, continued=True), w.candidate(2, invalid=2),
              w.candidate(3, invalid=3, continued=True)]
    historical = values[0]
    cid = historical["candidate_id"]
    snapshot = w.root / "outputs/T83/pinned-source"
    inputs = {}

    def put(relative, raw, *, history=False):
        w.files[relative] = raw
        target = w.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        if history:
            target = snapshot / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            inputs[relative] = sha(raw)
        return {"path": relative, "sha256": sha(raw)}

    for key in select.CONTINUATION_KEYS:
        historical[key] = put(historical[key]["path"], b'{"fixture":"registration"}', history=True)
    for index, row in enumerate(historical["rows"]):
        relative = f"evidence/round3/recovery/bs1-r1/validation/{cid}/sample0/responses/{sha(str(index).encode())}.json"
        reference = put(relative, str(index).encode(), history=True)
        row["raw_reference"].update(reference)
    historical["rows_sha256"] = select.canonical_hash(historical["rows"])
    historical["candidate_sha256"] = select.canonical_hash(
        {key: value for key, value in historical.items() if key != "candidate_sha256"})
    w.rebuilt[cid] = deepcopy(historical)
    references = {}
    for candidate in values:
        current = candidate["candidate_id"]
        continuation = select._continuation_references(candidate)
        relative = ((Path(continuation[0]["path"]).parent / "candidate.json").as_posix() if continuation
                    else f"evidence/round3/recovery/bs1-r1/validation/{current}/candidate.json")
        references[current] = put(relative, json.dumps(candidate).encode(), history=current == cid)
    source = "labs/round3/evaluate.py"
    (snapshot / source).parent.mkdir(parents=True, exist_ok=True)
    (snapshot / source).write_bytes(b"historical source")
    source_map = {source: sha(b"historical source")}
    journal = historical["rows"][0]["raw_reference"]["path"].replace("evidence/", "outputs/", 1)
    (snapshot / journal).parent.mkdir(parents=True, exist_ok=True)
    (snapshot / journal).write_bytes(b"0")
    entries = [{"candidate_id": cid, "snapshot_id": "q93", "mode": "continuation",
        "candidate_reference": references[cid], "registration_reference": historical["continuation_reference"],
        "segment_reference": historical["continuation_segment_reference"]}]
    entries.extend({"candidate_id": extra} for extra in sorted(select.LEGACY_HISTORICAL_IDS - {cid}))
    plan = json.dumps({"entries": entries}).encode()
    for name in select.REPLAY_FILES:
        w.files[name] = plan if name == select.REPLAY_PLAN else ("committed " + name).encode()
    monkeypatch.setattr(select, "REPLAY_PLAN_SHA256", sha(plan))
    sources = {name: sha(w.files[name]) for name in select.REPLAY_FILES}
    marker = object()

    @dataclass
    class Fresh:
        candidate: dict
        receipt: dict
        _seal: object
        _candidate_digest: str
        _receipt_digest: str

    proof = {"candidate_id": cid, "candidate_reference": references[cid],
        "candidate_sha256": historical["candidate_sha256"], "snapshot_id": "q93",
        "snapshot_head": "b" * 40, "source_commit": "a" * 40, "source_hashes": source_map,
        "mode": "continuation", "byte_identical": True, "n": 600, "service_response_n": 600,
        "dispatch_closure_n": 0, "inputs_rechecked_after_reconstruction": True,
        "project_bytecode_cache_used": False, "boundary_source_sha256": "c" * 64,
        "boundary_catalog_sha256": "d" * 64, "cloud_calls": 0, "selection_allowed": False,
        "published": False, "input_hashes": inputs, "ignored_journal_hashes": {journal: sha(b"0")}}
    expected_samples = {name for name in inputs if "/sample0/" in name or "/sample1/" in name}
    expected_journals = set(proof["ignored_journal_hashes"])
    monkeypatch.setattr(select, "_historical_manifest_paths",
        lambda *args: (set(expected_samples), set(expected_journals)))
    state = SimpleNamespace(w=w, values=values, references=references, cid=cid, snapshot=snapshot,
        proof=proof, calls=[], behavior="valid", sources=sources)

    def replay(entry, *, timeout):
        assert timeout == 2400
        state.calls.append(entry["candidate_id"])
        candidate, receipt = deepcopy(historical), deepcopy(state.proof)
        result = Fresh(candidate, receipt, marker, select.canonical_hash(candidate), select.canonical_hash(receipt))
        if state.behavior == "dictionary": return {"candidate": candidate, "receipt": receipt}
        if state.behavior == "wrong_seal": result._seal = object()
        if state.behavior == "mutated_candidate": candidate["rows"][0]["record_exact"] = 0
        if state.behavior == "mutated_receipt": receipt["n"] = 599
        return result

    bridge = SimpleNamespace(FreshReplay=Fresh, _FRESH_REPLAY=marker, canonical=select.canonical_hash,
        BOUNDARY_SOURCE_SHA256="c" * 64, BOUNDARY_CATALOG_SHA256="d" * 64,
        ROOTS={"q93": "outputs/T83/pinned-source"}, replay=replay, validate_entry=lambda entry: None,
        load_catalog=lambda: {"q93": SimpleNamespace(identifier="q93", root=snapshot,
            sources=source_map, source_commit="a" * 40)},
        verify_snapshot=lambda snapshot: "b" * 40, safe_relative=lambda name: name,
        boundary_module=lambda: SimpleNamespace(plain_path=lambda path: path.resolve()),
        git_read=lambda root, *args: (root / args[1].split(":", 1)[1]).read_bytes())
    monkeypatch.setattr(select, "_replay_bridge", lambda root: (bridge, dict(sources)))
    return state


def choose(mixed):
    return select.select_candidates(mixed.values, "a-extract", root=mixed.w.root,
        candidate_references=mixed.references, resamples=40)


def test_mixed_historical_and_current_candidates_keep_registered_rank_and_invalid_gate(mixed):
    value = choose(mixed)
    choice = value["selections"]["a-extract"]
    assert choice["selected_candidate_id"] == mixed.cid
    assert [row["eligible"] for row in choice["runs"]] == [True, True, False]
    assert mixed.calls == [mixed.cid]
    assert mixed.w.calls == [("plain", mixed.values[1]["candidate_id"]),
                            ("continued", mixed.values[2]["candidate_id"])]
    assert value["candidate_artifacts"] == mixed.references
    assert set(value["historical_replays"]) == {mixed.cid}
    assert value["historical_source_sha256"] == {
        "q93/labs/round3/evaluate.py": sha(b"historical source")}
    assert select.CONTINUATION_SOURCE in value["source_sha256"]
    assert mixed.sources.items() <= value["source_sha256"].items()


@pytest.mark.parametrize("behavior", ["dictionary", "wrong_seal", "mutated_candidate", "mutated_receipt"])
def test_serialized_or_mutated_replay_never_authorizes_ranking(mixed, behavior):
    mixed.behavior = behavior
    with pytest.raises(ValueError, match="fresh process-local"):
        choose(mixed)
    assert mixed.w.calls == []


@pytest.mark.parametrize("defect", ["omitted_raw", "changed_raw", "wrong_source", "wrong_candidate", "incomplete",
                                   "unrelated_journal", "sealed_journal"])
def test_replay_receipt_and_raw_dependencies_are_rechecked(mixed, defect):
    if defect == "omitted_raw":
        mixed.proof["input_hashes"].pop(mixed.values[0]["rows"][0]["raw_reference"]["path"])
    elif defect == "changed_raw":
        (mixed.snapshot / mixed.values[0]["rows"][0]["raw_reference"]["path"]).write_bytes(b"changed")
    elif defect == "wrong_source": mixed.proof["source_commit"] = "f" * 40
    elif defect == "wrong_candidate": mixed.proof["candidate_id"] = mixed.values[1]["candidate_id"]
    elif defect == "unrelated_journal": mixed.proof["ignored_journal_hashes"]["outputs/unrelated/secret.json"] = "f" * 64
    elif defect == "sealed_journal": mixed.proof["ignored_journal_hashes"]["outputs/sealed-v3/items.jsonl"] = "f" * 64
    else: mixed.proof["n"] = 599
    with pytest.raises(ValueError, match="manifest|dependency bytes|receipt differs"):
        choose(mixed)


@pytest.mark.parametrize("defect", ["missing_epoch", "extra_epoch", "wrong_path", "wrong_hash"])
def test_explicit_candidate_map_is_exact_and_cannot_reroute_a_candidate(mixed, defect):
    if defect == "missing_epoch": mixed.references.pop(mixed.values[2]["candidate_id"])
    elif defect == "extra_epoch": mixed.references["another"] = deepcopy(mixed.references[mixed.cid])
    elif defect == "wrong_path": mixed.references[mixed.cid]["path"] = "data/packs/a-extract/sealed-v3/items.jsonl"
    else: mixed.references[mixed.cid]["sha256"] = "f" * 64
    with pytest.raises(ValueError, match="complete grid|exact parent|artifact bytes"):
        choose(mixed)
    assert mixed.calls == []


@pytest.fixture(scope="module")
def sample_namespace(tmp_path_factory):
    root = tmp_path_factory.mktemp("historical-sample-membership")
    cid, operation = "a-extract-e1-lr03-bs1-r1", "a-extract-e1-resume2"
    relative = f"round3/recovery/bs1-r1/validation/{cid}/continuations/{operation}"
    for scope in ("evidence", "outputs"):
        for index in (0, 1):
            for kind in ("intents", "responses"):
                directory = root / scope / relative / f"sample{index}" / kind
                directory.mkdir(parents=True)
                for ordinal in range(300):
                    (directory / (sha(f"{index}/{ordinal}".encode()) + ".json")).write_bytes(b"fixture")
    entry = {"candidate_id": cid, "mode": "continuation", "candidate_reference": {
        "path": f"evidence/{relative}/candidate.json", "sha256": "a" * 64}}
    boundary = SimpleNamespace(plain_path=lambda path: path.resolve(), LOCK_OPERATIONS=())
    bridge = SimpleNamespace(boundary_module=lambda: boundary)
    return SimpleNamespace(root=root, relative=relative, entry=entry, bridge=bridge,
        snapshot=SimpleNamespace(root=root))


def test_manifest_membership_requires_both_complete_samples(sample_namespace):
    s = sample_namespace
    public, private = select._historical_manifest_paths(s.entry, s.snapshot, s.root, s.bridge)
    assert len(public) == len(private) == 1200
    assert sum("/sample1/responses/" in name for name in public) == 300
    assert sum("/sample1/intents/" in name for name in private) == 300


@pytest.mark.parametrize("defect", ["removed_public_sample1", "removed_private_sample1", "extra_private", "unexpected_file"])
def test_manifest_membership_rejects_removed_second_sample_and_extra_files(sample_namespace, defect):
    s = sample_namespace
    scope = "evidence" if defect == "removed_public_sample1" else "outputs"
    directory = s.root / scope / s.relative / "sample1/responses"
    if defect.startswith("removed"):
        path = next(directory.iterdir())
        original = path.read_bytes()
        path.unlink()
    else:
        path = directory / (("f" * 64 + ".json") if defect == "extra_private" else "unexpected.txt")
        original = None
        path.write_bytes(b"unexpected")
    try:
        with pytest.raises(ValueError, match="membership changed|both samples|unexpected file"):
            select._historical_manifest_paths(s.entry, s.snapshot, s.root, s.bridge)
    finally:
        if original is None:
            path.unlink()
        else:
            path.write_bytes(original)


def test_admission_metadata_checks_dependencies_without_a_fresh_replay_or_ranking(mixed):
    selected = choose(mixed)
    mixed.calls.clear()
    context = select.replay_context(mixed.values, mixed.references, root=mixed.w.root,
        receipts=selected["historical_replays"], execute=False)
    assert context["fresh"] == {} and mixed.calls == []
    assert all(selected[key] == value for key, value in context["metadata"].items())
    assert context["files"]


def admission_reference(mixed, selected):
    # Metadata admission rechecks these frozen inputs even when rebuilding and
    # ranking are disabled. Keep the in-memory committed-file fixture complete.
    mixed.w.files[select.recovery.REGISTRATION] = json.dumps(mixed.w.spec).encode()
    mixed.w.files[select.recovery.AMENDMENT] = b'{"fixture":"amendment"}'
    relative = "evidence/round3/recovery/bs1-r1/selection/a-extract.json"
    raw = json.dumps(selected).encode()
    mixed.w.files[relative] = raw
    return {"path": relative, "sha256": sha(raw)}


def test_heldout_metadata_admission_uses_explicit_paths_and_exact_dependency_union(mixed):
    selected = choose(mixed)
    reference = admission_reference(mixed, selected)
    mixed.calls.clear()
    mixed.w.calls.clear()
    actual, _, files = heldout_recovery.load_selection(reference, ["a-extract"],
        root=mixed.w.root, rebuild=False)
    assert actual == selected and mixed.calls == mixed.w.calls == []
    for name in (select.recovery.REGISTRATION, select.recovery.AMENDMENT):
        assert files[name] == sha(mixed.w.files[name])
    assert all(ref["path"] in files for ref in mixed.references.values())
    assert "outputs/T83/pinned-source/labs/round3/evaluate.py" in files
    assert select.CONTINUATION_SOURCE in files


@pytest.mark.parametrize("defect", ["missing_source", "extra_source", "extra_historical_source",
                                   "missing_historical_input", "missing_artifact", "partial_extension"])
def test_heldout_admission_rejects_extra_and_missing_dependencies_without_reranking(mixed, defect):
    selected = choose(mixed)
    if defect == "missing_source": selected["source_sha256"].pop(select.CONTINUATION_SOURCE)
    elif defect == "extra_source": selected["source_sha256"]["labs/foreign.py"] = "f" * 64
    elif defect == "extra_historical_source": selected["historical_source_sha256"]["q93/labs/foreign.py"] = "f" * 64
    elif defect == "missing_historical_input": selected["historical_input_sha256"].pop(next(iter(selected["historical_input_sha256"])))
    elif defect == "missing_artifact": selected["candidate_artifacts"].pop(mixed.cid)
    else: del selected["historical_source_sha256"]
    selected["selection_sha256"] = select.canonical_hash(
        {key: value for key, value in selected.items() if key != "selection_sha256"})
    reference = admission_reference(mixed, selected)
    mixed.calls.clear()
    mixed.w.calls.clear()
    with pytest.raises(ValueError, match="dependency map|complete grid|missing exact"):
        heldout_recovery.load_selection(reference, ["a-extract"], root=mixed.w.root, rebuild=False)
    assert mixed.calls == mixed.w.calls == []


def test_q93_private_sample_cannot_change_even_when_receipt_hash_is_recomputed(mixed):
    journal = next(iter(mixed.proof["ignored_journal_hashes"]))
    (mixed.snapshot / journal).write_bytes(b"changed private bytes")
    mixed.proof["ignored_journal_hashes"][journal] = sha(b"changed private bytes")
    with pytest.raises(ValueError, match="differs from its exact public archive"):
        choose(mixed)


@pytest.fixture
def q102_first_score(monkeypatch, tmp_path):
    snapshot = SimpleNamespace(source_commit="a" * 40, sources={"labs/round3/evaluate.py": "b" * 64})
    value = {"schema_version": 1, "snapshots": {"q102": {"source_commit": snapshot.source_commit,
        "sources": snapshot.sources}}}
    catalog = json.dumps(value).encode()
    monkeypatch.setattr(select, "Q102_CATALOG_SHA256", sha(catalog))
    candidate = {"candidate_id": select.Q102_CID, "candidate_sha256": "c" * 64}
    artifact = {"path": select.Q102_BASE + "candidate.json", "sha256": "d" * 64}
    receipt = {"task": "T107", "kind": "round3-first-score-from-complete-saved-capture",
        "candidate_id": select.Q102_CID, "candidate_path": artifact["path"],
        "candidate_sha256": candidate["candidate_sha256"], "candidate_file_sha256": artifact["sha256"],
        "registration_reference": deepcopy(select.Q102_REGISTRATION), "segment_reference": deepcopy(select.Q102_SEGMENT),
        "source_catalog_reference": {"path": select.Q102_CATALOG, "sha256": sha(catalog)},
        "snapshot_id": "q102", "source_commit": snapshot.source_commit, "source_hashes": snapshot.sources,
        "n": 600, "service_response_n": 600, "dispatch_closure_n": 0, "first_scoring": True,
        "byte_identical_to_prior_candidate": None, "inputs_rechecked_after_reconstruction": True,
        "project_bytecode_cache_used": False, "cloud_calls": 0, "heldout_opened": False,
        "ranking_performed": False, "selection_allowed": False}
    monkeypatch.setattr(select.recovery, "_committed", lambda root, name:
        catalog if name == select.Q102_CATALOG else json.dumps(receipt).encode())
    return SimpleNamespace(candidate=candidate, artifact=artifact, catalog={"q102": snapshot},
        receipt=receipt, root=tmp_path)


def test_q102_requires_first_scoring_before_a_source_bound_replay(q102_first_score):
    q = q102_first_score
    entry, sources = select._q102_entry(q.candidate, q.artifact, q.catalog, q.root)
    assert entry["mode"] == "q102_chain" and entry["snapshot_id"] == "q102"
    assert entry["candidate_reference"] == q.artifact
    assert set(sources) == {select.Q102_CATALOG, select.Q102_FIRST_SCORE}


@pytest.mark.parametrize("defect", ["prior_equality", "incomplete", "source", "artifact", "registration", "heldout"])
def test_q102_first_score_receipt_cannot_claim_prior_equality_or_change_inputs(q102_first_score, defect):
    q = q102_first_score
    if defect == "prior_equality": q.receipt["byte_identical_to_prior_candidate"] = True
    elif defect == "incomplete": q.receipt["n"] = 599
    elif defect == "source": q.receipt["source_commit"] = "f" * 40
    elif defect == "artifact": q.receipt["candidate_file_sha256"] = "f" * 64
    elif defect == "registration": q.receipt["registration_reference"]["sha256"] = "f" * 64
    else: q.receipt["heldout_opened"] = True
    with pytest.raises(ValueError, match="exact complete first-score"):
        select._q102_entry(q.candidate, q.artifact, q.catalog, q.root)


@pytest.fixture(scope="module")
def q102_sample_namespace(tmp_path_factory):
    root = tmp_path_factory.mktemp("q102-sample-membership")
    base = "round3/recovery/bs1-r1/validation/" + select.Q102_CID
    origins = [("", 0, 16), ("/continuations/a-extract-e2-cont1", 16, 77),
               ("/continuations/a-extract-e2-cont3", 77, 300)]
    for tail, start, end in origins:
        for index in (0, 1):
            ordinals = range(start, end) if index == 0 else range(300) if end == 300 else []
            for kind in ("intents", "responses"):
                for ordinal in ordinals:
                    filename = sha(f"{index}/{ordinal}".encode()) + ".json"
                    for scope in (("evidence", "outputs") if end == 300 else ("evidence",)):
                        path = root / scope / (base + tail) / f"sample{index}" / kind / filename
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(b"fixture")
    entry = {"candidate_id": select.Q102_CID, "mode": "q102_chain", "candidate_reference": {
        "path": select.Q102_BASE + "candidate.json", "sha256": "a" * 64}}
    bridge = SimpleNamespace(boundary_module=lambda: SimpleNamespace(plain_path=lambda path: path.resolve()))
    return SimpleNamespace(root=root, base=base, entry=entry, bridge=bridge, snapshot=SimpleNamespace(root=root))


def test_q102_manifest_keeps_three_public_origins_and_only_actual_private_origin(q102_sample_namespace):
    q = q102_sample_namespace
    public, private = select._historical_manifest_paths(q.entry, q.snapshot, q.root, q.bridge)
    assert len(public) == 1200 and len(private) == 1046
    assert all("/a-extract-e2-cont3/" in path for path in private)


def test_q102_manifest_rejects_a_new_private_folder_for_an_archived_origin(q102_sample_namespace):
    q = q102_sample_namespace
    folder = q.root / "outputs" / q.base / "sample0/responses"
    folder.mkdir(parents=True)
    try:
        with pytest.raises(ValueError, match="absent private sample"):
            select._historical_manifest_paths(q.entry, q.snapshot, q.root, q.bridge)
    finally:
        folder.rmdir()


@pytest.mark.parametrize("filename", ["guard-intent.json", "guard-state.json"])
def test_q93_guard_metadata_remains_hash_bound_without_a_sample_archive_counterpart(mixed, monkeypatch, filename):
    journal = "outputs/round3/measurement-hosts/a-code-e1-resume1/" + filename
    raw = b'{"task":"T83","operation_id":"a-code-e1-resume1","fixture":"historical guard metadata"}'
    path = mixed.snapshot / journal
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    mixed.proof["ignored_journal_hashes"][journal] = sha(raw)
    original = select._historical_manifest_paths
    def with_guard(*args):
        public, private = original(*args)
        return public, private | {journal}
    monkeypatch.setattr(select, "_historical_manifest_paths", with_guard)
    assert journal.replace("outputs/", "evidence/", 1) not in mixed.proof["input_hashes"]
    selected = choose(mixed)
    assert selected["historical_input_sha256"]["q93/" + journal] == sha(raw)
    path.write_bytes(b"changed guard metadata")
    with pytest.raises(ValueError, match="dependency bytes changed"):
        select.replay_context(mixed.values, mixed.references, root=mixed.w.root,
            receipts=selected["historical_replays"], execute=False)


@pytest.fixture
def q102_committed_archive(tmp_path):
    """Reproduce later MAIN capture files absent from the historical Git tree."""
    import subprocess
    root, old = tmp_path / "main", tmp_path / "snapshot"
    def git(where, *args):
        result = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.longpaths=true", "-c", "user.name=Fixture",
            "-c", "user.email=fixture@example.test", *args], cwd=where, capture_output=True, check=True)
        return result.stdout
    for directory in (root, old):
        directory.mkdir()
        git(directory, "init", "--quiet")
        git(directory, "config", "core.longpaths", "true")
        git(directory, "commit", "--quiet", "--allow-empty", "-m", "snapshot")
    name = select.Q102_BASE + "sample0/responses/" + "f" * 64 + ".json"
    content = b'{"saved":"exact response"}'
    for directory in (root, old):
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    git(root, "add", "--", name)
    git(root, "commit", "--quiet", "-m", "archive later capture")
    calls = []
    def git_read(where, *args):
        calls.append((where, args))
        return git(where, *args)
    return SimpleNamespace(root=root, old=old, name=name, content=content, git=git, calls=calls,
        snapshot=SimpleNamespace(root=old, identifier="q102"),
        proof={"snapshot_head": git(old, "rev-parse", "HEAD").decode().strip()},
        entry={"candidate_id": select.Q102_CID, "mode": "q102_chain"},
        bridge=SimpleNamespace(git_read=git_read))


def test_q102_later_capture_requires_main_commit_without_changing_historical_tree(q102_committed_archive):
    import subprocess
    q = q102_committed_archive
    with pytest.raises(subprocess.CalledProcessError):
        q.git(q.old, "show", q.proof["snapshot_head"] + ":" + q.name)
    raw, main_archive = select._historical_public_content(q.entry, q.snapshot, q.proof, q.name,
        root=q.root, bridge=q.bridge)
    assert (raw, main_archive) == (q.content, True)
    assert q.calls == []
    assert q.git(q.old, "rev-parse", "HEAD").decode().strip() == q.proof["snapshot_head"]


def test_q102_changed_uncommitted_main_archive_is_rejected(q102_committed_archive):
    q = q102_committed_archive
    (q.root / q.name).write_bytes(b"uncommitted replacement")
    with pytest.raises(ValueError):
        select._historical_public_content(q.entry, q.snapshot, q.proof, q.name,
            root=q.root, bridge=q.bridge)


@pytest.mark.parametrize("defect", ["mode", "candidate", "snapshot", "sample", "namespace", "filename"])
def test_q102_archive_exception_cannot_cover_another_origin(q102_committed_archive, defect):
    import subprocess
    q = q102_committed_archive
    name = q.name
    if defect == "mode": q.entry["mode"] = "continuation"
    elif defect == "candidate": q.entry["candidate_id"] = "a-extract-e1-lr03-bs1-r1"
    elif defect == "snapshot": q.snapshot.identifier = "q93"
    elif defect == "sample": name = name.replace("sample0", "sample2")
    elif defect == "namespace": name = name.replace("/responses/", "/unrelated/")
    else: name = name.replace("f" * 64 + ".json", "unexpected.json")
    with pytest.raises(subprocess.CalledProcessError):
        select._historical_public_content(q.entry, q.snapshot, q.proof, name,
            root=q.root, bridge=q.bridge)
    assert q.calls == [(q.old, ("show", q.proof["snapshot_head"] + ":" + name))]
