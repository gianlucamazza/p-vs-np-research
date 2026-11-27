"""Run and independently replay all proof certificates in the research package."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / "lean"
REPORT = HERE / "results.json"
KERNEL = HERE / "KernelReplay.lean"
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
LEAN_REV = "6caaee842e9495688c1567e78c0e68dbb96942aa"
FORBIDDEN = re.compile(r"\b(?:sorry|admit|sorryAx|axiom|constant|opaque|unsafe|native_decide)\b"
                       r"|debug\.skipKernelTC|addDeclWithoutChecking|trustCompiler")
NAMESPACE = re.compile(r"^namespace ([A-Za-z][\w.]*)\s*$", re.MULTILINE)
THEOREM = re.compile(r"^(?:theorem|lemma) ([A-Za-z][\w']*)\b", re.MULTILINE)
CHECK = re.compile(r"'([^']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])")


def invoke(args, *, input_text=None, must_pass=True):
    result = subprocess.run(args, cwd=PROJECT, input=input_text, text=True,
                            capture_output=True, timeout=900)
    output = (result.stdout + result.stderr).strip()
    if must_pass and (result.returncode or "PANIC" in output):
        raise RuntimeError(f"{' '.join(map(str, args[:6]))} failed:\n{output[:4000]}")
    return result.returncode, output


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_gate(source):
    findings = FORBIDDEN.findall(source)
    if findings:
        raise ValueError(f"unexpected trust/placeholder tokens in proof source: {findings}")


def theorem_inventory():
    sources = sorted((PROJECT / "PvsNP").rglob("*.lean"))
    imports = set(re.findall(r"^import (PvsNP\.[\w.]+)$",
                             (PROJECT / "PvsNP.lean").read_text(), re.MULTILINE))
    expected = {".".join(path.relative_to(PROJECT).with_suffix("").parts) for path in sources}
    if imports != expected:
        raise ValueError(f"root package import coverage differs: {imports ^ expected}")
    roots = []
    source_gate((PROJECT / "PvsNP.lean").read_text())
    for path in sources:
        source = path.read_text()
        source_gate(source)
        namespaces = NAMESPACE.findall(source)
        if len(namespaces) != 1:
            raise ValueError(f"{path.name} needs one explicit outer namespace")
        roots.extend(f"{namespaces[0]}.{name}" for name in THEOREM.findall(source))
    if len(roots) != len(set(roots)) or not roots:
        raise ValueError("empty or ambiguous theorem inventory")
    return sorted(roots), sources


def inspect_axioms(output, roots):
    records = {}
    for match in CHECK.finditer(output):
        name, raw = match.groups()
        if name in records:
            raise ValueError(f"duplicate declaration {name}")
        values = sorted(item.strip() for item in (raw or "").split(",") if item.strip())
        extra = set(values) - ALLOWED
        if extra:
            raise ValueError(f"{name} uses unapproved axioms {sorted(extra)}")
        records[name] = values
    if set(records) != set(roots):
        raise ValueError("missing or extra axiom records")
    return records


def negative_controls():
    cmd = ["lake", "env", "lean", "--stdin"]
    code, output = invoke(cmd, input_text="theorem FailingProof : (0 : Nat) = 1 := by rfl\n",
                          must_pass=False)
    if code == 0 or "tactic 'rfl' failed" not in output:
        raise ValueError(f"unexpected rejection for false arithmetic claim: {output}")

    for name, source, ax in (
        ("Hole", "theorem Hole : False := by sorry\n", "sorryAx"),
        ("Foreign", "axiom Added : False\ntheorem Foreign : False := Added\n", "Added"),
    ):
        try:
            source_gate(source)
        except ValueError:
            pass
        else:
            raise ValueError(f"source gate admitted {name}")
        _, log = invoke(cmd, input_text=source + f"#print axioms {name}\n")
        try:
            inspect_axioms(log, [name])
        except ValueError as exc:
            if f"unapproved axioms ['{ax}']" not in str(exc):
                raise
        else:
            raise ValueError(f"axiom gate admitted {name}")
    return {
        "arithmetic_falsehood": "elaborator rejected 0 = 1 by reflexivity",
        "foreign_axiom": "source audit and transitive axiom audit rejected Added",
        "kernel_falsehood": "raw kernel rejected True.intro : False with declTypeMismatch",
        "placeholder": "source audit and transitive axiom audit rejected sorryAx",
    }


def run():
    _, version = invoke(["lake", "env", "lean", "--version"])
    if "version 4.19.0," not in version or f"commit {LEAN_REV[:12]}" not in version:
        raise ValueError(f"wrong Lean toolchain: {version}")
    _, lake = invoke(["lake", "--version"])
    _, build = invoke(["lake", "build", "PvsNP"])
    if re.search(r"(?im)^warning:", build):
        raise ValueError(f"unexpected build warning: {build[-500:]}")

    manifest = PROJECT / "lake-manifest.json"
    revisions = {}
    for pkg in json.loads(manifest.read_text())["packages"]:
        directory = PROJECT / ".lake" / "packages" / pkg["name"]
        _, rev = invoke(["git", "-C", str(directory), "rev-parse", "HEAD"])
        if rev != pkg["rev"]:
            raise ValueError(f"{pkg['name']}: expected {pkg['rev']}, got {rev}")
        invoke(["git", "-C", str(directory), "diff", "--quiet", "HEAD", "--"])
        revisions[pkg["name"]] = rev

    roots, sources = theorem_inventory()
    query = "import PvsNP\n" + "".join(f"#print axioms {name}\n" for name in roots)
    _, log = invoke(["lake", "env", "lean", "-DwarningAsError=true", "--stdin"], input_text=query)
    axioms = inspect_axioms(log, roots)
    _, replay = invoke(["lake", "env", "lean", "--run", str(KERNEL), *roots])
    match = re.fullmatch(r"kernel replay passed: (\d+) roots, (\d+) declarations\n"
                         r"negative kernel control: declTypeMismatch", replay)
    if not match or int(match[1]) != len(roots):
        raise ValueError(f"unexpected kernel replay: {replay[:500]}")
    sources += [PROJECT / "PvsNP.lean", PROJECT / "lean-toolchain", PROJECT / "lakefile.toml",
                manifest, KERNEL, Path(__file__).resolve()]
    return {
        "format": 1, "lean_revision": LEAN_REV, "lake": lake,
        "package_revisions": revisions,
        "source_sha256": {str(f.relative_to(HERE.parent)): sha(f) for f in sources},
        "theorems": axioms,
        "kernel_replay": {"roots": len(roots), "transitive_declarations": int(match[2]),
                          "trust_level": 0, "initial_environment": "empty"},
        "negative_controls": negative_controls(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="write output after all checks pass")
    args = parser.parse_args()
    actual = run()
    encoded = json.dumps(actual, sort_keys=True, indent=2) + "\n"
    if args.record:
        REPORT.write_text(encoded)
    elif REPORT.read_text() != encoded:
        raise SystemExit("formal evidence differs from committed results.json")
    print("Formal checks passed:", json.dumps(actual["kernel_replay"], sort_keys=True))
    print("All four negative controls rejected.")


if __name__ == "__main__":
    main()
