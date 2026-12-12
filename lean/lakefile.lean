import Lake
open Lake DSL

package «YM2DTorusLinearLSI» where
  moreLeanArgs := #["-DwarningAsError=true"]

@[default_target]
lean_lib «YM2DTorusLinearLSI» where
  roots := #[`YM2DTorusLinearLSI]
