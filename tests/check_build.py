"""Smoke-check published content, equation rendering, images, and local URLs."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import hashlib
import json
import re
import subprocess
import sys
from PIL import Image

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
# Preserve the original slide image archive, but publish only figures that support the textbook narrative.
chapter2_source = (Path(__file__).resolve().parents[1] / 'chapters' / '03-computational-neuron-models.md').read_text()
lecture_assets = Path(__file__).resolve().parents[1] / 'assets' / 'ch2-hh-slides'
assert len(list(lecture_assets.glob('slide-*.webp'))) == 58, 'Expected 58 original source slide images in the archive'
for i in range(1, 59):
    slide = f'slide-{i:02d}.webp'
    asset = lecture_assets / slide
    assert asset.is_file() and asset.stat().st_size > 2000, f'Original HH slide image missing: {slide}'
selected = {10, 22, 39, 45, 47, 50, 51}
for i in selected:
    assert f'../assets/ch2-hh-slides/slide-{i:02d}.webp' in chapter2_source, f'Selected HH figure {i} missing'
    assert f'fig-ch2-hh-slide-{i:02d}' in chapter2_source, f'Selected HH figure {i} label missing'
# Verify the selected LIF illustrations without publishing the source title page.
lif_assets = Path(__file__).resolve().parents[1] / 'assets' / 'ch2-lif'
lif_manifest = json.loads((lif_assets / 'manifest.json').read_text())
lif_figures = lif_manifest['figures']
assert lif_manifest['excluded_slides'] == [1], 'The LIF title slide must remain excluded'
assert len(lif_figures) == 9, 'Expected nine selected LIF illustrations'
assert len({figure['label'] for figure in lif_figures}) == len(lif_figures), 'Duplicate LIF figure labels'
for figure in lif_figures:
    asset = lif_assets / figure['file']
    assert figure['source_slides'] and all(type(slide) is int and slide >= 2 for slide in figure['source_slides']), f'Invalid LIF source slide: {asset.name}'
    assert asset.is_file(), f'LIF illustration missing: {asset.name}'
    assert hashlib.sha256(asset.read_bytes()).hexdigest() == figure['sha256'], f'LIF source image changed: {asset.name}'
    with Image.open(asset) as illustration:
        assert illustration.size == (figure['width'], figure['height']), f'LIF image dimensions changed: {asset.name}'
        assert getattr(illustration, 'n_frames', 1) == figure['frames'], f'LIF animation frames changed: {asset.name}'
    assert f'../assets/ch2-lif/{asset.name}' in chapter2_source, f'LIF illustration not embedded: {asset.name}'
    assert f':label: {figure["label"]}' in chapter2_source, f'LIF figure label missing: {asset.name}'
    assert figure['label'] in all_html and asset.stem in all_html, f'LIF illustration not published: {asset.name}'
    if asset.suffix.lower() == '.gif':
        # MyST shortens file-name prefixes when adding its content hash.
        published = root.rglob('*.gif')
        assert any(hashlib.sha256(path.read_bytes()).hexdigest() == figure['sha256'] for path in published), f'Original LIF animation bytes not published: {asset.name}'
lecture_prompt = re.compile(r'\bread\s+the\s+(?:figure|animation)\b', re.IGNORECASE)
for chapter in (Path(__file__).resolve().parents[1] / 'chapters').glob('*.md'):
    assert not lecture_prompt.search(chapter.read_text()), f'Lecture-style prompt remains in {chapter.name}'
assert '58 slides of the original' not in chapter2_source, 'Outdated HH slide-walkthrough introduction remains'
assert 'slide-by-slide companion' not in chapter2_source.lower(), 'Chapter 2 still redirects to a separate HH guide'
assert 'Tinotenda Taderera' in all_html, 'Reviewer acknowledgement is missing from the published book'
assert len(list(root.rglob('*.ipynb'))) >= 12, 'Expected all ten labs plus the Hodgkin–Huxley and Nengo notebooks'
lab_pages = ('lif-neuron', 'visual-perception', 'lidar-encoding', 'vibration-encoding',
             'hebbian-learning', 'place-cells', 'grid-to-place', 'head-direction-cells',
             'border-cells', 'speed-cells')
for number, slug in enumerate(lab_pages, 1):
    notebook_page = (root / 'notebooks' / slug / 'index.html').read_text()
    assert f'<title>Lab {number} — ' in notebook_page, f'Incorrect lab number for {slug}'
lab_nav = re.findall(r'<a title="Lab (\d+) — ', notebook_page)
assert lab_nav == [str(n) for n in range(1, len(lab_pages) + 1)], f'Incorrect lab navigation order: {lab_nav}'
for title in ('Lab Guides and Companion Notebooks', 'Place Cell Experiment Guide',
              'Laboratory Guide · Computational Models of Neurons', 'Integrated Sensory Encoding'):
    assert title not in notebook_page, f'Redundant sidebar entry: {title}'
assert len(list(root.rglob('*.png'))) >= 17, 'Expected at least seventeen notebook figure outputs'
assert (root / 'lif-interactive.html').is_file(), 'Missing embedded LIF application'
assert 'Interactive LIF neuron explorer' in all_html, 'Missing LIF iframe in chapter'
assert (root / 'grid-place-interactive.html').is_file(), 'Missing grid/place interactive asset'
assert (root / 'border-cell-maze.html').is_file(), 'Missing border-cell robot maze HTML'
assert (root / 'border-cell-model.js').is_file(), 'Missing border-cell maze model logic'
assert 'Interactive square and circular mazes' in all_html, 'Missing border-cell maze in Chapter 7'
assert (root / 'border-cell-guided.html').is_file(), 'Missing guided LiDAR border-cell lab'
assert 'Interactive grid cell to place cell mapping' in all_html, 'Missing grid/place chapter iframe'
assert 'Grid Cells and Grid-to-Place Mapping' in all_html, 'Missing detailed grid/place chapter'

# Guard against the regression where Chapter 2 showed only a remote link
# instead of the Chapter 10-style embedded protected manuscript.
private_ch2_page = root / 'chapters' / 'private-research-chapter-2' / 'index.html'
assert private_ch2_page.is_file(), 'Private Research Chapter 2 page was not built'
private_ch2_html = private_ch2_page.read_text()
assert 'research-chapter-2-access.html' in private_ch2_html, 'Chapter 2 access iframe missing from generated page'
assert 'Stage-by-step public introduction' not in private_ch2_html, 'The public Stage 1 derivation still displaces the private chapter reader'
private_ch2_access = root / 'research-chapter-2-access.html'
assert private_ch2_access.is_file(), 'Protected Chapter 2 access panel was not published'
access_html = private_ch2_access.read_text()
for required in ('id="private-content"', 'id="reload-chapter"',
                 'https://neuromorphic-research-chapter-2.vercel.app/?embed=1',
                 'research-chapter-2:ready', 'Vercel'):
    assert required in access_html, f'Chapter 2 embedded-reader feature missing: {required}'
assert 'id="open-stages"' in access_html and 'stages.html?v=20261204-adjustable-iterations' in access_html, 'Chapter 2 live time-resolved signal playback link missing'
assert 'v=20261204-adjustable-iterations' in access_html, 'Chapter 2 embedded reader missing cache-refresh marker'
assert 'Adjustable Training Iterations' in access_html and 'Target / Actual spikes' in access_html and 'Replay signal propagation' in access_html and 'Training iterations' in access_html, 'Chapter 2 analog error explanation not exposed in book access panel'
assert 'chatgpt.com/space/page_39eca9' not in access_html, 'Outdated Chapter 2 manuscript link remains'
public_stage1 = root / 'chapters' / 'research-chapter-2-stage1' / 'index.html'
assert public_stage1.is_file(), 'Separate Stage 1 LIF tutorial was not published'
assert 'Stage 1A' in public_stage1.read_text(), 'Stage 1 LIF mathematical tutorial content is missing'

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.urls = []; self.text = []; self.skip_text = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'): self.skip_text += 1
        attrs = dict(attrs)
        if tag == 'a' and attrs.get('href'): self.urls.append(attrs['href'])
        if tag in ('img', 'script', 'iframe') and attrs.get('src'): self.urls.append(attrs['src'])
        if tag == 'link' and attrs.get('href'): self.urls.append(attrs['href'])
    def handle_endtag(self, tag):
        if tag in ('script', 'style'): self.skip_text -= 1
    def handle_data(self, data):
        if not self.skip_text: self.text.append(data)

checked = set()
for page in html_files:
    parser = Links(); parser.feed(page.read_text())
    visible_text = ' '.join(parser.text)
    assert not lecture_prompt.search(visible_text), f'Lecture-style prompt remains in generated page {page.relative_to(root)}'
    assert '58 slides of the original' not in visible_text, f'Outdated HH slide-walkthrough introduction remains in {page.relative_to(root)}'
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
subprocess.run([sys.executable, str(Path(__file__).with_name("check_private_chapter.py")), "--built"], check=True)
