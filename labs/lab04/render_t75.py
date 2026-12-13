"""Capture the current Lab 4 report at 1440 x 1000 on the leased project CDP.

Acquire the project's BuildCoordinator browser lease before running this module as a
durable job. It creates and closes only its own target; existing tabs are never
enumerated or read. Inspect the saved 1000-pixel crops at their native size.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import time
from urllib.parse import urlsplit

import httpx
from PIL import Image
import websocket

from labs.lab00.run_cloud import enabled, save, stamp

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/lab04"
RUN_KEYS = ("t75", "t75-retry1")
WIDTH, HEIGHT = 1440, 1000


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def capture_inputs(run_key):
    """Bind the shared current report to one run before touching the browser."""
    if run_key not in RUN_KEYS:
        raise ValueError("Render only t75 or t75-retry1")
    folder = EVIDENCE / run_key
    report = EVIDENCE / "scorecard.html"
    inputs = {p: sha(p) for p in (report, EVIDENCE / "manifest.json",
                                 folder / "report-status.json", folder / "serving-outcome.json")}
    manifest = read(EVIDENCE / "manifest.json")
    job, serving = read(folder / "report-status.json"), read(folder / "serving-outcome.json")
    if (manifest.get("run_key", "t75") != run_key
            or manifest["artifacts_sha256"]["scorecard.html"] != inputs[report]
            or manifest["training_status"] != job["status"]
            or manifest["training_job"] != job["id"] or serving["job_id"] != job["id"]):
        raise ValueError("The selected run, current report, manifest and saved job status are not aligned")
    return folder, report, inputs, job, serving


def link_existing_inspection(folder):
    """Reconcile a saved capture with its existing inspection, without recapture."""
    folder = Path(folder)
    captured = read(folder / "render-check.json")
    inspection_path = folder / "visual-inspection.json"
    inspection = read(inspection_path)
    crops = captured.get("inspection_crops", [])
    artifacts = inspection.get("artifacts", {})
    screenshot = captured.get("screenshot", "")
    if (inspection.get("status") != "passed" or inspection.get("viewport") != captured.get("viewport")
            or inspection.get("report_sha256") != captured.get("input_sha256", {}).get("scorecard.html")
            or not crops or set(crops) != set(artifacts)
            or Path(screenshot).name != screenshot or sha(folder / screenshot) != captured.get("screenshot_sha256")
            or any(Path(name).name != name or sha(folder / name) != artifacts[name] for name in crops)):
        raise ValueError("Existing inspection does not match the captured report and screenshots")
    captured["visual_inspection"] = "passed: see the existing visual-inspection.json receipt"
    captured["visual_inspection_receipt"] = {"file": "visual-inspection.json", "sha256": sha(inspection_path),
        "inspected_at": inspection["at"], "reviewer": inspection.get("reviewer"),
        "report_sha256": inspection["report_sha256"],
        "note": "Existing inspection only; no new capture or visual inspection was performed by this reconciliation."}
    save(folder / "render-check.json", captured)
    return captured


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cdp-url", default=os.environ.get("AGENTBUS_CDP_URL"))
    parser.add_argument("--run-key", choices=RUN_KEYS, default="t75")
    args = parser.parse_args()
    if not args.cdp_url:
        parser.error("Pass the leased project CDP URL or set AGENTBUS_CDP_URL")
    cdp = args.cdp_url.rstrip("/")
    address = urlsplit(cdp)
    if (address.scheme != "http" or address.hostname not in {"localhost", "127.0.0.1"}
            or address.port != 9531 or address.path or address.query or address.fragment):
        raise ValueError("Use only the project's mapped automation CDP on port 9531")
    folder, report, inputs, job, serving = capture_inputs(args.run_key)
    version = httpx.get(cdp + "/json/version", timeout=15)
    version.raise_for_status()
    ws = websocket.create_connection(version.json()["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
    sequence, target = 0, None

    def call(method, params=None, session=None):
        nonlocal sequence
        sequence += 1
        payload = {"id": sequence, "method": method, "params": params or {}}
        if session:
            payload["sessionId"] = session
        ws.send(json.dumps(payload))
        while True:
            response = json.loads(ws.recv())
            if response.get("id") == sequence:
                if "error" in response:
                    raise RuntimeError(response["error"])
                return response.get("result", {})

    try:
        target = call("Target.createTarget", {"url": "about:blank"})["targetId"]
        session = call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        call("Page.enable", session=session)
        call("Emulation.setDeviceMetricsOverride", {"width": WIDTH, "height": HEIGHT,
             "deviceScaleFactor": 1, "mobile": False}, session)
        navigation = call("Page.navigate", {"url": report.resolve().as_uri()}, session)
        if navigation.get("errorText"):
            raise RuntimeError(navigation["errorText"])
        for _ in range(50):
            state = call("Runtime.evaluate", {"expression": "document.readyState === 'complete' && document.title === 'Lab 4 observed MAI results' && Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)",
                         "returnByValue": True}, session)
            if state.get("result", {}).get("value"):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("Local report or its chart did not finish loading")
        expression = """JSON.stringify({
            title:document.title,h1:document.querySelector('h1')?.innerText,
            text:document.body.innerText.replace(/\\s+/g,' ').trim(),
            viewport:[innerWidth,innerHeight],bodyWidth:document.documentElement.scrollWidth,
            images:Array.from(document.images).map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0,width:i.naturalWidth,height:i.naturalHeight})),
            clippedCells:Array.from(document.querySelectorAll('th,td')).filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.innerText),
            sections:Array.from(document.querySelectorAll('h1,h2,h3,table,img')).map(e=>({tag:e.tagName,label:e.innerText?.slice(0,100)||e.getAttribute('alt'),top:e.getBoundingClientRect().top+scrollY,height:e.getBoundingClientRect().height}))
        })"""
        evaluated = call("Runtime.evaluate", {"expression": expression, "returnByValue": True}, session)
        checks = json.loads(evaluated["result"]["value"])
        observed_text = checks.pop("text")
        checks["report_status_matches"] = (
            f"Training status: {job['status']}. Serving: {serving['status']}." in observed_text)
        checks["no_deployed_base_label"] = "The base has no deployed score." in observed_text
        layout = call("Page.getLayoutMetrics", session=session)["cssContentSize"]
        call("Page.bringToFront", session=session)
        ws.settimeout(90)
        capture = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
             "clip": {"x": 0, "y": 0, "width": WIDTH, "height": layout["height"], "scale": 1}}, session)
        ws.settimeout(30)
        pixels = base64.b64decode(capture["data"])
        preview = folder / "report-preview.png"
        preview.write_bytes(pixels)
        crops = []
        with Image.open(BytesIO(pixels)) as rendered:
            for index, top in enumerate(range(0, rendered.height, HEIGHT), 1):
                name = f"report-preview-{index:02d}.png"
                rendered.crop((0, top, WIDTH, min(top + HEIGHT, rendered.height))).save(folder / name)
                crops.append(name)
        checks["unchanged_inputs"] = all(sha(path) == before for path, before in inputs.items())
        checks["passed"] = (checks["title"] == "Lab 4 observed MAI results"
            and checks["h1"] == "Lab 4: observed MAI results"
            and checks["viewport"] == [WIDTH, HEIGHT] and checks["bodyWidth"] <= WIDTH
            and not checks["clippedCells"] and checks["report_status_matches"]
            and checks["no_deployed_base_label"] and checks["unchanged_inputs"]
            and all(item["loaded"] for item in checks["images"]))
        receipt = {"captured_at": stamp(), "run_key": args.run_key, "viewport": [WIDTH, HEIGHT], "content_size": layout,
            "training_status": job["status"], "serving_status": serving["status"], "checks": checks,
            "input_sha256": {str(path.relative_to(EVIDENCE)).replace('\\', '/'): value for path, value in inputs.items()},
            "screenshot": preview.name, "inspection_crops": crops,
            "screenshot_sha256": sha(preview), "generator": "python -m labs.lab04.render_t75 --run-key " + args.run_key,
            "visual_inspection": "pending: inspect each crop at native size"}
        save(folder / "render-check.json", receipt)
        if not checks["passed"]:
            raise RuntimeError("Report rendering checks failed; see " + args.run_key + "/render-check.json")
        print(json.dumps({"status": "captured", "run_key": args.run_key, "crops": crops, "checks": "passed"}))
    finally:
        try:
            if target:
                call("Target.closeTarget", {"targetId": target})
        finally:
            ws.close()


if __name__ == "__main__":
    main()
