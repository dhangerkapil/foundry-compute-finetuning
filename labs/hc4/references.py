"""Single-pass descriptive frontier reference on frozen HC4 development inputs.

Uses an existing configured deployment only. No deployment, training, promotion
or sealed evaluation API is present. Run capture as a durable job after its
registration, source review and spend estimate have been recorded.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import quote

from labs.hc4 import r0
from fsi_ft import clients
from fsi_ft.content_safety import ContentSafety, summarize as safety_summary
from fsi_ft.gates import require_billable

ROOT = r0.ROOT
SETTINGS = {"reasoning_effort": "low", "max_completion_tokens": 8192}
SOURCES = tuple(sorted(set(r0.SOURCES) | {"labs/hc4/references.py", "setup/requirements.txt"}))
SCOPE = "Single-pass descriptive reference only; no G1/G2, paired improvement claim, training admission or promotion"


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _folder(out, root):
    out = Path(out).resolve()
    if not out.is_relative_to((Path(root) / "outputs").resolve()):
        raise ValueError("Reference captures must remain under ignored outputs")
    return out


def _timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Reference timestamps must be timezone-aware")
    return result


def _account(settings):
    return hashlib.sha256(settings.account_resource_id.encode()).hexdigest()


def identity_from_resource(resource, settings, *, checked_at=None):
    """Retain only the existing ARM deployment's safe identity, never its account URL."""
    name = settings.frontier_deployment
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Settings.frontier_deployment must name an existing deployment")
    expected_id = settings.account_resource_id.rstrip("/") + "/deployments/" + name
    props = resource.get("properties") or {}
    model = props.get("model") or {}
    if (resource.get("name") != name or str(resource.get("id", "")).casefold() != expected_id.casefold()
            or props.get("provisioningState") != "Succeeded"
            or not all(isinstance(model.get(key), str) and model[key].strip() for key in ("name", "version", "format"))):
        raise ValueError("Live deployment is missing, not ready, or has an unexpected identity")
    identity = {"schema_version":1, "checked_at":checked_at or r0.stamp(), "deployment":name,
                "model_name":model["name"], "model_version":model["version"], "model_format":model["format"],
                "provisioning_state":"Succeeded", "sku":resource.get("sku") or {},
                "created_at":(resource.get("systemData") or {}).get("createdAt"),
                "account_sha256":_account(settings),
                "resource_id_sha256":hashlib.sha256(expected_id.casefold().encode()).hexdigest()}
    _timestamp(identity["checked_at"])
    identity["observation_sha256"] = r0.canonical_hash(identity)
    return identity


def observe_frontier(settings, credential):
    """One GET for Settings.frontier_deployment; never creates or deletes it."""
    import httpx
    if not settings.frontier_deployment:
        raise ValueError("No configured frontier deployment")
    token = credential.get_token("https://management.azure.com/.default").token
    url = "https://management.azure.com" + settings.account_resource_id.rstrip("/") + "/deployments/" + quote(settings.frontier_deployment, safe="")
    response = httpx.get(url, params={"api-version":settings.arm_api_version},
        headers={"Authorization":"Bearer " + token}, timeout=60, follow_redirects=False)
    response.raise_for_status()
    return identity_from_resource(response.json(),settings)


def _identity(observation, settings):
    required = {"schema_version","checked_at","deployment","model_name","model_version","model_format",
                "provisioning_state","sku","created_at","account_sha256","resource_id_sha256","observation_sha256"}
    expected_id = settings.account_resource_id.rstrip("/") + "/deployments/" + settings.frontier_deployment
    if (set(observation) != required or observation.get("schema_version") != 1
            or observation.get("observation_sha256") != r0.canonical_hash({k:v for k,v in observation.items() if k != "observation_sha256"})
            or observation.get("deployment") != settings.frontier_deployment
            or observation.get("account_sha256") != _account(settings)
            or observation.get("resource_id_sha256") != hashlib.sha256(expected_id.casefold().encode()).hexdigest()
            or not all(isinstance(observation.get(k),str) and observation[k] for k in ("model_name","model_version","model_format"))
            or observation.get("provisioning_state") != "Succeeded"):
        raise ValueError("Frontier observation is unverified or belongs to another configured deployment")
    _timestamp(observation["checked_at"])
    return {k:v for k,v in observation.items() if k not in {"checked_at","observation_sha256"}}


