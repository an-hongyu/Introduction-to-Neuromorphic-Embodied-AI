"""Check lecture provenance, media integrity, exact examples, and rendered Chapter 7."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import hashlib,json,re
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[1]
source=root/'chapters/08-lidar-encoding.md'
s=source.read_text()
manifest=json.loads((root/'assets/lidar-lecture/manifest.json').read_text())
assert len(manifest['images'])==24
assert sum(r['frames']>1 for r in manifest['images'])==2
assert len(manifest['videos'])==3
# Five late-lecture dataset/mission demonstration images remain archived as source
# assets, but are intentionally not displayed in the textbook chapter.
excluded_figures = {
    'wads-winter-point-cloud.png',
    'cadc-driving-example.png',
    'waymo-lidar-labels.png',
    'sydney-urban-objects.png',
    'lidar-detection-example.png',
    # Original slide media retained in the source archive but no longer shown.
    'silicon-photonics-lidar.png',
    'phased-array-animation.gif',
}
assert len(excluded_figures) == 7
for r in manifest['images']:
    path=root/'assets/lidar-lecture'/r['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256'],path
    with Image.open(path) as im:
        assert list(im.size)==r['size']
        assert getattr(im,'n_frames',1)==r['frames']
    src = '../assets/lidar-lecture/' + r['file']
    label = 'fig-lidar-' + Path(r['file']).stem
    if r['file'] in excluded_figures:
        assert src not in s and label not in s
    else:
        assert src in s and label in s
assert 'sensor-course-lidar.png' in s and ':label: fig-sensor-lidar' in s
assert '(85-exercises)=' in s
assert '## 7.9 Worked neural encoder: 36 angular sectors' in s
assert '## 7.10 Connect the encoder to spatial representations' in s
assert '(lidar-interactive-border-maze)=' in s
assert '### 7.9.7 Interactive square and circular mazes' in s
assert 'border-cell-guided.html' in s and 'border-cell-maze.html' in s
assert '0.50' in s and '0.55' in s  # distinct example and lab RF widths
assert '## 7.11 Additional Reading Materials' in s
assert not re.search(r'\bdatasets?\b', s, re.I)
questions=s.split('## 7.12 Exercises',1)[1].split('## References',1)[0]
assert len(re.findall(r'^\d+\. ',questions,re.M))==16
solutions=(root/'chapters/solutions-embodied.md').read_text()
answers=solutions.split('## Chapter 7',1)[1].split('## Chapter 8',1)[0]
assert len(re.findall(r'^\d+\. ',answers,re.M))==16
assert '(lidar-solutions)=' in solutions
# Chapter 7 is a textbook explanation, not a Python coding tutorial.
# Its neural-encoding equations, examples, and interactive links remain present.
assert not re.search(r'```python\\n', s)
assert 'r_k=5+45' in s
assert 'poisson' in s.lower()
assert 'lidar_lif_spikes(' not in s
assert 'lidar-lif-border' in s
assert np.isclose(3e8*100e-9/2,15)
assert np.isclose(3e8*1e-9/2,.15)
assert np.isclose(42.8*.5,21.4)
assert np.isclose(1-np.exp(-42.8*.001),0.041897,atol=1e-6)

class Page(HTMLParser):
    def __init__(self):super().__init__();self.images=[];self.frames=[];self.ids=set();self.links=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.add(a['id'])
        if tag=='img':self.images.append(a.get('src',''))
        if tag=='iframe':self.frames.append(a.get('src',''))
        if tag=='a':self.links.append(a.get('href',''))
    def handle_data(self,s):self.text.append(s)
htmlroot=root/'_build/html';page=htmlroot/'chapters/lidar-encoding/index.html'
assert page.is_file()
p=Page();p.feed(page.read_text())
assert {'85-exercises','id-85-exercises'} & p.ids
assert 'fig-sensor-lidar' in p.ids
assert 'lidar-interactive-border-maze' in p.ids
assert sum('border-cell-guided.html' in url for url in p.frames)==1
assert sum('border-cell-maze.html' in url for url in p.frames)==1
base='/Introduction-to-Neuromorphic-Embodied-AI'
for rec in manifest['images']:
    key=Path(rec['file']).stem
    if rec['file'] in excluded_figures:
        assert 'fig-lidar-'+key not in p.ids
        continue
    assert 'fig-lidar-'+key in p.ids
    # MyST may truncate filenames; compare the actual published bytes instead.
    found=False
    for src in p.images:
        u=urlsplit(src);path=unquote(u.path)
        if u.scheme or u.netloc:continue
        if path.startswith(base+'/'):path=path[len(base):]
        q=htmlroot/path.lstrip('/') if path.startswith('/') else page.parent/path
        if q.is_file() and hashlib.sha256(q.read_bytes()).hexdigest()==rec['sha256']:found=True;break
    assert found,'Image missing from rendered page: '+key
for video in manifest['videos']:
    embedded = any('lidar-lecture-media.html?v='+video['id'] in u for u in p.frames)
    linked = any(video['watch_url'] in u for u in p.links)
    if video['id'] == 'NZKvf1cXe8s':
        assert embedded and linked, 'The LiDAR 101 teaching video must remain accessible'
    else:
        assert not embedded and not linked, 'Dataset/campus demo video must not appear in Chapter 7'
player=htmlroot/'lidar-lecture-media.html'
assert player.is_file()
player_text=player.read_text()
assert 'youtube-nocookie.com/embed/' in player_text
assert 'addEventListener' in player_text and 'data:image/jpeg;base64' in player_text
for v in manifest['videos']:assert v['id'] in player_text
assert 'Neural Encoding and the ANN' not in page.read_text()
solution_html=htmlroot/'chapters/solutions-embodied/index.html'
q=Page();q.feed(solution_html.read_text())
assert 'lidar-solutions' in q.ids
exercise_links = [x for x in q.links if 'lidar-encoding' in x and 'exercises' in x]
assert exercise_links
assert all(unquote(urlsplit(x).fragment) in p.ids for x in exercise_links)
print('Chapter 7 verified: source figures/videos, 16 exercises/answers, explanatory equations and no inline Python samples, and no dataset figures.')
