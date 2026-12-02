"""Verify snapshots and predeclared harness files without reading prompt content."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
REPO = EVAL.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    frozen = EVAL/'frozen-v3'
    manifest = json.loads((frozen/'manifest.json').read_text(encoding='utf-8'))
    if manifest['status'] != 'frozen' or manifest['validation_method'] != 'single_disclosed_editorial_review':
        raise ValueError('Invalid freeze provenance')
    for name, expected in manifest['files_sha256'].items():
        current = (REPO/name).resolve()
        snapshot = (frozen/'files'/name).resolve()
        if not current.is_relative_to(REPO) or not snapshot.is_relative_to(frozen.resolve()):
            raise ValueError('Unsafe manifest path')
        if digest(current)!=expected or digest(snapshot)!=expected:
            raise ValueError('Frozen file changed: '+name)
    harness = json.loads((HERE/'manifest.json').read_text(encoding='utf-8'))
    if harness['frozen_manifest_sha256'] != digest(frozen/'manifest.json'):
        raise ValueError('Freeze manifest differs from harness binding')
    actual_files = {p.name for p in HERE.iterdir() if p.is_file() and p.name!='manifest.json'}
    if actual_files != set(harness['files_sha256']):
        raise ValueError('Harness file inventory changed')
    for name, expected in harness['files_sha256'].items():
        if digest(HERE/name)!=expected:
            raise ValueError('Harness file changed: '+name)
    return dict(frozen_manifest_sha256=digest(frozen/'manifest.json'), harness_manifest_sha256=digest(HERE/'manifest.json'), files_verified=len(manifest['files_sha256']))
