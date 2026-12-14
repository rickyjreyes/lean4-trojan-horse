"""Bind three mathematical certificates to the original, not corrected, ProofNet input."""
import hashlib
import json
from pathlib import Path
import sys

DIGEST = '27a9919264946ae15c2276ca2b1930fd58e514c92e6031ef9cbc15760d185f4e'
NAMES = {29: 'Dummit_Foote_exercise_1_1_5', 320: 'Pugh_exercise_2_32a',
         353: 'Rudin_exercise_4_15'}


def proposition(row):
    # Only these frozen simple signatures. Not a general Lean parser.
    prefix = 'theorem ' + NAMES[row['index']] + ' '
    s = row['formal_stmt']
    suffix = ' := by\n  sorry'
    if row['helper'] or not s.startswith(prefix) or not s.endswith(suffix):
        raise ValueError('unsupported declaration')
    args, body = s[len(prefix):-len(suffix)].rsplit(' :', 1)
    return f"def original{row['index']} : Prop := ∀ {args}, {body.strip()}"


def render(data):
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('not the pinned original JSONL')
    rows = [json.loads(line) for line in data.splitlines()]
    if [r['index'] for r in rows] != list(range(1, 368)):
        raise ValueError('unexpected census')
    return 'import Mathlib\n\n' + '\n\n'.join(proposition(rows[i-1]) for i in NAMES) + '\n\n'


if __name__ == '__main__':
    print(render(Path(sys.argv[1]).read_bytes()), end='')
    print(Path('validation/ProofNetBodies.lean.inc').read_text(), end='')
