"""Check that publication suppresses only the hidden route and stays idempotent."""
from pathlib import Path
import importlib.util
import json
import tempfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("session_publication", ROOT / "tools" / "publish_session_navigation.py")
publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)
hidden = "/chapters/lif-probability-multiplication"
hidden_records = [{"url": url, "position": i} for i, url in enumerate([
    hidden, hidden + "/", hidden + "#section", publication.BASE + hidden + "/#section",
    "https://an-hongyu.github.io" + publication.BASE + hidden,
])]
public_records = [{"url": url, "position": i} for i, url in enumerate([
    "/", "/chapters/associative-learning-robot", hidden + "-related", "/notebooks/lif-neuron",
])]
with tempfile.TemporaryDirectory() as directory:
    site = Path(directory)
    book = '<html><body><nav class="myst-primary-sidebar-toc"></nav><p>Public chapter</p></body></html>'
    standalone = '<html><body><p>Standalone laboratory</p></body></html>'
    (site / "index.html").write_text(book)
    portal = site / hidden.lstrip('/') / 'index.html'
    portal.parent.mkdir(parents=True)
    portal.write_text('<html><head><title>Access panel</title></head><body>Protected chapter access</body></html>')
    (site / "private-chapter-access.html").write_text(standalone)
    (site / "myst.search.json").write_text(json.dumps({"version": "1", "records": public_records + hidden_records}))
    sitemap_start = '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    public_sitemap = '<url><loc>https://example.test/chapters/associative-learning-robot</loc></url>'
    hidden_sitemap = '<url><loc>https://example.test' + hidden + '/</loc></url>'
    (site / "sitemap.xml").write_text(sitemap_start + public_sitemap + hidden_sitemap + '</urlset>')
    assert publication.publish(site) == (1, len(hidden_records))
    assert json.loads((site / "myst.search.json").read_text())["records"] == public_records
    assert (site / "sitemap.xml").read_text() == sitemap_start + public_sitemap + '</urlset>'
    assert (site / "private-chapter-access.html").read_text() == standalone
    assert (site / "index.html").read_text() == book.replace('</body>', publication.SCRIPT + '</body>')
    assert portal.read_text().count(publication.ROBOTS) == 1
    assert 'Protected chapter access' in portal.read_text()
    assert (site / "book-session-nav.js").read_text() == (ROOT / "assets" / "book-session-nav.js").read_text()
    before = {str(p.relative_to(site)): p.read_bytes() for p in site.rglob('*') if p.is_file()}
    assert publication.publish(site) == (0, 0)
    assert {str(p.relative_to(site)): p.read_bytes() for p in site.rglob('*') if p.is_file()} == before
print("Account publication passed: hidden search/sitemap exclusion, preserved public routes, scoped scripts, and idempotence.")
