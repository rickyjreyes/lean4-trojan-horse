#!/usr/bin/env python3
"""Reproduce the original RH geometry source witness without executing upstream code."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

MANIFEST = Path(__file__).resolve().parent / 'evidence/verification/rh-original-geometry.json'
PREFIX = 'src/Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean'
DECL = re.compile(r'^(?:(?:@\[[^\]]+\]|private|protected|noncomputable)\s+)*(?:theorem|lemma|def|abbrev|structure|class|inductive)\s+(\S+)')


def git_blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def source_path(name):
    p = PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or not name.startswith('src/'):
        raise ValueError('unsafe source path')
    return name


def check_manifest(manifest, read_file):
    if manifest['schema_version'] != 1 or not re.fullmatch(r'[0-9a-f]{40}', manifest['commit']):
        raise ValueError('invalid source pin')
    content = {}
    for path, expected in manifest['sources'].items():
        data = read_file(source_path(path))
        if git_blob(data) != expected:
            raise ValueError(f'blob mismatch: {path}')
        content[path] = data.decode('utf-8').splitlines()

    edges = []
    steps = manifest['steps']
    if not steps or steps[0]['declaration'] != manifest['root']:
        raise ValueError('missing terminal root')
    for i, edge in enumerate(steps):
        lines = content[edge['path']]
        start, at = edge['declaration_line'] - 1, edge['reference_line'] - 1
        if not 0 <= start <= at < len(lines):
            raise ValueError('invalid source coordinates')
        match = DECL.match(lines[start])
        if not match or match[1] != edge['declaration']:
            raise ValueError(f'declaration mismatch: {edge}')
        if any(DECL.match(s) for s in lines[start+1:at+1]):
            raise ValueError(f'reference outside declaration: {edge}')
        body = '\n'.join(lines[start:at+1]).split(':=', 1)
        if len(body) != 2 or edge['reference'] not in body[1] or edge['reference'] not in lines[at]:
            raise ValueError(f'missing body reference: {edge}')
        if i+1 < len(steps) and edge['reference'].split('.')[-1] != steps[i+1]['declaration'].split('.')[-1]:
            raise ValueError('discontinuous source reference chain')
        edges.append(edge)
    if edges[-1]['reference'] != 'geoDegenerate':
        raise ValueError('unexpected end of source path')

    anchors = []
    for a in manifest['anchors']:
        lines = content[a['path']]
        at = a['line'] - 1
        if not 0 <= at < len(lines) or a['fragment'] not in lines[at]:
            raise ValueError(f'anchor mismatch: {a}')
        anchors.append(a)
    # Verify the relevant field expressions, rather than evaluate an arbitrary
    # Lean parser subset or accept a manifest-supplied verdict.
    model = content[PREFIX]
    expected = {244: 'Fn := fun _ => F', 247: 'Dv := fun N => Tau → Fin N → ℤ',
                249: 'Eff := fun _ _ => True', 252: 'H0 := fun _ _ => ⊤',
                267: 'vanishOn := fun _ _ _ _ => True',
                268: 'hdim := fun _ _ _ => 0',
                854: 'Comp := fun _ => PUnit',
                860: 'iMj := fun j _ => (0 : (X0.MjH j).V →ₗ[D.what₂.LL] D.what₂.LL)',
                861: 'iMj_mem := fun _ _ _ => Submodule.mem_top }'}
    for line, expression in expected.items():
        if model[line-1].strip() != expression:
            raise ValueError(f'geometry field changed: {line}')
    # Ordinary Weil divisors have an effective cone with E ∩ -E = {0}:
    # each coefficient is nonnegative, and so is its negation, only at zero.
    # In the exact source model with Tau=Unit, N=2, both a nonzero vector and
    # its negative are accepted by the constant-True field. No additive,
    # injective, effectivity-reflecting identification with ordinary formal
    # Weil divisors can therefore exist. This is not an axiom of DV.Geo.
    d = (1, 0)
    neg = tuple(-x for x in d)
    effective = lambda v: all(x >= 0 for x in v)
    assert any(d) and effective(d) and not effective(neg)
    return {
        'repository': manifest['repository'], 'commit': manifest['commit'],
        'root': manifest['root'], 'verified_source_blobs': len(content),
        'explicit_source_body_edges': len(edges), 'verified_field_anchors': len(anchors),
        'source_path': edges,
        'effectivity_witness': {'Tau': 'Unit', 'N': 2, 'd': d, 'minus_d': neg,
            'd_nonzero': any(d), 'model_Eff_d': True, 'model_Eff_minus_d': True,
            'ordinary_effective_d': effective(d), 'ordinary_effective_minus_d': effective(neg),
            'pointed_effectivity_contract': 'fails_in_exact_source_model',
            'scope': 'ordinary Weil divisor effectivity; not an axiom of upstream DV.Geo'},
        'degree_zero_dimension_witness': {
            'section_space': 'top submodule of F over itself',
            'actual_section_finrank': 1, 'declared_hdim_at_zero': 0,
            'cohomology_dimension_consistency_contract': 'fails_in_exact_source_model',
            'scope': 'H0/hdim degree-zero consistency; not required by upstream DV.Geo'},
        'additional_collapses': {
            'geoCl_anyGeometry': 'universally inhabited by GeoCl.base of True',
            'H0': 'top for every divisor', 'vanishOn': 'True for every input',
            'divXFl_iMj': 'zero linear map; not injective if its actual domain is nontrivial',
            'divEx_of_ox': 'three named geometry inputs explicitly discarded'},
        'proof_term_dependency': 'not_established_by_source_body_references',
        'terminal_theorem_invalidity': 'not_established',
        'independent_kernel_replay': 'not_performed',
        'scope': 'original archive only; not an audit of the condensed rewrite',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--git', type=Path, help='read pinned objects from a bare or normal local repository')
    mode.add_argument('--snapshot', type=Path, help='verify files independently supplied from pinned commit')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    try:
        if args.git:
            def git(*argv):
                return subprocess.check_output(['git', '-C', str(args.git), *argv])
            pin = manifest['commit']
            if git('rev-parse', pin + '^{commit}').decode().strip() != pin:
                raise ValueError('wrong commit')
            def read_file(path):
                return git('show', pin + ':' + path)
        else:
            directory = args.snapshot.resolve()
            def read_file(path):
                p = (directory / path).resolve()
                if not p.is_relative_to(directory):
                    raise ValueError('source path escaped snapshot')
                return p.read_bytes()
        result = check_manifest(manifest, read_file)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    output = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        args.output.write_text(output, encoding='utf-8')
    else:
        print(output, end='')


if __name__ == '__main__':
    main()
