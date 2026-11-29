"""Smoke-check published content, equation rendering, images, and local URLs."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import subprocess
import sys

subprocess.run([sys.executable, str(Path(__file__).with_name('check_visual_chapter.py'))], check=True)
subprocess.run([sys.executable, str(Path(__file__).with_name('check_visual_slide_figures.py'))], check=True)

subprocess.run(['node', str(Path(__file__).with_name('test_lif_interactive.cjs'))], check=True)
subprocess.run(['node', str(Path(__file__).with_name('test_grid_place_interactive.cjs'))], check=True)
subprocess.run(['node', str(Path(__file__).with_name('test_border_cell_maze.cjs'))], check=True)

root = Path(__file__).resolve().parents[1] / '_build/html'
base = '/Introduction-to-Neuromorphic-Embodied-AI'
html_files = list(root.rglob('*.html'))
assert (root / 'index.html').is_file(), 'Homepage was not generated'
assert (root / 'chapters' / 'preface.html').is_file() or (root / 'chapters' / 'preface' / 'index.html').is_file(), 'Author Preface was not generated'
assert len(html_files) >= 22, f'Expected at least 22 book pages, found {len(html_files)}'
all_html = '\n'.join(p.read_text() for p in html_files)
for text in ['Introduction to Neuromorphic Embodied AI', 'Closed-Loop Overview',
             'Neurons and Synapses', 'Spatial Cells', 'Computational Models of Neurons',
             'Hebbian Learning and Synaptic Plasticity', 'Place Cell', 'Visual Perception',
             'Inertial Sensing', 'LiDAR', 'Nengo', 'Associative Learning Robot',
             'Course-to-Book Reading Map', 'Curriculum and Development Roadmap', 'colab.research.google.com']:
    assert text in all_html, f'Missing published content: {text}'
assert 'katex' in all_html or 'MathJax' in all_html or '<math' in all_html, 'No rendered mathematics'
assert 'Toward Robots That Learn from Experience' in all_html, 'Preface heading is missing'
assert 'Part I' in all_html and 'Part II' in all_html and 'Part III' in all_html, 'Three core neuron model sections missing'
assert 'Slide-by-Slide Read-Along' in all_html and 'Slide 58' in all_html, '58-slide HH lecture commentary missing'
assert 'Tinotenda Taderera' in all_html, 'Reviewer acknowledgement is missing from the published book'
assert len(list(root.rglob('*.ipynb'))) >= 8, 'Expected eight downloadable laboratories'
assert len(list(root.rglob('*.png'))) >= 17, 'Expected at least seventeen notebook figure outputs'
assert (root / 'lif-interactive.html').is_file(), 'Missing embedded LIF application'
assert 'Interactive LIF neuron explorer' in all_html, 'Missing LIF iframe in chapter'
assert (root / 'grid-place-interactive.html').is_file(), 'Missing grid/place interactive asset'
assert (root / 'border-cell-maze.html').is_file(), 'Missing border-cell robot maze HTML'
assert (root / 'border-cell-model.js').is_file(), 'Missing border-cell maze model logic'
assert 'Interactive square and circular mazes' in all_html, 'Missing border-cell maze in Chapter 8'
assert (root / 'border-cell-guided.html').is_file(), 'Missing guided LiDAR border-cell lab'
assert 'Interactive grid cell to place cell mapping' in all_html, 'Missing grid/place chapter iframe'
assert 'Grid Cells and Grid-to-Place Mapping' in all_html, 'Missing detailed grid/place chapter'

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.urls = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and attrs.get('href'): self.urls.append(attrs['href'])
        if tag in ('img', 'script', 'iframe') and attrs.get('src'): self.urls.append(attrs['src'])
        if tag == 'link' and attrs.get('href'): self.urls.append(attrs['href'])

checked = set()
for page in html_files:
    parser = Links(); parser.feed(page.read_text())
    for url in parser.urls:
        parts = urlsplit(url)
        if parts.scheme or parts.netloc: continue
        path = unquote(parts.path)
        if path == base or path.startswith(base + '/'):
            path = path[len(base):] or '/'
        target = page if not path else (root / path.lstrip('/') if path.startswith('/') else page.parent / path)
        candidates = [target, target.with_suffix('.html'), target / 'index.html']
        assert any(p.is_file() for p in candidates), f'Broken local URL in {page.relative_to(root)}: {url}'
        resolved = next(p for p in candidates if p.is_file())
        if parts.fragment and resolved.suffix == '.html':
            anchor = unquote(parts.fragment)
            text = resolved.read_text()
            assert f'id="{anchor}"' in text or f"id='{anchor}'" in text, f'Missing anchor in {page}: {url}'
        checked.add(url)
print(f'Verified {len(html_files)} HTML pages, equations, notebook, figures, and {len(checked)} local URLs.')

subprocess.run([sys.executable, str(Path(__file__).with_name("check_lidar_chapter.py"))], check=True)
