"""Check book navigation and keep retired research routes out of the public site."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parents[1]
RESEARCH_PAGES = {
    "research": "research",
    "11-lif-probability-multiplication": "lif-probability-multiplication",
    "12-private-research-chapter-2": "private-research-chapter-2",
    "research-chapter-2-stage1": "research-chapter-2-stage1",
    "13-private-research-chapter-3": "private-research-chapter-3",
}
RESEARCH_ASSETS = {
    "book-session-nav.js",
    "private-chapter-access.html",
    "research-chapter-2-access.html",
    "research-chapter-2-stage1.html",
}
PRIVATE_PAYLOADS = {"lif-model.js", "lif-ui.js", "chapter-zh.html", "chapter-en.html"}


def walk_toc(items):
    for item in items:
        yield item
        yield from walk_toc(item.get("children", []))


def is_research_url(url):
    path = urlsplit(url).path.rstrip("/").removesuffix("/index.html").removesuffix(".html")
    return any(f"/{path.lstrip('/')}".endswith(f"/chapters/{slug}") for slug in RESEARCH_PAGES.values())


parser = argparse.ArgumentParser()
parser.add_argument("--built", action="store_true", help="Also check generated public pages.")
args = parser.parse_args()
config = yaml.safe_load((ROOT / "myst.yml").read_text())
toc = config["project"]["toc"]
intro_index = next(i for i, item in enumerate(toc) if item.get("title") == "Introduction")
assert toc[intro_index + 1]["title"] == "Foundations"
assert not any(item.get("title") == "Context and Roadmap" for item in toc)
group_index = next(i for i, item in enumerate(toc) if item.get("title") == "Encoding, Sensing, and Embodied Learning")
children = toc[group_index]["children"]
assert children[-1]["file"] == "chapters/10-associative-learning-robot.md"
assert toc[group_index + 1]["title"] == "Lab Part I · Computational Modeling Laboratories"
calibration = toc[group_index + 2]
assert calibration["file"] == "chapters/14-animal-navigation-calibration.md"
assert toc[group_index + 3]["file"] == "chapters/embodied-ai-system-integration.md"
remaining_titles = [item.get("title") for item in toc[group_index + 4:]]
# The exercise-center generator inserts its own group before the solutions at build time.
assert remaining_titles in (["Solutions to Exercises"], ["Exercises & Interactive Questions", "Solutions to Exercises"])
assert 'title: "Lab Part II · Biological Calibration and Validation"' in (ROOT / calibration["file"]).read_text()
assert 'title: "Lab Part III · Embodied AI System Integration"' in (ROOT / toc[group_index + 3]["file"]).read_text()
assert [item["file"] for item in calibration["children"]] == [
    "chapters/animal-speed-cells.md",
    "chapters/animal-border-cells.md",
    "chapters/animal-head-direction-cells.md",
    "chapters/animal-grid-cells.md",
    "chapters/animal-place-cells.md",
    "chapters/animal-time-cells.md",
    "chapters/animal-barnes-maze.md",
    "chapters/animal-t-maze.md",
]
research_files = {f"chapters/{name}.md" for name in RESEARCH_PAGES}
for item in walk_toc(toc):
    assert item.get("title") != "Research", "Retired Research group remains in the TOC."
    assert item.get("file") not in research_files, f"Retired chapter remains in the TOC: {item}"

static_files = config["project"]["static_files"]
assert not {f"assets/{name}" for name in RESEARCH_ASSETS}.intersection(static_files)
for directory in (ROOT / "assets", ROOT / "chapters"):
    assert not any(p.name in PRIVATE_PAYLOADS for p in directory.rglob("*")), "Protected files entered public source."

if args.built:
    site = ROOT / "_build" / "html"
    for slug in RESEARCH_PAGES.values():
        assert not (site / "chapters" / slug).exists(), f"Retired chapter was built: {slug}"
        assert not (site / "chapters" / f"{slug}.html").exists(), f"Retired chapter was built: {slug}"
    assert not any((site / name).exists() for name in RESEARCH_ASSETS)
    assert not any(p.name in PRIVATE_PAYLOADS for p in site.rglob("*")), "Protected files entered the public build."

    nav_script = '<script defer src="/Introduction-to-Neuromorphic-Embodied-AI/book-session-nav.js"></script>'
    for page_file in site.rglob("*.html"):
        html = page_file.read_text()
        if 'class="myst-primary-sidebar' in html:
            assert nav_script not in html, f"Retired Research navigation script remains in {page_file}"
            assert 'title="Research"' not in html, f"Retired Research group remains in {page_file}"

    search = json.loads((site / "myst.search.json").read_text())
    assert search.get("version") == "1" and search["records"], "Search index missing or empty."
    assert not any(is_research_url(record.get("url", "")) for record in search["records"])
    sitemap = site / "sitemap.xml"
    if sitemap.exists():
        assert not any(is_research_url(loc.text or "") for loc in ET.parse(sitemap).iterfind(".//{*}loc"))

print("Verified book navigation and retirement of Research pages, standalone assets, and search entries.")
