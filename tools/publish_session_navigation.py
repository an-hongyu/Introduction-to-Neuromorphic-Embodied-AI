"""Publish optional account navigation without advertising hidden pages."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = "/Introduction-to-Neuromorphic-Embodied-AI"
HIDDEN_ROUTE = "/chapters/lif-probability-multiplication"
SCRIPT = f'<script defer src="{BASE}/book-session-nav.js"></script>'
ROBOTS = '<meta name="robots" content="noindex, nofollow, noarchive">'


def is_hidden_url(url: str) -> bool:
    path = urlsplit(url).path.rstrip("/")
    if path.startswith(BASE + "/"):
        path = path[len(BASE):]
    return path == HIDDEN_ROUTE


def publish(site: Path) -> tuple[int, int]:
    source = ROOT / "assets" / "book-session-nav.js"
    (site / source.name).write_text(source.read_text())
    injected = 0
    for page in site.rglob("*.html"):
        html = page.read_text()
        # Do not inject into standalone labs, nested access panels, or redirects.
        if 'class="myst-primary-sidebar' not in html or SCRIPT in html:
            continue
        assert "</body>" in html, f"Missing body end in {page}"
        page.write_text(html.replace("</body>", SCRIPT + "</body>", 1))
        injected += 1
    # This is indexing guidance, not access control. The direct portal remains
    # addressable, while its chapter payload stays behind the private Site gate.
    for portal in (site / HIDDEN_ROUTE.lstrip("/") / "index.html",
                   site / (HIDDEN_ROUTE.lstrip("/") + ".html")):
        if not portal.exists():
            continue
        html = portal.read_text()
        if ROBOTS not in html:
            existing = r'<meta\b(?=[^>]*\bname=[\"\']robots[\"\'])[^>]*>'
            if re.search(existing, html, flags=re.I):
                html = re.sub(existing, ROBOTS, html, flags=re.I)
            else:
                assert "</head>" in html, f"Missing head end in {portal}"
                html = html.replace("</head>", ROBOTS + "</head>", 1)
            portal.write_text(html)
    search = site / "myst.search.json"
    data = json.loads(search.read_text())
    assert data.get("version") == "1" and isinstance(data.get("records"), list)
    records = data["records"]
    data["records"] = [record for record in records if not is_hidden_url(record.get("url", ""))]
    search.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    # Preserve unrelated sitemap XML byte-for-byte, including stylesheet metadata.
    sitemap = site / "sitemap.xml"
    if sitemap.exists():
        xml = sitemap.read_text()
        def remove_hidden(match):
            loc = re.search(r"<loc>(.*?)</loc>", match.group(0), re.S)
            return "" if loc and is_hidden_url(loc.group(1).strip()) else match.group(0)
        sitemap.write_text(re.sub(r"[ \t]*<url>.*?</url>\s*", remove_hidden, xml, flags=re.S))
    return injected, len(records) - len(data["records"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=ROOT / "_build" / "html")
    args = parser.parse_args()
    pages, records = publish(args.site)
    print(f"Account navigation: injected {pages} book pages; omitted {records} hidden search records.")
