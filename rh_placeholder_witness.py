#!/usr/bin/env python3
"""Verify fieldless comparison certificates and their source-reference paths."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from rh_geometry_witness import DECL, git_blob, source_path

MANIFEST = Path(__file__).parent / 'evidence/verification/rh-original-placeholders.json'
P = 'src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/'
LP = 'src/Formalism/LocalToGlobal/GaloisLevelStructure/TiedGal.lean'
CG = 'src/Development/AbelianVarietyTheory/Definitions/NonGaloisDescent/LiftToGlobalDescentData.lean'
LOC = 'src/Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/NTiedLocTiedOfBuilt.lean'


def check(m, read):
    if m['schema_version'] != 1 or m['commit'] != 'dfb571ff830b527224f1af09b00c7cccfc3b7ab3':
        raise ValueError('unexpected source pin')
    sources = {}
    for path, sha in m['sources'].items():
        data = read(source_path(path))
        if git_blob(data) != sha:
            raise ValueError(f'blob mismatch: {path}')
        sources[path] = data.decode().splitlines()

    def require(path, line, fragment, exact=False):
        s = sources[path][line-1].strip()
        if (s != fragment if exact else fragment not in s):
            raise ValueError(f'anchor mismatch: {path}:{line}: {fragment}')

    ends = {'producer': 'archimedean_local_langlands_compatibility_alt',
            'lp_consumer': 'galTied_withLoc_alt', 'cg_consumer': 'nTied_locTied_of_built_alt'}
    for key, steps in m['paths'].items():
        if not steps or steps[0]['declaration'] != m['root']:
            raise ValueError('missing root')
        for i, e in enumerate(steps):
            lines = sources[e['path']]
            a, b = e['declaration_line']-1, e['reference_line']-1
            d = DECL.match(lines[a])
            if not 0 <= a <= b < len(lines) or not d or d[1] != e['declaration']:
                raise ValueError(f'wrong declaration {e}')
            if any(DECL.match(s) for s in lines[a+1:b+1]):
                raise ValueError(f'reference outside declaration {e}')
            require(e['path'], b+1, e['reference'])
            if i+1 < len(steps) and e['reference'].split('.')[-1] != steps[i+1]['declaration'].split('.')[-1]:
                raise ValueError('discontinuous source-reference chain')
        if steps[-1]['reference'].split('.')[-1] != ends[key]:
            raise ValueError('unexpected endpoint')
    if set(m['paths']) != set(ends):
        raise ValueError('incomplete paths')
    require(LP, 17, 'structure LPTiedPlaceholder (D : D7) : Type', True)
    require(LP, 19, 'end Formalism.L2', True)
    require(CG, 10, 'structure NTiedGPlaceholder (D : D7) : Type', True)
    require(CG, 12, 'def NTiedGPlaceholder.liftToGlobalDescentData {D : D7} (_T : NormalizedHeckeDataPlaceholder D) : NTiedGPlaceholder D := ⟨⟩', True)
    for path, line in [(LP,18),(CG,11)]:
        require(path,line,'',True)
    spec = P+'RingSpecNormalisedCharacterEq.lean'
    require(spec,73,'def LpCmpAlt (_hL')
    require(spec,74,'∀ (D : D7) (_T : GlobalTheory.RowTie.WDTie D.nd D.naut), Nonempty (LPTiedPlaceholder D)',True)
    require(spec,76,'CGTrueT hL D T → Nonempty (_root_.GlobalTheory.HeightCounting.NTiedGPlaceholder D)')
    require(spec,78,'pht : PhtCmp',True)
    require(spec,79,'lp : _root_.GlobalTheory.HeightCounting.LpCmpAlt hL',True)
    require(spec,80,'cg : _root_.GlobalTheory.HeightCounting.CgCmpAlt hL',True)
    arch=P+'ArchimedeanLocalLanglandsCompatibility.lean'
    require(arch,14,'intro hLoc hAut hL',True)
    require(arch,16,'{ pht := GlobalTheory.PhtCompare.phtCmp',True)
    require(arch,17,'lp := fun _ _ => ⟨⟨⟩⟩',True)
    require(arch,18,'cg := fun _ _ _ => ⟨⟨⟩⟩ }',True)
    gal=P+'GalTiedWithLoc.lean'
    nt=P+'NTiedLocTiedOfBuilt.lean'
    require(gal,19,'intro hL hLp D\' b fr hfr hpht hstar hexp hsplit hcheb',True)
    require(gal,22,'let lp : LPTiedPlaceholder (withLoc b.L) := ⟨⟩',True)
    require(gal,20,'heckeOpen_withLoc_alt')
    require(gal,34,'b.row.2')
    require(nt,17,"intro hL hcg D' b",True)
    require(nt,18,"exact ⟨⟨⟨⟩⟩, locTied_any D'⟩",True)
    require(LOC,13,'GlobalTheory.LocArith.arithTied')
    require(LOC,14,"D'.ntwbr_ind")
    for path,start,end,discarded in [(arch,15,18,['hLoc','hAut']),(gal,20,38,['hLp']),(nt,18,18,['hcg','b'])]:
        body='\n'.join(sources[path][start-1:end])
        for symbol in discarded:
            if re.search(r'(?<![\w\'])'+re.escape(symbol)+r'(?![\w\'])',body):
                raise ValueError(f'parameter {symbol} occurs in consumer body')
    require(P+'MemberBundlesLargeUnramifiedExponents.lean',61,'member_exists_baseLattice_alt')
    require(P+'FinitenessOfHyp.lean',44,'hL hA.lp hA.cg')
    require(P+'NAllCWithLoc.lean',22,'hL hLp')
    require(P+'NAllCWithLoc.lean',23,'hL hCg')
    return {'commit':m['commit'],'verified_source_blobs':len(sources),
            'source_reference_edges':{k:len(v) for k,v in m['paths'].items()},
            'local_vacuity':{'LpCmpAlt':'proved by unconditional fieldless constructor',
                             'CgCmpAlt':'proved by unconditional fieldless constructor',
                             'producer_hypotheses':'hLoc and hAut absent from body',
                             'consumer_hypotheses':'hLp and hcg absent from corresponding bodies'},
            'nonvacuous_remainder':'PhtCmp and other real data obligations are not refuted',
            'external_dependency_report':m['external_report'],
            'proof_term_graph':'not independently reproduced by this source checker',
            'terminal_theorem_invalidity':'not_established'}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--git',type=Path)
    mode.add_argument('--snapshot',type=Path)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    m=json.loads(MANIFEST.read_text())
    try:
        if a.git:
            def read(p):
                return subprocess.check_output(['git','-C',str(a.git),'show',m['commit']+':'+p])
        else:
            def read(p):
                return (a.snapshot/source_path(p)).read_bytes()
        result=check(m,read)
    except (ValueError,KeyError,IndexError,OSError,subprocess.CalledProcessError) as e:
        ap.error(str(e))
    s=json.dumps(result,indent=2)+'\n'
    if a.output: a.output.write_text(s)
    else: print(s,end='')


if __name__=='__main__':
    main()
