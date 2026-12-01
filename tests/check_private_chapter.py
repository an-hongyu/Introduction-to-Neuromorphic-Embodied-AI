"""Verify the public Chapter 10 portal without copying protected content."""
from html.parser import HTMLParser
from pathlib import Path
import argparse
import re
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
assert [item["file"] for item in children[-2:]] == ["chapters/10-associative-learning-robot.md", CHAPTER]
assert toc[group_index + 1]["title"] == "Computational Laboratories"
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
    assert not any(p.name in private_names for p in site.rglob("*")), "Protected files entered the public build."
    navigation = re.findall(r'<a[^>]+title="(Chapter \d+[^\"]*)"', html)
    numbers = [int(re.match(r"Chapter (\d+)", title)[1]) for title in navigation]
    assert 9 in numbers and 10 in numbers and numbers.index(9) < numbers.index(10)

print("Private chapter portal passed: sidebar order, protected iframe boundary, safe sign-in link, and no copied private assets.")
