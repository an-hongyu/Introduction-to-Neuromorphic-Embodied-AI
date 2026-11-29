"""Check IEEE lists, citation targets, and the corresponding rendered pages."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REFERENCE_HEADING = re.compile(r"^#{2,3} (?:Book references|References(?: and further reading)?)$", re.M)
REFERENCE = re.compile(r"^(?:\(([\w-]+-ref-\d+)\)=\n+)?\[(\d+)\] ([^\n]+)$", re.M)
CITATION = re.compile(r"\[\[(\d+)\]\]\(([^)#\s]*)#([\w-]+-ref-\d+)\)")
NUMBER = re.compile(r"^\[(\d+)\]")
DOI_RESOLVER = re.compile(r"https?://(?:(?:www|dx)\.)?doi\.org/", re.I)
FULL_AUTHOR = (
    "Hongyu An", "Wulfram Gerstner", "Eric R. Kandel", "Alan L. Hodgkin",
    "Xiaosheng Zhang", "Noah Zins", "Randall C. O'Reilly", "Peter Corke",
    "Donald O. Hebb", "Guo-qiang Bi", "Tianze Liu",
)


def markdown(path):
    if path.suffix == ".md":
        return path.read_text(encoding="utf-8")
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return "\n\n".join("".join(cell["source"]) for cell in notebook["cells"]
                       if cell["cell_type"] == "markdown")


def check_format(path, number, entry):
    assert entry.endswith("."), (path, number, "missing terminal period")
    assert "Art. no. no." not in entry and ".[Online]" not in entry, (path, number)
    if "doi:" in entry:
        assert re.search(r"doi: \[10\.[^]]+\]\(https://[^)]+\)", entry), (path, number, "unlinked DOI")
    if "[Online]" in entry:
        assert "[Online]. Available:" in entry, (path, number)
    authors = entry.split("“", 1)[0].split("*", 1)[0]
    assert not any(full in authors for full in FULL_AUTHOR), (path, number, authors)


class RenderedReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.numbers = []
        self.citations = set()
        self.automatic_bibliography = False
        self.paragraph = None
        self.link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and "myst-bibliography" in attrs.get("class", "").split():
            self.automatic_bibliography = True
        if tag == "p":
            self.paragraph = (attrs.get("id"), [])
        if tag == "a":
            target = unquote(urlsplit(attrs.get("href", "")).fragment)
            if re.fullmatch(r"[\w-]+-ref-\d+", target):
                self.link = (target, [])

    def handle_data(self, data):
        if self.paragraph:
            self.paragraph[1].append(data)
        if self.link:
            self.link[1].append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.paragraph:
            label, content = self.paragraph
            match = NUMBER.match("".join(content).strip())
            if match:
                self.numbers.append(int(match[1]))
                if label:
                    self.anchors.append((label, int(match[1])))
            self.paragraph = None
        if tag == "a" and self.link:
            target, content = self.link
            match = NUMBER.fullmatch("".join(content).strip())
            if match:
                self.citations.add((target, int(match[1])))
            self.link = None


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--html", action="store_true", help="Also verify the built HTML output.")
args = parser.parse_args()

documents = [ROOT / "index.md", *sorted((ROOT / "chapters").glob("*.md")),
             *sorted((ROOT / "notebooks").glob("*.ipynb"))]
sources = {}
references = {}
for path in documents:
    source = markdown(path)
    # MyST interprets DOI resolver links as new citations in Markdown. The
    # hand-formatted lists link the printed DOI to the publisher or index instead.
    assert not DOI_RESOLVER.search(source), (path.name, "DOI resolver will generate a second bibliography")
    citations = [(int(n), relative, label) for n, relative, label in CITATION.findall(source)]
    matches = list(REFERENCE.finditer(source))
    heading = REFERENCE_HEADING.search(source)
    if not heading and not matches and not citations:
        continue
    assert heading and matches and len(REFERENCE_HEADING.findall(source)) == 1, path.name
    assert all(match.start() > heading.end() for match in matches), path.name
    assert "## Additional Reading Materials" not in source[heading.end():], path.name
    entries = [(match[1], int(match[2]), match[3]) for match in matches]
    assert [n for _, n, _ in entries] == list(range(1, len(entries) + 1)), path.name
    for label, number, entry in entries:
        check_format(path.name, number, entry)
        if path.suffix == ".md":
            assert label, (path.name, number)
        if label:
            assert label not in references, (path.name, number, label)
            references[label] = (path, number)
    if any(label for label, _, _ in entries):
        first_appearances = list(dict.fromkeys(label for _, relative, label in citations if not relative))
        assert first_appearances == [label for label, _, _ in entries], (path.name, first_appearances)
    sources[path] = (entries, citations)

for path, (_, citations) in sources.items():
    for number, relative, label in citations:
        target_path = (path.parent / relative).resolve() if relative else path
        assert references.get(label) == (target_path, number), (path.name, number, relative, label)

total = sum(len(entries) for entries, _ in sources.values())
print(f"IEEE source consistency passed: {total} entries across {len(sources)} chapters and notebooks.")

html = ROOT / "_build" / "html"
if args.html or (html / "index.html").is_file():
    for path, (entries, citations) in sources.items():
        slug = re.sub(r"^\d+-", "", path.stem.replace("_", "-"))
        route = path.parent.relative_to(ROOT) / slug
        candidates = [html / route / "index.html", html / f"{route}.html"]
        rendered = next((file for file in candidates if file.is_file()), None)
        assert rendered, (path.name, "published page missing")
        contents = rendered.read_text(encoding="utf-8")
        # Standalone source archives can retain their original citations.
        if '<meta name="book-route-alias" content="true">' in contents:
            continue
        page = RenderedReferences()
        page.feed(contents)
        assert not page.automatic_bibliography, (path.name, "duplicate MyST bibliography")
        assert page.numbers == [n for _, n, _ in entries], (path.name, page.numbers)
        assert page.anchors == [(label, n) for label, n, _ in entries if label], (path.name, page.anchors)
        assert page.citations == {(label, n) for n, _, label in citations}, (path.name, page.citations)
    for asset, expected in [("lif-interactive.html", [1]), ("grid-place-interactive.html", [1, 2])]:
        page = RenderedReferences()
        page.feed((html / asset).read_text(encoding="utf-8"))
        assert page.numbers == expected, (asset, page.numbers)
    print(f"IEEE rendered references passed: {total} entries and two interactive lab reference lists.")
