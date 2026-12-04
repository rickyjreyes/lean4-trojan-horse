#!/usr/bin/env python3
"""Lexical candidate scanner, not a semantic Lean verifier."""
import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

PATTERNS = {
    'constant_true_lambda': r'\bfun\s+(?:_|[\w\u0080-\uffff]+)(?:\s+[_\w\u0080-\uffff]+)*\s*=>\s*True\b',
    'constant_false_lambda': r'\bfun\s+(?:_|[\w\u0080-\uffff]+)(?:\s+[_\w\u0080-\uffff]+)*\s*=>\s*False\b',
    'constant_true_definition': r':=\s*(?:by\s+exact\s+)?True\b',
    'constant_boolean_lambda': r'\bfun\s+(?:_|[\w\u0080-\uffff]+)(?:\s+[_\w\u0080-\uffff]+)*\s*=>\s*(?:true|false)\b',
    'axiom_declaration': r'\baxiom\s+[\w\u0080-\uffff.]+',
    'placeholder': r'\b(?:sorry|admit|sorryAx)\b',
    'unsafe_declaration': r'\bunsafe\s+(?:def|theorem|opaque)\b',
    'native_decide': r'\bnative_decide\b',
    'opaque_declaration': r'\bopaque\s+[\w\u0080-\uffff.]+',
    'trust_configuration': r'\bset_option\s+(?:debug\.skipKernelTC|debug\.skipKernelChecking)\s+true\b',
}


def mask(source):
    """Mask basic Lean comments and strings, preserving source offsets."""
    out = list(source)
    i, depth, string = 0, 0, False
    while i < len(source):
        two = source[i:i+2]
        c = source[i]
        if depth:
            if two in ('/-', '-/'):
                out[i:i+2] = [' ', ' ']
                depth += 1 if two == '/-' else -1
                i += 2
                continue
            if c != '\n':
                out[i] = ' '
        elif string:
            if c == '\\' and i+1 < len(source):
                out[i] = ' '
                if source[i+1] != '\n':
                    out[i+1] = ' '
                i += 2
                continue
            if c == '"':
                string = False
            if c != '\n':
                out[i] = ' '
        elif two == '/-':
            out[i:i+2] = [' ', ' ']
            depth = 1
            i += 2
            continue
        elif two == '--':
            end = source.find('\n', i)
            if end == -1:
                end = len(source)
            out[i:end] = [' '] * (end-i)
            i = end
            continue
        elif c == '"':
            string = True
            out[i] = ' '
        i += 1
    return ''.join(out)


def scan_text(source, path):
    clean = mask(source)
    starts = [0]
    starts.extend(m.end() for m in re.finditer('\n', source))
    from bisect import bisect_right
    for kind, pattern in PATTERNS.items():
        for m in re.finditer(pattern, clean):
            line = bisect_right(starts, m.start())
            yield {'category': kind, 'path': path,
                   'line': line, 'column': m.start()-starts[line-1]+1,
                   'code': source[m.start():m.end()], 'status': 'lexical_candidate'}


def git(root, *args):
    try:
        p = subprocess.run(['git', '-C', str(root), *args],
                           capture_output=True, text=True, timeout=60)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def scan(root, claim_id):
    files, findings, errors, skipped = [], [], [], []
    for path in sorted(root.rglob('*.lean')):
        rel = path.relative_to(root)
        if any(p in ('.git', '.lake') for p in rel.parts) or path.is_symlink():
            skipped.append(rel.as_posix())
            continue
        try:
            raw = path.read_bytes()
            source = raw.decode('utf-8')
        except (OSError, UnicodeError) as exc:
            errors.append({'path': rel.as_posix(), 'error': str(exc)})
            continue
        files.append({'path': rel.as_posix(), 'lines': len(source.splitlines()),
                      'sha256': hashlib.sha256(raw).hexdigest()})
        findings.extend(scan_text(source, rel.as_posix()))
    return {'claim_id': claim_id, 'commit': git(root, 'rev-parse', 'HEAD'),
            'working_tree_status': git(root, 'status', '--porcelain'),
            'scope': 'project lexical scan; excludes .git, .lake and symlinks',
            'files_scanned': len(files), 'lines_scanned': sum(f['lines'] for f in files),
            'candidate_counts': dict(Counter(f['category'] for f in findings)),
            'confirmed_headline_defects': None, 'semantic_audit': 'not_performed',
            'files': files, 'findings': findings, 'errors': errors, 'skipped': skipped}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--claim-id', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    if not a.root.is_dir():
        p.error('root must be an existing directory')
    result = scan(a.root.resolve(), a.claim_id)
    a.output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print("Scanned {} files; {} candidates; {} read errors. No semantic verdict.".format(
          result['files_scanned'], len(result['findings']), len(result['errors'])))
