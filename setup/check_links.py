"""Check every link in the workshop's Markdown files, notebook text cells and the URL strings in JavaScript files.

Run it before each delivery from the repository root:

    .venv\\Scripts\\python.exe setup\\check_links.py --output outputs\\link-check

It checks three kinds of link:

- web links (http and https): the page must answer with a status below 400
  after redirects. A missing heading anchor on a web page is a warning only,
  because some sites build their anchors in the browser;
- links to files in this repository: the file must exist;
- heading anchors in this repository's Markdown files: the heading must exist.

An archived copy listed in ``ARCHIVED_FROM`` keeps its original bytes, so its
relative links are checked from the folder it was archived from. Those links
are still checked, and ``links.md`` lists each archived copy. A customer copy
displays a derivative whose links were rebased to its own folder; its bytes no
longer match ``ARCHIVED_SHA256``, so its links are checked from where it lives.

It writes ``links.json`` and ``links.md`` to the output folder and exits with
status 1 when any link fails. It never sends credentials.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import html
import json
import re
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urldefrag

import httpx

URL = r"((?:[^()\s<>]|\([^()\s]*\))+)"
LINK = re.compile(r"(?<!!)\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?" + URL + r">?(?:\s+\"[^\"]*\")?\s*\)")
IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?" + URL + r">?\s*\)")
ANGLE = re.compile(r"<(https?://[^>\s]+)>")
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_ID = re.compile(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""")
FENCE = re.compile(r"^\s*(```|~~~)")
JS_URL = re.compile(r"""['"`](https?://[^'"`\s]+)['"`]""")
USER_AGENT = "fsi-ft-workshop-link-check/1.0 (+https://learn.microsoft.com)"
# Archived copy -> the path it was archived from. Its bytes are hash-bound and must not be edited,
# so its relative links resolve from the original folder (see the archive's own README).
ARCHIVED_FROM = {
    "evidence/round2/preparation/forecast-before-F410/evaluation-forecast.md": "evidence/round2/evaluation-forecast.md",
}
# SHA-256 of each archived copy's preserved bytes (see the archive README). Only those exact bytes
# resolve from ARCHIVED_FROM; a rebased derivative resolves from its own folder.
ARCHIVED_SHA256 = {
    "evidence/round2/preparation/forecast-before-F410/evaluation-forecast.md":
        "5b730e87b396d80088dab3ab66f145766ccb21f744f09a7548bd1898747f0ca5",
}


def link_base(root: Path, source: str) -> Path:
    """The file whose folder a relative link in ``source`` resolves from."""
    original = ARCHIVED_FROM.get(source)
    path = root / source
    if original and path.is_file():
        raw = path.read_bytes()
        if ARCHIVED_SHA256.get(source) in {hashlib.sha256(raw).hexdigest(),
                                           hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()}:
            return root / original
    return path


@dataclass
class Link:
    source: str
    line: int
    target: str


@dataclass
class Result:
    target: str
    kind: str
    status: str
    detail: str = ""
    sources: list[str] = field(default_factory=list)


def tracked_files(root: Path) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md", "*.ipynb", "*.js"],
        cwd=root, capture_output=True, check=True,
    ).stdout.decode("utf-8")
    files = [root / name for name in out.split("\0") if name]
    return sorted(p for p in files if ".agents" not in p.parts and p.exists())


def text_lines(path: Path) -> list[tuple[int, str]]:
    """Return (line number, text) for Markdown, or for notebook Markdown cells."""
    if path.suffix == ".ipynb":
        notebook = json.loads(path.read_text(encoding="utf-8"))
        lines: list[tuple[int, str]] = []
        for index, cell in enumerate(notebook.get("cells", []), start=1):
            if cell.get("cell_type") != "markdown":
                continue
            source = cell.get("source", "")
            body = "".join(source) if isinstance(source, list) else source
            lines.extend((index, line) for line in body.splitlines())
        return lines
    return list(enumerate(path.read_text(encoding="utf-8").splitlines(), start=1))


def extract(path: Path, root: Path) -> list[Link]:
    links: list[Link] = []
    if path.suffix == ".js":
        rel = path.relative_to(root).as_posix()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            links.extend(Link(rel, number, url) for url in JS_URL.findall(line))
        return links
    in_fence = False
    rel = path.relative_to(root).as_posix()
    for number, line in text_lines(path):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        for pattern in (LINK, IMAGE, ANGLE):
            for match in pattern.finditer(line):
                links.append(Link(rel, number, match.group(1)))
    return links


