#!/usr/bin/env python3
"""Render report rows per claim and revision; missing counts remain unknown."""
import argparse
import json
from pathlib import Path


def render(claims, reports):
    rows = ['| Claim | Revision | Files | Lines | Lexical candidates | Confirmed headline defects | Semantic status |',
            '|---|---|---:|---:|---:|---:|---|']
    for claim in claims:
        matching = [r for r in reports if r['claim_id'] == claim['id']]
        name = (claim['id'] + ' ' + claim['topic']).replace('|', r'\|')
        if not matching:
            rows.append(f"| {name} | — | — | — | — | — | Not audited |")
        for r in matching:
            count = sum(r['candidate_counts'].values())
            defects = r.get('confirmed_headline_defects')
            status = r['semantic_audit']
            if r.get('errors'):
                status += '; read errors'
            if r.get('working_tree_status') != '':
                status += '; dirty or unknown checkout'
            rows.append(f"| {name} | {r.get('commit') or 'unpinned'} | {r['files_scanned']} | {r['lines_scanned']} | {count} | {'—' if defects is None else defects} | {status} |")
    return '\n'.join(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('claims', type=Path)
    p.add_argument('reports', type=Path)
    a = p.parse_args()
    claims = json.loads(a.claims.read_text(encoding='utf-8'))
    reports = [json.loads(f.read_text(encoding='utf-8'))
               for f in sorted(a.reports.glob('*.json'))]
    known = {c['id'] for c in claims}
    if any(r['claim_id'] not in known for r in reports):
        p.error('report references an unknown claim')
    print(render(claims, reports))
