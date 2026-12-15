"""Run from audit root with Python 3.11+ and both original Git objects available."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
pin = 'dfb571ff830b527224f1af09b00c7cccfc3b7ab3'
published = '40e56bab026552e089d7afcfeff08d2defb9c005'


def replay(root):
    def git(*args):
        return subprocess.check_output(['git', '-C', root, *args], text=True).strip()

    if git('rev-parse', 'HEAD') != pin or git('status', '--porcelain', '--', 'src'):
        raise ValueError('Expected a clean pinned RH source tree')
    change = git('diff', '--name-status', published, pin, '--', 'src')
    if change != 'A\tsrc/Challenge.lean':
        raise ValueError(change)
    with (here/'ledger.tsv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('duplicate contract')
    verdicts = Counter(r['verdict'] for r in rows)
    valid = ['VERIFIED','CONDITIONAL','UNRESOLVED','DISCREPANCY','INVALIDATED']
    if set(verdicts)-set(valid):
        raise ValueError('unknown verdict')
    for r in rows:
        if r['reconstructed'] not in ('yes','no') or (r['verdict']=='VERIFIED' and r['reconstructed']!='yes'):
            raise ValueError(r)
    results = {}
    extracts = subprocess.check_output([sys.executable, here/"statements.py", root, *[r["id"] for r in rows]])
    for name in sorted({r['region'] for r in rows}):
        script = here/(name+'.py')
        result = subprocess.check_output([sys.executable, '-B', script, root], text=True)
        results[name] = result.splitlines()
    return dict(source=pin, published=published, source_delta=change,
                source_spans_sha256=hashlib.sha256(extracts).hexdigest(),
                identified=len(rows), examined=len(rows), adversarially_tested=len(rows),
                independently_reconstructed=sum(r['reconstructed']=='yes' for r in rows),
                verdicts={v:verdicts[v] for v in valid}, tests=results,
                sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in sorted(here.iterdir()) if f.suffix in ('.md','.py','.lean','.tsv')},
                scope='Manual contract counts. Execution checks mathematical models and source anchors only.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    print(json.dumps(replay(Path(sys.argv[1]).resolve()), ensure_ascii=False, indent=2))