def _development(pack, root):
    """Read development and native sources only, without walking sealed provenance."""
    root = Path(root)
    path = root / r0.contract_path(pack)
    contract = _read(path)
    entry = contract["splits"]["development"]
    expected = "data/lab00/test.jsonl" if pack == "banking77" else f"data/packs/{pack}/hc4/development.jsonl"
    if entry["path"] != expected or entry["rows"] != 300:
        raise ValueError("Reference must use all 300 frozen HC4 development cases")
    sources = {}
    if pack == "banking77":
        sources = {p:r0.sha(root / p) for p in ("data/lab00/prompt.txt","data/lab00/labels.json")}
    else:
        metadata = expected.replace(".jsonl", ".meta.jsonl")
        sources[metadata] = r0.sha(root / metadata)
        if sources[metadata] != contract["source_sha256"].get(metadata):
            raise ValueError("Development metadata changed")
        for meta in r0.read_lines(root / metadata):
            family = meta.get("subtask")
            if not isinstance(family,str) or not re.fullmatch(r"[a-z][a-z0-9_]*",family):
                raise ValueError("Unsafe native schema family")
            relative = f"data/schemas/round3/{pack}.{family}.schema.json"
            if relative not in sources:
                sources[relative] = r0.sha(root / relative)
        if any(value != contract["source_sha256"].get(relative) for relative,value in sources.items()):
            raise ValueError("Development native source changed")
    records = r0.load_records(pack,root=root)
    return records, {"contract":r0.contract_path(pack), "contract_file_sha256":r0.sha(path),
                     "split":"development", "path":expected, "sha256":entry["sha256"], "rows":len(records),
                     "records_sha256":r0.canonical_hash(records), "native_source_sha256":sources,
                     "metric":r0.metric(pack)}


def _sources():
    return {path:r0.sha(ROOT / path) for path in SOURCES}


def _price_binding(input_tokens, observation, root):
    prices_path = Path(root) / "evidence/lab00/prices.json"
    rate = _read(prices_path)["prices"]["frontier"]
    if (rate.get("model_id") != observation["model_name"] or rate.get("model_version") != observation["model_version"]
            or observation["sku"].get("name") != "GlobalStandard"
            or any(type(rate.get(k)) not in (int,float) or not math.isfinite(rate[k]) or rate[k] < 0
                   for k in ("input_per_million","output_per_million"))):
        raise ValueError("No matching dated frontier rate for the observed model/version/SKU")
    max_output = 1500 * SETTINGS["max_completion_tokens"]
    estimate = (input_tokens * rate["input_per_million"] + max_output * rate["output_per_million"]) / 1e6
    return {"prices_sha256":r0.sha(prices_path), "rate":rate, "planning_estimate_usd":estimate,
            "estimated_input_tokens":input_tokens, "maximum_output_tokens":max_output}


def _input_tokens(records):
    return sum(math.ceil(len(json.dumps(r["messages"],ensure_ascii=False).encode()) / 2) for r in records)


def prepare(out, *, settings, observation, max_duration_seconds, workers=4, root=ROOT):
    out = _folder(out,root)
    _identity(observation,settings)
    if type(max_duration_seconds) is not int or max_duration_seconds <= 0 or type(workers) is not int or workers <= 0:
        raise ValueError("Register positive finite duration and worker count")
    datasets, input_tokens = {}, 0
    for pack in r0.PACKS:
        records,datasets[pack] = _development(pack,root)
        input_tokens += _input_tokens(records)
    reg = {"schema_version":1, "task":"T90", "stage":"frontier-development-reference", "scope":SCOPE,
           "deployment_observation":observation, "packs":datasets, "repeats":1, "observations":1500,
           "settings":SETTINGS, "sdk_retries":0, "redispatch_unknown_outcomes":False,
           "timeout_seconds":120, "workers":workers, "max_duration_seconds":max_duration_seconds,
           "deadline_policy":"No new inference or safety request after the deadline; in-flight requests have bounded timeouts. Read-only postflight and reporting may follow.",
           "source_sha256":_sources(), **_price_binding(input_tokens,observation,root),
           "estimate_basis":"UTF-8 message bytes / 2 rounded up per request plus maximum completion budget; uncached dated rates, not measured usage or an invoice; Content Safety separate",
           "error_rule":"Transport errors, empty outputs and non-stop finishes score zero in descriptive summaries; retained raw scores are unchanged",
           "identity_limitation":"ARM observations bracket each pack; this is not a server-enforced immutable model pin",
           "microsoft_decision":{"status":"pending","applicability":"Banking77 only; no projection of coding or extraction"}}
    reg["registration_sha256"] = r0.canonical_hash(reg)
    r0.freeze(out / "reference-registration.json",reg)
    return reg


