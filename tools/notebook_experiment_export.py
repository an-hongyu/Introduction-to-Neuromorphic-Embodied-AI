"""Portable helper copied verbatim into downloadable numbered lab notebooks."""
def save_experiment(filename, *, experiment, configuration, results, protocol=None,
                    state=None, limitations=None, notebook=None):
    import datetime as _datetime
    import importlib.metadata as _metadata
    import json as _json
    import math as _math
    import os as _os
    from pathlib import Path as _Path
    import platform as _platform
    import re as _re
    import subprocess as _subprocess

    def _plain(value):
        if hasattr(value, 'tolist'):
            return _plain(value.tolist())
        if isinstance(value, dict):
            return {str(key): _plain(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [_plain(item) for item in value]
        if isinstance(value, float) and not _math.isfinite(value):
            return None
        return value

    repository = 'https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI'
    commit, dirty = None, None
    supplied = _os.environ.get('NEAI_SOURCE_COMMIT', '')
    if _re.fullmatch(r'[0-9a-fA-F]{40}', supplied):
        commit = supplied
    try:
        origin = _subprocess.check_output(['git', 'remote', 'get-url', 'origin'],
                                         stderr=_subprocess.DEVNULL, text=True).strip()
        if origin.removesuffix('.git').endswith('an-hongyu/Introduction-to-Neuromorphic-Embodied-AI'):
            commit = _subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
            dirty = bool(_subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], text=True).strip())
    except (OSError, _subprocess.CalledProcessError):
        pass
    versions = {'python': _platform.python_version()}
    for name in ['numpy', 'matplotlib', 'nengo']:
        try:
            versions[name] = _metadata.version(name)
        except _metadata.PackageNotFoundError:
            pass
    record = _plain({
        'schema': 'neai.experiment.v1',
        'exported_at': _datetime.datetime.now(_datetime.timezone.utc).isoformat(),
        'experiment': experiment,
        'provenance': {'book': 'Introduction to Neuromorphic Embodied AI', 'repository': repository,
                       'source_commit': commit, 'source_dirty': dirty, 'notebook': notebook,
                       'software_versions': versions,
                       'source_scope': 'Repository revision when available; unsaved notebook edits are not captured. Submit the executed notebook too.'},
        'configuration': configuration, 'protocol': protocol or {},
        'state': state or {}, 'results': results, 'limitations': limitations or []
    })
    if not all(record['experiment'].get(key) for key in ['id', 'title', 'kind']):
        raise ValueError('Experiment id, title, and kind are required')
    destination = _Path('experiment-results') / filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(_json.dumps(record, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print('Saved:', destination)
    return destination