def slug(text: str) -> str:
    """GitHub-style heading anchor."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").replace("*", "")
    text = unicodedata.normalize("NFKC", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors_of(path: Path) -> set[str]:
    found: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for _, line in text_lines(path):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found.update(HTML_ID.findall(line))
        match = HEADING.match(line)
        if not match:
            continue
        base = slug(match.group(2))
        n = counts.get(base, 0)
        counts[base] = n + 1
        found.add(base if n == 0 else f"{base}-{n}")
    return found


def check_local(link: Link, root: Path, cache: dict[Path, set[str]]) -> Result:
    target, fragment = urldefrag(link.target)
    source = root / link.source
    base = link_base(root, link.source)
    path = source if not target else (base.parent / unquote(target)).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        return Result(link.target, "local", "fail", "points outside the repository")
    if not path.exists():
        return Result(link.target, "local", "fail", "file not found")
    if fragment and path.is_file() and path.suffix in {".md", ".ipynb"}:
        if path not in cache:
            cache[path] = anchors_of(path)
        if unquote(fragment).lower() not in {a.lower() for a in cache[path]}:
            return Result(link.target, "anchor", "fail", f"no heading #{fragment}")
    return Result(link.target, "local", "ok")


def fetch(client: httpx.Client, url: str) -> Result:
    page, fragment = urldefrag(url)
    detail = ""
    for attempt in range(4):
        try:
            response = client.get(page)
        except httpx.HTTPError as exc:
            detail = f"{type(exc).__name__}: {exc}"
            time.sleep(2 * (attempt + 1))
            continue
        if response.status_code in {429, 502, 503, 504}:
            detail = f"HTTP {response.status_code}"
            time.sleep(float(response.headers.get("retry-after", 3 * (attempt + 1))))
            continue
        final = str(response.url)
        if response.status_code in {401, 403}:
            return Result(url, "web", "warn", f"HTTP {response.status_code}: the site refused an automated check; open it in a browser")
        if response.status_code >= 400:
            return Result(url, "web", "fail", f"HTTP {response.status_code} at {final}")
        line_anchor = re.fullmatch(r"L\d+(-L\d+)?", fragment or "")
        if fragment and not line_anchor and "html" in response.headers.get("content-type", ""):
            body = html.unescape(response.text)
            ids = {i.removeprefix("user-content-") for i in HTML_ID.findall(body)}
            if fragment not in ids and unquote(fragment) not in ids:
                return Result(url, "web", "warn", f"HTTP {response.status_code}; anchor #{fragment} not in page HTML")
        note = f"HTTP {response.status_code}" + (f" via {final}" if final.rstrip("/") != page.rstrip("/") else "")
        return Result(url, "web", "ok", note)
    # A timeout or a reset connection after 4 tries is not proof of a dead link: sites that block
    # automated clients do both. A DNS or refused connection (ConnectError) still fails.
    if detail.startswith(("ReadTimeout", "ConnectTimeout", "ReadError")):
        return Result(url, "web", "warn", f"{detail}; no usable answer after 4 tries, open it in a browser")
    return Result(url, "web", "fail", detail or "no response")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=Path("outputs/link-check"))
    parser.add_argument("--offline", action="store_true", help="check repository links only")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    links = [link for path in tracked_files(root) for link in extract(path, root)]
    results: dict[str, Result] = {}
    anchor_cache: dict[Path, set[str]] = {}
    web: dict[str, list[Link]] = {}
    for link in links:
        if link.target.startswith(("http://", "https://")):
            web.setdefault(link.target, []).append(link)
        elif link.target.startswith(("mailto:", "data:")):
            continue
        else:
            key = f"{link.source}::{link.target}"
            result = check_local(link, root, anchor_cache)
            result.sources.append(f"{link.source}:{link.line}")
            results[key] = result

    if not args.offline:
        headers = {"User-Agent": USER_AGENT, "Accept": "text/html,*/*"}
        with httpx.Client(follow_redirects=True, timeout=30, headers=headers) as client:
            with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
                for result in pool.map(lambda url: fetch(client, url), sorted(web)):
                    result.sources = [f"{l.source}:{l.line}" for l in web[result.target]]
                    results[result.target] = result

    rows = sorted(results.values(), key=lambda r: ({"fail": 0, "warn": 1, "ok": 2}[r.status], r.target))
    counts = {status: sum(r.status == status for r in rows) for status in ("ok", "warn", "fail")}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "links.json").write_text(
        json.dumps({"counts": counts, "links_found": len(links), "results": [r.__dict__ for r in rows]}, indent=2),
        encoding="utf-8",
    )
    lines = [
        "# Link check",
        "",
        f"Links found: {len(links)}. Unique targets checked: {len(rows)}. "
        f"OK: {counts['ok']}. Warnings: {counts['warn']}. Failures: {counts['fail']}.",
        "",
    ]
    archived = [name for name in ARCHIVED_FROM if any(link.source == name for link in links)]
    if archived:
        lines += ["Archived copies, relative links checked from their original folder:", ""]
        lines += [f"- {name} (from {ARCHIVED_FROM[name]})" for name in archived]
        lines += [""]
    lines += [
        "| Status | Target | Detail | First source |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {r.status} | {r.target} | {r.detail} | {r.sources[0] if r.sources else ''} |"
        for r in rows if r.status != "ok"
    ]
    (args.output / "links.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:3]))
    return 1 if counts["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