def verify(out, *, settings, root=ROOT):
    out = _folder(out,root)
    reg = _read(out / "reference-registration.json")
    if (reg.get("registration_sha256") != r0.canonical_hash({k:v for k,v in reg.items() if k != "registration_sha256"})
            or reg.get("stage") != "frontier-development-reference" or reg.get("task") != "T90"
            or reg.get("settings") != SETTINGS or reg.get("sdk_retries") != 0 or reg.get("repeats") != 1
            or reg.get("observations") != 1500 or set(reg.get("packs",{})) != set(r0.PACKS)
            or reg.get("scope") != SCOPE or reg.get("redispatch_unknown_outcomes") is not False
            or reg.get("timeout_seconds") != 120
            or type(reg.get("max_duration_seconds")) is not int or reg["max_duration_seconds"] <= 0
            or type(reg.get("workers")) is not int or reg["workers"] <= 0
            or reg.get("source_sha256") != _sources()):
        raise ValueError("Frozen reference protocol or source changed")
    _identity(reg["deployment_observation"],settings)
    input_tokens = 0
    for pack in r0.PACKS:
        records,dataset = _development(pack,root)
        if dataset != reg["packs"][pack]:
            raise ValueError("Frozen development reference data changed")
        input_tokens += _input_tokens(records)
    if any(reg.get(key) != value for key,value in _price_binding(input_tokens,reg["deployment_observation"],root).items()):
        raise ValueError("Dated reference price binding changed")
    return reg


def summarize(pack, records, rows, reg):
    """Keep raw grades; independently derive descriptive effective scores."""
    expected = {record["case_id"]:record for record in records}
    seen, known, invalid, failures = set(), [], [], []
    for row in rows:
        case = row.get("case_id")
        if case not in expected or case in seen:
            raise ValueError("Foreign or duplicate reference observation")
        seen.add(case)
        record = expected[case]
        if (row.get("repeat_id") != "1" or row.get("record_sha256") != record["binding_sha256"]
                or row.get("settings") != SETTINGS or row.get("model_requested") != reg["deployment_observation"]["deployment"]
                or row.get("row_sha256") != r0.canonical_hash({k:v for k,v in row.items() if k != "row_sha256"})):
            invalid.append(case)
            continue
        kinds = []
        if row.get("error") is not None:
            kinds.append("request_error")
        if not isinstance(row.get("output"),str) or not row["output"].strip():
            kinds.append("empty_answer")
        diagnostics = row.get("response_diagnostics")
        if not isinstance(diagnostics,dict) or diagnostics.get("finish_reason") != "stop":
            kinds.append("non_stop_finish")
        if kinds:
            effective = 0.0
            failures.append({"case_id":case,"kinds":kinds,"effective_score":0.0})
        else:
            grade = r0.grade(row["output"],record,pack)
            if any(row.get(k) != v for k,v in grade.items()):
                invalid.append(case)
                continue
            effective = grade["score"]
        known.append({"case_id":case,"effective_score":effective})
    missing = sorted(set(expected) - seen)
    total = math.fsum(row["effective_score"] for row in known)
    complete = not missing and not invalid
    return {"pack":pack,"scope":SCOPE,"status":"complete" if complete else "incomplete",
            "metric":r0.metric(pack),"split":"development","repeats":1,"expected_cases":len(records),
            "retained_observations":len(rows),"trusted_observations":len(known),
            "quality_mean":total / len(records) if complete else None,
            "planned_denominator_lower_bound":total / len(records),
            "missing_cases":missing,"invalid_evidence_cases":invalid,
            "operational_failures":failures,"operational_failure_observations":len(failures),
            "effective_scores":known,"raw_rows_sha256":r0.canonical_hash(rows),
            "content_safety":safety_summary(rows),"gate_authorization":False,"promotion_authorized":False}


