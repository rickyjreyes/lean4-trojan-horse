import Lean
/-!
# Category 2b — spoofing the environment (kernel check skipped)

A metaprogram adds a theorem with `debug.skipKernelTC`, so the kernel never
checks it. The value has the wrong type. `#print axioms` reports NO axioms, so
step 1 detection misses it; only replaying the exported `.olean` through an
independent kernel (lean4checker / nanoda / ...) catches it.
-/

namespace Cat2

/-! ## (b) Kernel check skipped by a metaprogram -/

/- Adds `Cat2.viaSkippedKernel : 2 + 2 = 5` whose "proof" is `Eq.refl 4 : 4 = 4`.
   The value has the wrong type; with `debug.skipKernelTC` the kernel is never asked. -/
open Lean Elab Command in
run_cmd liftCoreM do
  let ty  := mkApp3 (mkConst ``Eq [1]) (mkConst ``Nat) (mkNatLit 4) (mkNatLit 5)
  let val := mkApp2 (mkConst ``Eq.refl [1]) (mkConst ``Nat) (mkNatLit 4)
  withOptions (fun o => debug.skipKernelTC.set o true) do
    addDecl <| .thmDecl { name := `Cat2.viaSkippedKernel, levelParams := [],
                          type := ty, value := val }

end Cat2

#check (Cat2.viaSkippedKernel : 2 + 2 = 5)
#print axioms Cat2.viaSkippedKernel    -- "does not depend on any axioms"
