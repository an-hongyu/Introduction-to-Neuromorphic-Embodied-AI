"""Verify the public Chapter 10 portal without copying protected content."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import re
import json
import subprocess
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = "chapters/11-lif-probability-multiplication.md"
ACCESS_ASSET = "assets/private-chapter-access.html"
ORIGIN = "https://neuromorphic-private-chapter.hongyu-an-8214.chatgpt.site"


class AccessPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames = []
        self.links = []
        self.external_scripts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "iframe":
            self.frames.append(attrs)
        if tag == "a":
            self.links.append(attrs)
        if tag == "script" and "src" in attrs:
            self.external_scripts.append(attrs["src"])


parser = argparse.ArgumentParser()
parser.add_argument("--built", action="store_true", help="Also check generated public pages.")
args = parser.parse_args()
config = yaml.safe_load((ROOT / "myst.yml").read_text())
toc = config["project"]["toc"]
group_index = next(i for i, item in enumerate(toc) if item.get("title") == "Encoding, Sensing, and Embodied Learning")
children = toc[group_index]["children"]
assert children[-1]["file"] == "chapters/10-associative-learning-robot.md"
assert not any(item.get("file") == CHAPTER for item in children)
assert toc[group_index + 1]["title"] == "Computational Laboratories"
research = next(item for item in toc if item.get("title") == "Research")
assert research["children"][0]["file"] == "chapters/research.md"
assert research["children"][1] == {"file": CHAPTER, "hidden": True}
assert (ROOT / "chapters/research.md").exists()
assert config["project"]["static_files"].count("assets/book-session-nav.js") == 1
home = (ROOT / "index.md").read_text()
assert CHAPTER not in home and "Chapter 10" not in home
subprocess.run(["node", str(ROOT / "tests" / "test_book_session_nav.cjs")], check=True)
subprocess.run([sys.executable, str(ROOT / "tests" / "test_session_publication.py")], check=True)
assert config["project"]["static_files"].count(ACCESS_ASSET) == 1

chapter = (ROOT / CHAPTER).read_text()
assert 'title: "Chapter 10 ' in chapter and "(Private)" in chapter
assert chapter.count("```{iframe}") == 1
assert "/Introduction-to-Neuromorphic-Embodied-AI/private-chapter-access.html" in chapter
assert ":class: private-lif-chapter" in chapter
assert "$$" not in chapter and "\\[" not in chapter and "```python" not in chapter
assert len(chapter.splitlines()) < 40, "The public portal should contain only access instructions."

asset = (ROOT / ACCESS_ASSET).read_text()
page = AccessPage()
page.feed(asset)
assert len(page.frames) == 1 and page.frames[0]["src"] == ORIGIN + "/?embed=1"
assert not page.external_scripts, "Public portal must not load protected model scripts directly."
signin = next(link for link in page.links if link.get("id") == "open-chapter")
assert signin["href"] == ORIGIN + "/"
assert signin["target"] == "_blank"
assert {"noopener", "noreferrer"}.issubset(signin["rel"].split())
assert "event.origin !== PRIVATE_ORIGIN" in asset
assert "event.source !== frame.contentWindow" in asset
assert "Number.isFinite(data.height)" in asset and "Number.isFinite(data.top)" in asset
assert "innerHTML" not in asset and "fetch(" not in asset
assert "lif-private-chapter:ready" in asset and "lif-private-chapter:scroll" in asset

# Check names and boundaries only; private prose, equations and payloads must
# never become public test fixtures or snapshots.
private_names = {"lif-model.js", "lif-ui.js", "chapter-zh.html", "chapter-en.html"}
for directory in (ROOT / "assets", ROOT / "chapters"):
    assert not any(p.name in private_names for p in directory.rglob("*")), "Protected files were copied into public source."
assert not any(name in chapter or name in asset for name in private_names)

if args.built:
    site = ROOT / "_build" / "html"
    built_access = site / "private-chapter-access.html"
    # The existing exercise post-build pass adds this same-origin helper to
    # every HTML file. Permit only that known addition to the access panel.
    exercise_helper = '<script defer src="/Introduction-to-Neuromorphic-Embodied-AI/exercise-resize.js"></script>'
    built_access_html = built_access.read_text()
    assert built_access_html.replace(exercise_helper, "", 1) == asset
    published = site / "chapters" / "lif-probability-multiplication" / "index.html"
    html = published.read_text()
    assert "Private Chapter 10 access" in html
    assert "private-chapter-access.html" in html
    assert '<meta name="robots" content="noindex, nofollow, noarchive">' in html
    assert not any(p.name in private_names for p in site.rglob("*")), "Protected files entered the public build."
    navigation = re.findall(r'<a[^>]+title="(Chapter \d+[^\"]*)"', html)
    numbers = [int(re.match(r"Chapter (\d+)", title)[1]) for title in navigation]
    # A hidden page has no selected public folder, so the theme may render
    # all public chapter groups collapsed. Only the private entry must be absent.
    assert 10 not in numbers
    nav_script = '<script defer src="/Introduction-to-Neuromorphic-Embodied-AI/book-session-nav.js"></script>'
    assert nav_script in html and nav_script not in built_access_html
    assert (site / "book-session-nav.js").read_text() == (ROOT / "assets" / "book-session-nav.js").read_text()
    slug = "lif-probability-multiplication"
    # MyST may serialize the source TOC, including hidden file names, in its
    # hydration scripts. Check the rendered homepage rather than that config.
    home_markup = re.sub(r'<(script|style)\b[^>]*>.*?</\1\s*>', "",
                         (site / "index.html").read_text(), flags=re.I | re.S)
    assert slug not in home_markup and "Chapter 10" not in home_markup, "Hidden chapter advertised on public homepage."
    for page_file in site.rglob("*.html"):
        text = page_file.read_text()
        if 'class="myst-primary-sidebar' not in text:
            continue
        assert text.count(nav_script) == 1, f"Missing/duplicate account navigation script: {page_file}"
        links = re.findall(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>', text)
        def is_chapter_link(href):
            parts = urlsplit(href)
            if parts.netloc and parts.netloc != "an-hongyu.github.io":
                return False
            path = parts.path.rstrip("/")
            base = "/Introduction-to-Neuromorphic-Embodied-AI"
            if path.startswith(base + "/"):
                path = path[len(base):]
            return path == "/chapters/" + slug
        assert not any(is_chapter_link(href) for href in links), f"Hidden chapter advertised in static navigation: {page_file}"
    search = json.loads((site / "myst.search.json").read_text())
    assert search.get("version") == "1" and search["records"], "Search index missing or empty."
    assert not any(slug in record.get("url", "") for record in search["records"]), "Hidden chapter remains in public search."
    sitemap = site / "sitemap.xml"
    assert not sitemap.exists() or slug not in sitemap.read_text(), "Hidden chapter remains in sitemap."

print("Private chapter passed: default-hidden navigation/search, account-gated owner entry, protected iframe, and no copied private assets.")
