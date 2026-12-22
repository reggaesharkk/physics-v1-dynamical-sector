import Lean
open Lean Meta Elab Command
run_cmd do
  liftTermElabM do
    let baseName := Name.num (Name.str (Name.str (Name.str (Name.str (Name.str Name.anonymous "_private") "Init") "Data") "Nat") "Basic") 0
    let names := [Name.str (Name.str (Name.str baseName "Nat") "le") "dest", Name.str (Name.str baseName "Nat") "add_le_add_left"]
    for base in names do
      let n := Name.str base "match_1_1"
      let some ci := (← getEnv).find? n | throwError "missing {n}"
      let ok ← isProp ci.type
      logInfo m!"{n} type_is_prop={ok} type={← ppExpr ci.type}"
      unless ok do throwError "not a proposition: {n}"

