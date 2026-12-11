"""Run the advertised generator in isolation and detect notebook overwrites."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as directory:
    work = Path(directory)
    (work / 'tools').mkdir()
    (work / 'assets').mkdir()
    (work / 'tests').mkdir()
    for name in ['build_course_assets.py', 'build_lif_examples.py', 'build_grid_place_examples.py']:
        shutil.copy2(ROOT / 'tools' / name, work / 'tools' / name)
    shutil.copytree(ROOT / 'notebooks', work / 'notebooks')
    def notebooks():
        return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (work / 'notebooks').glob('*.ipynb')}
    before = notebooks()
    subprocess.run([sys.executable, str(work / 'tools/build_course_assets.py')], cwd=work, check=True)
    assert notebooks() == before, 'Asset regeneration changed a maintained notebook'
    figures = list((work / 'assets').glob('*-course-*.png'))
    assert len(figures) == 8 and all(path.stat().st_size > 1000 for path in figures), figures
    subprocess.run([sys.executable, str(work / 'tools/build_grid_place_examples.py')], cwd=work, check=True)
    assert notebooks() == before, 'Grid/place regeneration changed a maintained notebook'
    assert (work / 'tests/grid_place_reference.json').is_file()
    assert len(list((work / '_build/grid-place-review').glob('*.png'))) == 2
    print('PASS: all notebooks unchanged after both generators; teaching figures and grid/place fixtures generated.')
