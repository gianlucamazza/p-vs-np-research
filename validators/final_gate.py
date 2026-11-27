"""Binding between review subjects, the fixed problem definition and a closed Lean term."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MODEL_FILE = "formal/lean/PvsNP/Machines.lean"
MODEL_END = b"\ndef PolyComputes "
# Includes the concrete machine, the clocks, both class definitions and PEqualsNP.
MODEL_PREFIX_HASH = "44a9df1da26b39d8ebde5ed37b625b34bc19e56e4d8f11c6672b15a0e0c1f15f"
GOALS = {"P=NP": "PvsNP.PEqualsNP", "P!=NP": "¬ PvsNP.PEqualsNP"}
APPROVED_AXIOMS = {"Classical.choice", "propext", "Quot.sound"}
AXIOM_NODES = {"AX-CHOICE": "Classical.choice", "AX-PROP": "propext", "AX-QUOT": "Quot.sound"}
MILLENNIUM_POLARITIES = {"PNP-EQUAL": "P=NP", "PNP-SEPARATE": "P!=NP"}
NAME = re.compile(r"PvsNP(?:\.[A-Za-z][A-Za-z0-9_']*)+")
PRINT_AXIOMS = re.compile(
    r"'ResearchGateExactGoal' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def artifact_hash(root, relative):
    path = root / relative
    require(not Path(relative).is_absolute() and ".." not in Path(relative).parts
            and path.resolve().is_relative_to(root.resolve()) and path.is_file(),
            f"missing or unsafe reviewed artifact: {relative}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def subject_digest(claim, root):
    """Seal the exact mathematical record and its cited local proof/evidence bytes.

    Review filenames are outside this digest so a signoff never recursively signs itself.
    The status describes the release workflow and is checked by the separate transition rules.
    """
    fields = {k: value for k, value in claim.items() if k not in {"reviews", "status"}}
    files = sorted(set(claim["proof"]["artifacts"] + claim["formal"]["evidence"]
                       + claim["counterexamples"] + claim["experiments"]))
    payload = {"format": 1, "fields": fields,
               "evidence_sha256": {p: artifact_hash(root, p) for p in files}}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         allow_nan=False, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def basis_digest(ancestors, nodes, claims, root):
    """Commit to the transitive mathematical basis as represented by the release graph."""
    basis = []
    for ident in sorted(ancestors):
        node = nodes[ident]
        entry = {"node": node}
        if "artifact" in node:
            entry["artifact_sha256"] = artifact_hash(root, node["artifact"])
        if ident in claims:
            entry["claim_subject"] = subject_digest(claims[ident], root)
            entry["status"] = claims[ident]["status"]
        basis.append(entry)
    encoded = json.dumps(basis, sort_keys=True, separators=(",", ":"),
                         allow_nan=False, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def final_commitment(claim, goal, theorem, ancestors, nodes, claims, root):
    inputs = [claim["id"], goal, theorem, subject_digest(claim, root),
              basis_digest(ancestors, nodes, claims, root)]
    return hashlib.sha256(json.dumps(inputs, separators=(",", ":")).encode()).hexdigest()


def check_model_anchor(root):
    data = (root / MODEL_FILE).read_bytes()
    prefix, marker, _ = data.partition(MODEL_END)
    require(marker and hashlib.sha256(prefix).hexdigest() == MODEL_PREFIX_HASH,
            "problem definition differs from the reviewed concrete model")


def check_goal_type(root, polarity, theorem):
    """Lean must construct a closed term of the exact target, then print its own axioms."""
    require(polarity in GOALS, "unknown target polarity")
    require(isinstance(theorem, str) and NAME.fullmatch(theorem), "invalid Lean declaration name")
    check_model_anchor(root)
    source = ("import PvsNP\n"
              f"theorem ResearchGateExactGoal : {GOALS[polarity]} := @{theorem}\n"
              "#print axioms ResearchGateExactGoal\n")
    result = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", "--stdin"],
                            cwd=root / "formal/lean", input=source, text=True, capture_output=True,
                            timeout=180)
    output = result.stdout + result.stderr
    if result.returncode:
        if "type mismatch" in output and theorem in output:
            raise ValueError(f"{theorem} does not prove the exact target {polarity}")
        raise RuntimeError("Lean could not validate target binding: " + output[:1200])
    match = PRINT_AXIOMS.fullmatch(output.strip())
    require(match is not None, "missing or ambiguous axiom report for the exact target")
    axioms = {a.strip() for a in (match[1] or "").split(",") if a.strip()}
    require(axioms <= APPROVED_AXIOMS, "unapproved target axioms: " + repr(sorted(axioms)))
    return sorted(axioms)


def validate_millennium(claim, contracts, ancestors, nodes, claims, root):
    """Call after registry schema, graph, status and signoff validation.

    An absent contract denotes an open target. External references can be cited in
    the bibliography. Using an external unverified proposition as a proof premise
    prevents acceptance until it has a closed, kernel-backed local record.
    """
    cid = claim["id"]
    contract = contracts.get(cid)
    require(isinstance(contract, dict) and set(contract) ==
            {"goal", "theorem", "reviewed_subject_sha256"}, "missing exact-goal contract")
    goal, theorem = contract["goal"], contract["theorem"]
    require(isinstance(goal, str) and goal in GOALS and isinstance(theorem, str)
            and NAME.fullmatch(theorem), "invalid registered target or declaration")
    require(MILLENNIUM_POLARITIES.get(cid, goal) == goal, "polarity contradicts the registered target")
    require(claim["scope"] == "millennium" and claim["status"] == "INDEPENDENTLY_AUDITED"
            and claim["formal"]["status"] == "kernel" and theorem in claim["formal"]["declarations"]
            and not claim["obligations"] and not claim["assumptions"],
            "open or conditional final proof")
    # Polarity and the mathematical record must be reviewed together. Distinct report
    # bytes prevent a single report copied to another path from counting twice.
    signed = contract["reviewed_subject_sha256"]
    reviewers = {r["agent"] for r in claim["reviews"]}
    report_hashes = {artifact_hash(root, r["path"]) for r in claim["reviews"]}
    commitment = final_commitment(claim, goal, theorem, ancestors, nodes, claims, root)
    require(len(reviewers) >= 2 and len(report_hashes) >= 2 and claim["agent"] not in reviewers
            and signed == {agent: commitment for agent in reviewers},
            "final reviews omit the exact polarity, statement or proof artifacts")
    for ident in sorted(ancestors):
        node = nodes[ident]
        if node["type"] == "Axiom":
            require(ident in AXIOM_NODES and AXIOM_NODES[ident] == node["label"],
                    "unapproved foundational premise: " + ident)
        elif node["type"] == "Definition":
            require("artifact" in node, "definition has no local source: " + ident)
            artifact_hash(root, node["artifact"])
        else:
            parent = claims.get(ident)
            require(parent is not None and node["type"] not in
                    {"Reference", "Assumption", "Barrier", "Experiment", "Counterexample"}
                    and parent["formal"]["status"] == "kernel"
                    and parent["status"] in {"INDEPENDENTLY_AUDITED", "FORMALLY_VERIFIED"}
                    and not parent["obligations"] and not parent["assumptions"],
                    "external, conditional or open proof dependency: " + ident)
    # Standalone invocation has the same fresh replay requirement as CI.
    result = subprocess.run([sys.executable, "formal/verification/check.py"], cwd=root,
                            capture_output=True, text=True, timeout=1200)
    require(result.returncode == 0, "fresh formal replay failed: " + result.stderr[-900:])
    return check_goal_type(root, goal, theorem)
