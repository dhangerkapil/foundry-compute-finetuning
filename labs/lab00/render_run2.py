"""Render only the local run 2 report in a new tab on the leased project CDP browser.

Acquire the project's BuildCoordinator browser lease first. This script never enumerates
or reads existing tabs, and closes only the tab it creates.
"""
import argparse
import base64
import json
import os
import time
from urllib.parse import urlsplit

import httpx
import websocket
from .run_cloud import EVIDENCE, enabled, save, stamp


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cdp-url", default=os.environ.get("AGENTBUS_CDP_URL"))
    args = parser.parse_args()
    if not args.cdp_url:
        parser.error("Pass the mapped project CDP URL, or set AGENTBUS_CDP_URL")
    cdp = args.cdp_url.rstrip("/")
    if urlsplit(cdp).hostname not in {"localhost", "127.0.0.1"}:
        raise ValueError("Use the mapped local automation browser")
    version = httpx.get(cdp + "/json/version", timeout=15).json()
    ws = websocket.create_connection(version["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
    sequence = 0
    target = None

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
        call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1000,
             "deviceScaleFactor": 1, "mobile": False}, session)
        call("Page.navigate", {"url": (EVIDENCE / "run2/scorecard.html").resolve().as_uri()}, session)
        for _ in range(30):
            state = call("Runtime.evaluate", {"expression": "document.readyState === 'complete' && document.body.innerText.includes('Run 2 before/after scorecard') && Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)",
                         "returnByValue": True}, session)
            if state.get("result", {}).get("value"):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("Local report did not finish loading")
        layout = call("Page.getLayoutMetrics", session=session)["cssContentSize"]
        screenshot = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
             "clip": {"x": 0, "y": 0, "width": 1440, "height": layout["height"], "scale": 1}}, session)
        (EVIDENCE / "run2/report-preview.png").write_bytes(base64.b64decode(screenshot["data"]))
        checks = call("Runtime.evaluate", {"expression": "JSON.stringify({title:document.title,images:Array.from(document.images).map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0})),bodyWidth:document.body.scrollWidth,viewport:innerWidth})", "returnByValue": True}, session)
        save(EVIDENCE / "run2/render-check.json", {"captured_at": stamp(), "viewport": [1440, 1000],
             "content_size": layout, "checks": json.loads(checks["result"]["value"]),
             "screenshot": "report-preview.png", "generator": "python -m labs.lab00.render_run2"})
    finally:
        if target:
            call("Target.closeTarget", {"targetId": target})
        ws.close()


if __name__ == "__main__":
    main()
