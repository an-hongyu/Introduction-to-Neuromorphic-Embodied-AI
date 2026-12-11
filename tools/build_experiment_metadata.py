"""Stamp the actual source revision into published experiment records."""
import datetime
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def build_metadata():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    # Build products and untracked QA files do not change the tracked source revision.
    status = subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, text=True)
    dirty = any(line[3:] != 'assets/experiment-build.js' for line in status.splitlines())
    return dict(source_commit=commit, built_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                repository='https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI', dirty=dirty)

if __name__ == '__main__':
    metadata = build_metadata()
    (ROOT / 'assets/experiment-build.js').write_text('globalThis.NEAI_BUILD = ' + json.dumps(metadata) + ';\n')
    print('Experiment source revision:', metadata['source_commit'], '(modified)' if metadata['dirty'] else '(clean)')
