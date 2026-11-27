"""Freeze or verify a small, fixed handoff inventory."""
import hashlib
import json
from pathlib import Path

SCHEMA = 1
ARTIFACTS = (
    'README.md',
    'data/inspection.csv',
    'data/plan.json',
    'data/README-fa.md',
    'technical-report-fa.md',
    'chapter-50-summary-fa.md',
    'defense-fa.md',
    'report_lab/core.py',
    'defense_lab/core.py',
    'defense_lab/__main__.py',
    'requirements.txt',
    'runtime-lock.txt',
    'release_lab/core.py',
    'release_lab/__main__.py',
    'outputs/report.json',
    'outputs/preview.png',
)
OUTPUTS = ('outputs/report.json', 'outputs/preview.png')
MANIFEST = 'manifest.json'


def fingerprint(path):
    digest = hashlib.sha256()
    size = 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            digest.update(block)
            size += len(block)
    return {'bytes': size, 'sha256': digest.hexdigest()}


def snapshot(root):
    root = Path(root)
    return {'schema': SCHEMA, 'design': 'synthetic',
            'files': {name: fingerprint(root / name) for name in ARTIFACTS}}


def freeze(root):
    root = Path(root)
    content = json.dumps(snapshot(root), sort_keys=True, indent=2) + '\n'
    with (root / MANIFEST).open('x', encoding='ascii', newline='\n') as stream:
        stream.write(content)


def exact_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate manifest key')
    return result


def read_manifest(root):
    path = Path(root) / MANIFEST
    data = json.loads(path.read_text(encoding='ascii'), object_pairs_hook=exact_keys)
    if (not isinstance(data, dict) or set(data) != {'schema', 'design', 'files'}
            or type(data['schema']) is not int or data['schema'] != SCHEMA
            or data['design'] != 'synthetic' or not isinstance(data['files'], dict)
            or set(data['files']) != set(ARTIFACTS)):
        raise ValueError('Invalid manifest schema or artifact inventory')
    for item in data['files'].values():
        if (not isinstance(item, dict) or set(item) != {'bytes', 'sha256'}
                or type(item['bytes']) is not int or item['bytes'] < 0
                or not isinstance(item['sha256'], str) or len(item['sha256']) != 64
                or any(c not in '0123456789abcdef' for c in item['sha256'])):
            raise ValueError('Invalid manifest fingerprint')
    return data['files']


def compare(expected, paths):
    errors = []
    for name, path in paths.items():
        try:
            actual = fingerprint(path)
        except FileNotFoundError:
            errors.append(f'MISSING {name}')
            continue
        if actual != expected[name]:
            errors.append(f'MISMATCH {name}')
    return errors


def verify(root):
    root = Path(root)
    return compare(read_manifest(root), {name: root / name for name in ARTIFACTS})


def verify_outputs(root, out_dir):
    return compare(read_manifest(root),
                   {name: Path(out_dir) / Path(name).name for name in OUTPUTS})
