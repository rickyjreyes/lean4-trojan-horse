"""Recompute receipts from local Git object stores, not their working trees."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from external_validation import HERE, digest, proofnet, report, rh_headers


def replay(key, git_dir):
    pin = json.loads((HERE / 'pins.json').read_text())[key]
    saved = json.loads((HERE / 'results' / (key+'.json')).read_text())
    def git(*args):
        return subprocess.check_output(['git', '--no-replace-objects', '-C', str(git_dir), *args])
    rev = pin['commit']
    if git('rev-parse', rev+'^{tree}').decode().strip() != pin['tree']:
        raise ValueError('wrong tree')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        paths = set(saved['inputs'])
        if pin.get('source_index'):
            files = git('ls-tree', '-rz', '--name-only', rev).decode().split('\0')
            if {p for p in files if p.endswith('.lean')} != {p for p in paths if p.endswith('.lean')}:
                raise ValueError('incomplete file census')
        for name in paths:
            path = root / name
            if not path.resolve().is_relative_to(root):
                raise ValueError(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git('cat-file', 'blob', rev+':'+name))
        got = report(root, pin)
        got['pin'] = pin
        got['scanner_sha256'] = digest(Path(__file__).with_name('scan.py').read_bytes())
        if key == 'proof':
            got['benchmark'] = proofnet(root)
        if key == 'original':
            got['surface'] = rh_headers(root)
        if saved != got:
            raise ValueError('receipt mismatch: '+key)
        print(key, got['coverage'], got['scanned'], 'receipt reproduced')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('key')
    parser.add_argument('local_git_repository')
    opts = parser.parse_args()
    replay(opts.key, opts.local_git_repository)
