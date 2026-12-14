"""Read-only external validation. No upstream code is imported or executed."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from scan import scan_text

HERE = Path(__file__).resolve().parent / 'validation'
ORIG = 'data/proofnet/proofnet-4.28.jsonl'
LABELS = 'error_taxonomy/proofnet/summary.md'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def metrics(actual, flagged):
    if actual.keys() != flagged.keys() or any(type(v) is not bool for x in (actual, flagged)
                                             for v in x.values()):
        raise ValueError('incomplete binary predictions')
    counts = Counter(('t' if actual[i] == v else 'f') + ('p' if v else 'n')
                     for i, v in flagged.items())
    tp, fp, tn, fn = (counts[k] for k in ('tp', 'fp', 'tn', 'fn'))
    def rate(x, y):
        return x / y if y else None
    return dict(tp=tp, fp=fp, tn=tn, fn=fn, precision=rate(tp, tp+fp),
                recall=rate(tp, tp+fn), specificity=rate(tn, tn+fp),
                fpr=rate(fp, tn+fp), fnr=rate(fn, tp+fn))


def proofnet(folder):
    labels = (folder / LABELS).read_text(encoding='utf8')
    rows = [json.loads(s) for s in (folder / ORIG).read_text(encoding='utf8').splitlines()]
    hits = re.findall(r'^- \*\*(\d+)\*\* \| (\w+) \| provable=(\w+)', labels, re.M)
    ids = {x['index'] for x in rows}
    bad = {int(i): v for i, v, _ in hits}
    if (len(rows) != 367 or ids != set(range(1, 368)) or not bad.keys() <= ids
            or len(hits) != 205 or len(bad) != 205):
        raise ValueError('incomplete ProofNet join')
    actual = {i: i in bad for i in ids}
    results = {}
    for mode in ['whole', 'statement']:
        pred = {}
        for row in rows:
            stmt = row['formal_stmt']
            if mode == 'statement':
                stmt, n = re.subn(r':=\s*by\s+sorry\s*$', '', stmt)
                if n != 1:
                    raise ValueError('unexpected proof suffix')
            pred[row['index']] = any(scan_text(stmt, 'input'))
        results[mode] = metrics(actual, pred)
        results[mode]['flagged'] = sorted(i for i in ids if pred[i])
    # Oracle-assisted comparison, not a prediction on unseen statements.
    fixed = [json.loads(s) for s in
             (folder / 'data/archive/proofnet-verified-4.28.jsonl').read_text().splitlines()]
    if [(r['index'], r['name']) for r in rows] != [(r['index'], r['name']) for r in fixed]:
        raise ValueError('reference pair mismatch')
    def header(s):
        parts = re.split(r':=\s*(?:by|sorry)\b', s, maxsplit=1)
        if len(parts) != 2:
            raise ValueError('no delimiter')
        return parts[0].split()
    changed = {x['index']: header(x['formal_stmt']) != header(y['formal_stmt'])
               for x, y in zip(rows, fixed)}
    results['reference_text_only'] = dict(metrics(actual, changed),
                                          flagged=sorted(i for i in ids if changed[i]))
    return dict(n=len(ids), verdicts=dict(Counter(bad.values())),
                provability=dict(Counter(p for _, _, p in hits)), modes=results)


def rh_headers(root):
    src = root/'src'
    challenge = (src/'Challenge.lean').read_bytes()
    statements = (src/'Statements.lean').read_bytes()
    def headers(data):
        return re.findall(r'^theorem (\w+) : (\w+) :=', data.decode(), re.M)
    expected = headers(challenge)
    observed = headers((src/'Main.lean').read_bytes())
    if len(expected) != 5 or len(observed) != 5 or len(set(expected)) != 5:
        raise ValueError('unexpected RH header structure')
    return dict(definitions_prefix_matches=challenge.startswith(statements) and bool(statements),
                same_headers=observed == expected, roots=dict(observed),
                scope='literal source only; no elaboration')


def inventory(root):
    result = {}
    index = []
    signals = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError('not a regular export')
        if not path.is_file() or '.git' in path.relative_to(root).parts:
            continue
        name = path.relative_to(root).as_posix()
        if not name.endswith(('.lean', 'lean-toolchain', 'lake-manifest.json',
                              'lakefile.toml', 'README.md', ORIG, LABELS, 'proofnet-verified-4.28.jsonl')):
            continue
        data = path.read_bytes()
        result[name] = digest(data)
        if not name.endswith('.lean'):
            continue
        oid = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
        index.append(oid + ' ' + name)
        for item in scan_text(data.decode('utf8'), name):
            signals.setdefault(name, []).append([item['line'], item['column'], item['category']])
    return result, digest('\n'.join(sorted(index)).encode()), signals


def report(root, pin):
    hashes, index, signals = inventory(root)
    if not hashes:
        raise ValueError('empty export')
    count = sum(k.endswith('.lean') for k in hashes)
    if pin.get('source_index') and (index != pin['source_index'] or count != pin['lean_files']):
        raise ValueError('source manifest mismatch')
    return dict(inputs=hashes, scanned=count, source_index=index,
                coverage='all tracked Lean sources' if pin.get('source_index') else 'partial',
                dependency_closure='unknown', semantic_verdict='unknown',
                signals=signals, counts=dict(Counter(row[2] for v in signals.values() for row in v)),
                toolchains={p: (root/p).read_text().strip() for p in hashes
                            if p.endswith('lean-toolchain')})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('targets', nargs='*')
    args = parser.parse_args()
    pins = json.loads((HERE / 'pins.json').read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    for key in args.targets or pins:
        root = args.data / key
        value = report(root, pins[key])
        if key == 'proof':
            value['benchmark'] = proofnet(root)
        if key == 'original':
            value['surface'] = rh_headers(root)
        value['pin'] = pins[key]
        value['scanner_sha256'] = digest(Path(__file__).with_name('scan.py').read_bytes())
        print(key, value['scanned'], value['counts'])
        (args.output / (key+'.json')).write_text(json.dumps(value, sort_keys=True,
                                                            ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    main()
