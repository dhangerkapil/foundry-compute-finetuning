"""Capture local paired reports on the leased project CDP, touching only a new tab."""
import argparse
import base64
from datetime import UTC, datetime
import json
import os
import time
from urllib.parse import urlsplit

import httpx
import websocket

from . import run


def main():
    from labs.lab00.run_cloud import enabled
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cdp-url", default=os.environ.get("AGENTBUS_CDP_URL"))
    args = parser.parse_args()
    address = urlsplit(args.cdp_url or "")
    if address.scheme != "http" or address.hostname not in ("localhost", "127.0.0.1") or address.port != 9531:
        raise ValueError("Use the leased mapped project CDP on port 9531")
    cdp = args.cdp_url.rstrip("/")
    version = httpx.get(cdp + "/json/version", timeout=15)
    version.raise_for_status()
    ws = websocket.create_connection(version.json()["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
    seq, target = 0, None

    def call(method, params=None, session=None):
        nonlocal seq
        seq += 1
        request = {"id": seq, "method": method, "params": params or {}}
        if session:
            request["sessionId"] = session
        ws.send(json.dumps(request))
        while True:
            response = json.loads(ws.recv())
            if response.get("id") == seq:
                if "error" in response:
                    raise RuntimeError(response["error"])
                return response.get("result", {})

    try:
        target = call("Target.createTarget", {"url": "about:blank"})["targetId"]
        session = call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        call("Page.enable", session=session)
        call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1000,
             "deviceScaleFactor": 1, "mobile": False}, session)
        for lab in ("3c", "3d"):
            folder = run.ROOT / "evidence" / run.LABS[lab]["name"]
            report = folder / "scorecard.html"
            digest = run.wf.sha256(report)
            call("Page.navigate", {"url": report.resolve().as_uri()}, session)
            for _ in range(50):
                state = call("Runtime.evaluate", {"expression": "document.readyState==='complete' && document.body.innerText.includes('Full and single-step comparisons') && Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)", "returnByValue": True}, session)
                if state.get("result", {}).get("value"):
                    break
                time.sleep(.2)
            else:
                raise RuntimeError("Report did not finish loading")
            state = call("Runtime.evaluate", {"expression": "JSON.stringify({width:document.documentElement.scrollWidth,viewport:innerWidth,height:document.documentElement.scrollHeight,headings:Array.from(document.querySelectorAll('h2')).map(h=>({text:h.innerText,y:h.getBoundingClientRect().top+scrollY})),images:Array.from(document.images).map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0}))})", "returnByValue": True}, session)
            state = json.loads(state["result"]["value"])
            if state["width"] > state["viewport"]:
                raise ValueError("Report has horizontal overflow")
            screenshot = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
                "clip": {"x": 0, "y": 0, "width": 1440, "height": state["height"], "scale": 1}}, session)
            (folder / "rendered-scorecard.png").write_bytes(base64.b64decode(screenshot["data"]))
            crops = {"top": 0}
            for heading in state["headings"]:
                if heading["text"] in ("Paired changes", "Full and single-step comparisons"):
                    crops[heading["text"].lower().replace(" ", "-")] = max(0, int(heading["y"]) - 20)
            paths = {}
            for label, y in crops.items():
                shot = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
                    "clip": {"x": 0, "y": y, "width": 1440, "height": 1000, "scale": 1}}, session)
                path = run.ROOT / "outputs/t73-render" / f"{lab}-{label}.png"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base64.b64decode(shot["data"]))
                paths[path.relative_to(run.ROOT).as_posix()] = run.wf.sha256(path)
            if run.wf.sha256(report) != digest:
                raise ValueError("Report changed during capture")
            run.dump(folder / "t73-render-check.json", {"captured_at": datetime.now(UTC).isoformat(),
                "viewport": [1440, 1000], "report_sha256": digest, "layout": state,
                "screenshot": "rendered-scorecard.png", "screenshot_sha256": run.wf.sha256(folder / "rendered-scorecard.png"),
                "inspection_crops": paths, "visual_inspection": "pending manual inspection of saved images"})
            print(json.dumps({"lab": lab, "width": state["width"], "images": len(state["images"]), "height": state["height"]}), flush=True)
    finally:
        if target:
            call("Target.closeTarget", {"targetId": target})
        ws.close()


if __name__ == "__main__":
    main()
