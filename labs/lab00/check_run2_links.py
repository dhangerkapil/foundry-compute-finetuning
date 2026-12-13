"""Check T72's published navigation and citations with the shared link checker."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path

import httpx
from setup.check_links import extract, check_local, fetch, USER_AGENT
from .run_cloud import ROOT, EVIDENCE, save, stamp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--web-only", action="store_true")
    mode.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    paths = [ROOT / name for name in ("an internal build note (not published)", "docs/labs/lab00.md",
        "docs/facilitator/lab00-notes.md", "evidence/lab00/README.md",
        "evidence/lab00/diagnosis/README.md", "evidence/lab00/run1/README.md",
        "evidence/lab00/run2/README.md", "evidence/lab00/run-comparison.md",
        "evidence/lab00/run2/scorecard.md", "evidence/lab00/run2/examples.md",
        "evidence/lab00/run2/cost_latency.md")]
    if not args.web_only and any(not p.exists() for p in paths):
        raise ValueError("Finish all T72 documents before checking local navigation")
    links = [link for path in paths if path.exists() for link in extract(path, ROOT)]
    web = sorted({link.target for link in links if link.target.startswith(("https://", "http://"))})
    results = []
    if not args.web_only:
        cache = {}
        for link in links:
            if link.target.startswith(("https://", "http://")):
                continue
            value = asdict(check_local(link, ROOT, cache))
            value["sources"] = [f"{link.source}:{link.line}"]
            results.append(value)
    if not args.offline:
        with httpx.Client(follow_redirects=True, timeout=20, headers={"User-Agent": USER_AGENT}) as client:
            with ThreadPoolExecutor(max_workers=6) as pool:
                results.extend(asdict(result) for result in pool.map(lambda url: fetch(client, url), web))
    output = {"checked_at": stamp(), "mode": "web" if args.web_only else "local" if args.offline else "all",
              "documents": [p.relative_to(ROOT).as_posix() for p in paths if p.exists()],
              "results": results, "failures": sum(r["status"] == "fail" for r in results),
              "warnings": sum(r["status"] == "warn" for r in results),
              "generator": "python -m labs.lab00.check_run2_links"}
    save(EVIDENCE / "run2" / ("web-links.json" if args.web_only else "local-links.json" if args.offline else "links.json"), output)
    print(json.dumps({k: output[k] for k in ("mode", "failures", "warnings")}))
    raise SystemExit(int(output["failures"] > 0))


if __name__ == "__main__":
    main()
