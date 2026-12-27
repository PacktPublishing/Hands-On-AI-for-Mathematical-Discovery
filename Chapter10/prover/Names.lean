import Census.Open

/-! Write the names of all theorems and definitions that Lean knows
here to `.lake/names.txt`, one on each line. -/

open Lean in
run_meta do
  let mut names := #[]
  for (name, _) in (← getEnv).constants.toList do
    unless name.isInternalDetail do
      names := names.push name.toString
  IO.FS.writeFile ".lake/names.txt"
    ("\n".intercalate names.toList)