def capture(out, *, execute=False, approve_billable=False, settings=None, credential=None,
            observer=None, call=None, safety=None, clock=None, root=ROOT):
    require_billable(execute=execute,approve_billable=approve_billable)
    from fsi_ft.config import Settings
    settings = settings or Settings.load(Path(root) / ".env")
    out = _folder(out,root)
    reg = verify(out,settings=settings,root=root)
    registered_records = {}
    for pack in r0.PACKS:
        records,dataset = _development(pack,root)
        if dataset != reg["packs"][pack]:
            raise ValueError("Frozen development reference data changed before capture")
        registered_records[pack] = deepcopy(records)
    registration_file_sha256 = r0.sha(out / "reference-registration.json")
    now = clock or (lambda:datetime.now(UTC))
    started = now()
    deadline = started + timedelta(seconds=reg["max_duration_seconds"])
    with (out / "reference-capture-claim.json").open("x",encoding="utf-8") as stream:
        json.dump({"started_at":started.isoformat(),"deadline":deadline.isoformat(),
                   "registration_sha256":registration_file_sha256},stream)
        stream.flush()
        os.fsync(stream.fileno())
    if any(out.glob("*/captures/*.intent.json")):
        raise ValueError("Reference capture is fresh-run-only; preserve earlier intents")
    def remaining():
        seconds = (deadline - now()).total_seconds()
        if seconds <= 0:
            raise TimeoutError("Reference deadline reached; no new requests")
        return seconds
    if (call is None) != (safety is None):
        raise ValueError("Offline injection requires both call and safety")
    if credential is None and (call is None or observer is None):
        from azure.identity import AzureCliCredential
        credential = AzureCliCredential(tenant_id=settings.tenant_id,process_timeout=120)
    observer = observer or observe_frontier
    resources = []
    if call is None:
        from azure.identity import get_bearer_token_provider
        import httpx
        class DeadlineCredential:
            def get_token(self,*args,**kwargs):
                remaining()
                token = credential.get_token(*args,**kwargs)
                remaining()
                return token
        bounded = DeadlineCredential()
        client = clients.make_client(settings,credential=bounded,timeout=reg["timeout_seconds"],max_retries=0)
        resources.append(client)
        http = httpx.Client(follow_redirects=False)
        resources.append(http)
        token = get_bearer_token_provider(bounded,"https://cognitiveservices.azure.com/.default")
        def safety_post(path,body):
            authorization = token()
            response = http.post(settings.openai_endpoint.rstrip("/") + "/contentsafety/" + path,
                params={"api-version":"2024-09-01"},headers={"Authorization":"Bearer " + authorization},
                json=body,timeout=min(60,remaining()))
            response.raise_for_status()
            return response.json()
        safety = ContentSafety(post=safety_post)
        def call(model,messages,**kwargs):
            return clients.chat(settings,model,messages,
                client=client.with_options(timeout=min(reg["timeout_seconds"],remaining()),max_retries=0),**kwargs)
    reports, verified_packs, error = {}, set(), None
    final_integrity_verified = False
    observed_identity = _identity(reg["deployment_observation"],settings)
    last_checked_at = _timestamp(reg["deployment_observation"]["checked_at"])
    observation_hashes = {reg["deployment_observation"]["observation_sha256"]}
    def check_identity(stage):
        nonlocal last_checked_at
        check_started = now()
        current = observer(settings,credential)
        check_finished = now()
        r0.freeze(out / (stage + "-identity.json"),current)
        checked_at = _timestamp(current["checked_at"])
        r0.freeze(out / (stage + "-identity-check.json"),{
            "stage":stage,"check_started_at":check_started.isoformat(),"check_finished_at":check_finished.isoformat(),
            "observation_sha256":current.get("observation_sha256")})
        if (_identity(current,settings) != observed_identity or not check_started <= checked_at <= check_finished
                or checked_at <= last_checked_at or current["observation_sha256"] in observation_hashes):
            raise ValueError("Live frontier deployment identity differs or observation is stale")
        last_checked_at = checked_at
        observation_hashes.add(current["observation_sha256"])
    try:
        check_identity("preflight")
        for pack in r0.PACKS:
            remaining()
            if not r0.enabled(root):
                raise RuntimeError("Coordinator disabled")
            check_identity(pack + "-before")
            _,dataset = _development(pack,root)
            if dataset != reg["packs"][pack]:
                raise ValueError("Frozen development reference data changed before pack dispatch")
            records = registered_records[pack]
            def one(record):
                try:
                    remaining()
                except TimeoutError:
                    return None
                return r0.capture_one(record,pack,1,out / pack / "captures",call,safety,
                    settings=SETTINGS,model=settings.frontier_deployment)
            with ThreadPoolExecutor(max_workers=reg["workers"]) as pool:
                list(pool.map(one,records))
            check_identity(pack + "-after")
            verified_packs.add(pack)
    except Exception as exc:
        error = type(exc).__name__
    finally:
        for resource in reversed(resources):
            resource.close()
        try:
            if (r0.sha(out / "reference-registration.json") != registration_file_sha256
                    or verify(out,settings=settings,root=root) != reg):
                raise ValueError("Reference registration changed during capture")
            final_integrity_verified = True
        except Exception as exc:
            error = error or type(exc).__name__
        for pack in r0.PACKS:
            records = registered_records[pack]
            rows = [_read(path) for path in sorted((out / pack / "captures").glob("*.json")) if not path.name.endswith(".intent.json")]
            reports[pack] = summarize(pack,records,rows,reg)
            reports[pack]["deployment_identity_verified"] = pack in verified_packs
            reports[pack]["frozen_protocol_verified_at_completion"] = final_integrity_verified
            if pack not in verified_packs or not final_integrity_verified:
                reports[pack]["status"] = "incomplete"
                reports[pack]["quality_mean"] = None
                reports[pack]["planned_denominator_lower_bound"] = None
            r0.freeze(out / pack / "reference-summary.json",reports[pack])
        result = {"scope":SCOPE,"status":"complete" if error is None and all(r["status"] == "complete" for r in reports.values()) else "incomplete",
                  "started_at":started.isoformat(),"deadline":deadline.isoformat(),"finished_at":now().isoformat(),
                  "error_type":error,"deployment":reg["deployment_observation"],"packs":reports,
                  "frozen_protocol_verified_at_completion":final_integrity_verified,
                  "microsoft_decision":reg["microsoft_decision"],"resource_mutations":False,
                  "registration_sha256":registration_file_sha256}
        r0.freeze(out / "frontier-summary.json",result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action",choices=("observe","prepare","verify","capture"))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--max-duration-seconds",type=int,default=10800)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--execute",action="store_true")
    parser.add_argument("--approve-billable",action="store_true")
    args = parser.parse_args()
    if not r0.enabled():
        raise SystemExit("Coordinator disabled; no operation started")
    from fsi_ft.config import Settings
    settings = Settings.load(ROOT / ".env")
    if args.action == "observe":
        from azure.identity import AzureCliCredential
        value = observe_frontier(settings,AzureCliCredential(tenant_id=settings.tenant_id,process_timeout=120))
        r0.freeze(_folder(args.out,ROOT) / "frontier-observation.json",value)
    elif args.action == "prepare":
        value = prepare(args.out,settings=settings,observation=_read(args.out / "frontier-observation.json"),
            max_duration_seconds=args.max_duration_seconds,workers=args.workers)
    elif args.action == "verify":
        value = verify(args.out,settings=settings)
    else:
        value = capture(args.out,settings=settings,execute=args.execute,approve_billable=args.approve_billable)
    print(json.dumps({k:value[k] for k in ("stage","status","planning_estimate_usd","scope") if k in value},indent=2))
    if value.get("status") == "incomplete":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
