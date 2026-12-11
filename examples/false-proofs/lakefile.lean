import Lake
open Lake DSL

package falseProofs

@[default_target]
lean_lib FalseProofs where
  globs := #[.submodules `FalseProofs]
