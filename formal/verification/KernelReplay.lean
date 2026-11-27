import Lean.Replay
import Lean.Util.Path

open Lean

/-- The kernel must also see the parent and siblings of generated declarations. -/
def familyMembers : ConstantInfo → List Name
  | .inductInfo i => i.all ++ i.ctors
  | .recInfo i => i.all
  | .ctorInfo i => [i.induct]
  | _ => []

def collect (env : Environment) (initial : List Name) : IO (Std.HashMap Name ConstantInfo) := do
  let mut pending := initial
  let mut seen : Std.HashMap Name ConstantInfo := {}
  while !pending.isEmpty do
    let n := pending.head!
    pending := pending.tail!
    unless seen.contains n do
      let some ci := env.find? n | throw (IO.userError s!"unresolved declaration {n}")
      if ci.isUnsafe || ci.isPartial then
        throw (IO.userError s!"nonlogical declaration in certificate closure: {n}")
      if let .axiomInfo _ := ci then
        unless [``propext, ``Classical.choice, ``Quot.sound].contains n do
          throw (IO.userError s!"unapproved kernel axiom {n}")
      seen := seen.insert n ci
      pending := ci.getUsedConstantsAsSet.toList ++ familyMembers ci ++ pending
  return seen

/-- This probe supplies the kernel a fully elaborated but ill-typed proof term. -/
def checkNegativeControl (env : Kernel.Environment) : IO Unit := do
  let decl : Declaration := .thmDecl {
    name := `RejectedFixture, levelParams := [], type := mkConst ``False,
    value := mkConst ``True.intro }
  match env.addDeclCore 0 decl none with
  | .error (.declTypeMismatch ..) => IO.println "negative kernel control: declTypeMismatch"
  | .error e => throw (IO.userError (← e.toMessageData {} |>.toString))
  | .ok _ => throw (IO.userError "kernel accepted an ill-typed theorem")

def main (args : List String) : IO Unit := do
  if args.isEmpty then throw (IO.userError "supply theorem names")
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `PvsNP}] {} 0
  let roots := args.map String.toName
  for n in roots do
    unless (env.find? n).any (fun ci => ci matches .thmInfo _) do
      throw (IO.userError s!"expected a theorem declaration {n}")
  let deps ← collect env roots
  let mut groups : Std.HashMap Nat (Std.HashMap Name ConstantInfo) := {}
  for (n, ci) in deps.toList do
    let some idx := env.getModuleIdxFor? n | throw (IO.userError s!"no module for {n}")
    groups := groups.insert idx.toNat ((groups.getD idx.toNat {}).insert n ci)
  let mut checked ← mkEmptyEnvironment 0
  -- The async elaboration name cache is module-local, just as it is during a build.
  for i in [:env.header.moduleNames.size] do
    if let some ds := groups[i]? then
      checked ← Environment.replay ds (Environment.ofKernelEnv checked.toKernelEnv)
  for n in roots do
    unless checked.contains n do throw (IO.userError s!"missing replayed root {n}")
  IO.println s!"kernel replay passed: {roots.length} roots, {deps.size} declarations"
  checkNegativeControl checked.toKernelEnv
