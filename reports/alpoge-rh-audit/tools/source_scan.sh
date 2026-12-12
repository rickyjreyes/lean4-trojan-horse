#!/bin/bash
# Source-level trust-boundary scan of riemann-hypothesis-original.
# usage: source_scan.sh <checkout>/src   (Challenge.lean, the post-publication
# comparator harness, is excluded)
set -u
SRC=$1
cnt() { grep -rnE --include=*.lean "$1" "$SRC" | grep -v '/src/Challenge.lean:' | wc -l; }
printf '%-60s %s\n' PATTERN LINES
for p in \
  '^[[:space:]]*(private |protected )?axiom ' '\bsorry\b|\badmit\b|sorryAx' \
  'native_decide|ofReduceBool|ofReduceNat|trustCompiler|Lean\.reduceBool' \
  'implemented_by|@\[extern|@\[export' '^[[:space:]]*(private )?opaque ' \
  'debug\.|skipKernelTC' '^[[:space:]]*(builtin_)?initialize' '@\[csimp' \
  '\bunsafe\b' '\bpartial def' 'addDecl' 'WithoutChecking|addDeclCore' \
  'setEnv|modifyEnv' 'run_cmd|run_elab|run_meta' \
  '^[[:space:]]*(scoped |local )?(elab|macro|syntax|macro_rules|elab_rules)\b' \
  'Kernel\.isDefEq|Kernel\.whnf' 'allowUnsafeReducibility' 'quotPrecheck' 'hygiene' \
  '^import Lean' ; do
  printf '%-60s %s\n' "$p" "$(cnt "$p")"
done
echo
echo "-- every addDecl / modifyEnv / unsafe / partial site:"
grep -rnE --include=*.lean 'addDecl|modifyEnv|\bunsafe\b|\bpartial def' "$SRC" | grep -v '/src/Challenge.lean:' | sed "s|$SRC/||" | cut -c1-220
echo
echo "-- local definitions of the statement's head symbols (should be none):"
grep -rnE --include=*.lean '^(noncomputable )?(def|abbrev|theorem|structure|inductive|class) +(_root_\.)?(RiemannHypothesis|riemannZeta|DirichletCharacter\.LFunction|Complex)\b' "$SRC" | sed "s|$SRC/||"
echo "(end)"
