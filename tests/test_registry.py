"""Release-graph mutations and concrete negative controls for the exact Lean target."""
import hashlib
import json
import shutil
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from jsonschema.exceptions import ValidationError

from validators import final_gate, integrity, registry

ROOT = Path(__file__).resolve().parents[1]


class RegistryFixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        for rel in ("proofs/note.md", "counterexamples/a.json", "counterexamples/b.json",
                    "experiments/run.json", "experiments/unrelated.json"):
            self.write(rel, rel)
        self.jwrite("protocols/kernel-bindings.json", {})
        self.jwrite("protocols/millennium-contracts.json", {})
        self.jwrite("reviews/attestations.json", [])
        self.kernel = {"kernel_replay": {"trust_level": 0, "initial_environment": "empty"},
                       "source_sha256": {}, "theorems": {}}
        self.jwrite("formal/verification/results.json", self.kernel)
        self.c = {
            "id": "CL-A", "agent": "A02", "version": "1.0.0", "key": "alpha",
            "statement": "Every input in the declared alphabet has property alpha.",
            "type": "Conjecture", "scope": "restricted", "status": "PROPOSED",
            "definitions": ["DF-A"], "assumptions": [], "dependencies": [],
            "proof": {"summary": "Explicit hypothesis for this mutation fixture.",
                      "artifacts": ["proofs/note.md"]},
            "obligations": ["Prove or falsify the statement."], "counterexamples": [],
            "barriers": {k: "Local statement." for k in
                         ("relativization", "natural_proofs", "algebrization")},
            "experiments": [], "formal": {"status": "none", "declarations": [], "evidence": []},
            "reviews": [], "references": ["REF-CIM"]
        }
        self.book = {"version": "1.0.0", "cycle": "test", "claims": [self.c]}
        self.graph = {"version": "1.0.0", "nodes": [], "edges": []}
        self.node("CL-A", "Conjecture")
        self.node("DF-A", "Definition", artifact="proofs/note.md")
        self.node("REF-CIM", "Reference", url="https://www.claymath.org/millennium/p-vs-np/")
        self.node("PR-A", "Proof", artifact="proofs/note.md")
        self.edge("CL-A", "DEPENDS_ON", "DF-A")

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
        return path

    def jwrite(self, name, value):
        return self.write(name, json.dumps(value))

    def node(self, ident, kind, **kw):
        self.graph["nodes"].append({"id": ident, "type": kind, "label": kw.pop("label", ident), **kw})

    def edge(self, a, rel, b):
        self.graph["edges"].append({"source": a, "relation": rel, "target": b})

    def check(self):
        return registry.validate(self.book, self.graph, self.root)

    def reviewed(self, agent="A07"):
        path = f"reviews/{agent}.md"
        data = self.write(path, f"{agent} independently reviews CL-A and its scope.\n")
        self.c["reviews"].append({"agent": agent, "path": path})
        digest = hashlib.sha256(data.read_bytes()).hexdigest()
        ns = {n["id"]: n for n in self.graph["nodes"]}
        deps = {i:set() for i in ns}
        for e in self.graph["edges"]:
            if e["relation"] in registry.LOGICAL:
                deps[e["source"]].add(e["target"])
        ancestors = registry.walk(deps)[self.c["id"]]
        all_claims = {c["id"]: c for c in self.book["claims"]}
        return {"agent": agent, "path": path, "sha256": digest, "claims": [self.c["id"]],
                "subjects": {self.c["id"]: final_gate.subject_digest(self.c, self.root)},
                "bases": {self.c["id"]: final_gate.basis_digest(ancestors, ns, all_claims, self.root)}}

    def settle(self):
        self.c["status"] = "INDEPENDENTLY_AUDITED"
        self.c["obligations"] = []
        self.edge("CL-A", "VERIFIED_BY", "PR-A")

    def make_kernel(self, name="PvsNP.fixture", axioms=()):
        self.write("formal/lean/PvsNP/Fixture.lean", "namespace PvsNP\ntheorem fixture : True := True.intro\nend PvsNP\n")
        self.kernel["theorems"][name] = list(axioms)
        self.jwrite("formal/verification/results.json", self.kernel)
        self.jwrite("protocols/kernel-bindings.json", {"CL-A": [name]})
        self.c["formal"] = {"status": "kernel", "declarations": [name],
                            "evidence": ["formal/verification/results.json"]}
        self.node("PR-KERNEL", "Proof", artifact="formal/verification/results.json")
        self.edge("CL-A", "VERIFIED_BY", "PR-KERNEL")

    def test_positive_control_and_duplicate_identifier(self):
        self.assertEqual(self.check(), (1, 4, 1))
        other = dict(self.c, key="different", statement="Distinct text")
        self.book["claims"].append(other)
        with self.assertRaisesRegex(ValueError, "duplicate identifiers"):
            self.check()

    def test_duplicate_normalized_statement(self):
        other = deepcopy(self.c)
        other.update(id="CL-B", key="a different key", statement=self.c["statement"].upper())
        self.book["claims"].append(other)
        self.node("CL-B", "Conjecture")
        self.edge("CL-B", "DEPENDS_ON", "DF-A")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()

    def test_missing_node_and_cycle_through_definition(self):
        self.edge("DF-A", "DEPENDS_ON", "DF-GHOST")
        with self.assertRaisesRegex(ValueError, "dangling"):
            self.check()
        self.graph["edges"].pop()
        self.edge("DF-A", "DEPENDS_ON", "CL-A")
        with self.assertRaisesRegex(ValueError, "circular"):
            self.check()

    def test_hidden_transitive_assumption(self):
        self.node("AS-A", "Assumption")
        self.edge("DF-A", "REQUIRES", "AS-A")
        with self.assertRaisesRegex(ValueError, "transitive assumptions"):
            self.check()
        self.c["assumptions"].append("AS-A")
        self.edge("CL-A", "REQUIRES", "AS-A")
        self.check()

    def test_dangling_parent_declaration(self):
        self.c["dependencies"].append("CL-UNKNOWN")
        with self.assertRaisesRegex(ValueError, "dependencies|dependency"):
            self.check()

    def test_invalidation_propagates(self):
        rejected = deepcopy(self.c)
        rejected.update(id="CL-B", key="rejected", statement="Refuted parent",
                        status="COUNTEREXAMPLE_FOUND", counterexamples=["counterexamples/a.json"])
        self.book["claims"].append(rejected)
        self.node("CL-B", "Conjecture")
        self.node("CX-A", "Counterexample", artifact="counterexamples/a.json")
        self.edge("CL-B", "DEPENDS_ON", "DF-A")
        self.edge("CX-A", "INVALIDATES", "CL-B")
        self.c["dependencies"] = ["CL-B"]
        self.edge("CL-A", "DEPENDS_ON", "CL-B")
        with self.assertRaisesRegex(ValueError, "invalidated|rejected"):
            self.check()

    def test_refuted_status_requires_its_own_witness(self):
        self.c.update(status="REJECTED", counterexamples=["counterexamples/a.json"])
        self.node("CX-OTHER", "Counterexample", artifact="counterexamples/b.json")
        self.edge("CX-OTHER", "INVALIDATES", "CL-A")
        with self.assertRaisesRegex(ValueError, "counterexample|refutation"):
            self.check()

    def test_proposed_and_experimental_require_evidence_of_right_kind(self):
        self.c["status"] = "RESOLVED"
        with self.assertRaises(ValidationError):
            self.check()
        self.c.update(status="EXPERIMENTALLY_SUPPORTED", experiments=["experiments/run.json"])
        self.node("EX-OTHER", "Experiment", artifact="experiments/unrelated.json")
        self.edge("CL-A", "VERIFIED_BY", "EX-OTHER")
        with self.assertRaisesRegex(ValueError, "experimental|experiment"):
            self.check()

    def test_retitling_and_source_edits_invalidate_a_review(self):
        self.settle()
        self.jwrite("reviews/attestations.json", [self.reviewed()])
        self.check()
        old = self.c["statement"]
        self.c["statement"] += " for all Turing machines"
        with self.assertRaisesRegex(ValueError, "review"):
            self.check()
        self.c["statement"] = old
        self.write("proofs/note.md", "A different proof after the review.")
        with self.assertRaisesRegex(ValueError, "review"):
            self.check()

    def test_changed_transitive_definition_invalidates_child_review(self):
        self.settle()
        self.write("proofs/leaf.md", "Exact definition version one.")
        self.node("DF-LEAF", "Definition", artifact="proofs/leaf.md")
        self.edge("DF-A", "DEPENDS_ON", "DF-LEAF")
        self.jwrite("reviews/attestations.json", [self.reviewed()])
        self.check()
        self.write("proofs/leaf.md", "Definition with a changed quantifier.")
        with self.assertRaisesRegex(ValueError, "review"):
            self.check()

    def test_no_review_self_review_and_modified_external_report(self):
        self.settle()
        with self.assertRaisesRegex(ValueError, "review"):
            self.check()
        self.jwrite("reviews/attestations.json", [self.reviewed(self.c["agent"])])
        with self.assertRaisesRegex(ValueError, "self-review"):
            self.check()
        self.c["reviews"].clear()
        self.jwrite("reviews/attestations.json", [self.reviewed()])
        self.write("reviews/A07.md", "Replacement review with no supporting investigation.")
        with self.assertRaisesRegex(ValueError, "review"):
            self.check()

    def test_absent_theorem_and_extra_axiom(self):
        self.c.update(status="FORMALLY_VERIFIED", obligations=[])
        self.make_kernel(axioms=("MadeUpAxiom",))
        with self.assertRaisesRegex(ValueError, "axiom|kernel"):
            self.check()
        self.kernel["theorems"] = {}
        self.jwrite("formal/verification/results.json", self.kernel)
        with self.assertRaisesRegex(ValueError, "axiom|kernel"):
            self.check()

    def test_millennium_rejects_key_without_exact_contract(self):
        self.c.update(scope="millennium")
        self.settle()
        self.make_kernel()
        signoffs = [self.reviewed("A07"), self.reviewed("A10")]
        self.jwrite("reviews/attestations.json", signoffs)
        self.jwrite("protocols/millennium-contracts.json", {"CL-A": {"theorem": "PvsNP.fixture"}})
        with self.assertRaisesRegex(ValueError, "exact-goal contract|final acceptance"):
            self.check()

    def test_final_gate_blocks_an_external_lemma_even_with_two_bound_reports(self):
        self.c.update(scope="millennium", dependencies=["EXT-LEMMA"])
        self.settle()
        self.make_kernel()
        signoffs = [self.reviewed("A07"), self.reviewed("A10")]
        self.jwrite("reviews/attestations.json", signoffs)
        self.node("EXT-LEMMA", "Theorem")
        self.edge("CL-A", "DEPENDS_ON", "EXT-LEMMA")
        cid, goal, theorem = "CL-A", "P=NP", "PvsNP.fixture"
        nds = {n["id"]: n for n in self.graph["nodes"]}
        commitment = final_gate.final_commitment(self.c, goal, theorem, {"DF-A","EXT-LEMMA"},
                                                nds, {cid: self.c}, self.root)
        contracts = {cid: {"goal": goal, "theorem": theorem,
                           "reviewed_subject_sha256": {"A07": commitment, "A10": commitment}}}
        with self.assertRaisesRegex(ValueError, "external, conditional or open"):
            final_gate.validate_millennium(self.c, contracts, {"EXT-LEMMA","DF-A"},
                                          nds, {cid: self.c}, self.root)

    def test_millennium_cannot_relabel_an_axiom_using_a_known_identifier(self):
        self.c.update(scope="millennium", dependencies=["AX-PROP"])
        self.settle()
        self.make_kernel()
        self.node("AX-PROP", "Axiom", label="Assume the desired separation")
        self.edge("CL-A", "REQUIRES", "AX-PROP")
        for agent in ("A07", "A10"):
            self.reviewed(agent)
        ns = {n["id"]: n for n in self.graph["nodes"]}
        cs = {"CL-A": self.c}
        deps = {"AX-PROP", "DF-A"}
        theorem = "PvsNP.fixture"
        signed = final_gate.final_commitment(self.c, "P=NP", theorem, deps, ns, cs, self.root)
        contract = {"CL-A": {"goal": "P=NP", "theorem": theorem,
                             "reviewed_subject_sha256": {agent:signed for agent in ("A07", "A10")}}}
        with self.assertRaisesRegex(ValueError, "unapproved foundational premise"):
            final_gate.validate_millennium(self.c, contract, deps, ns, cs, self.root)

    def test_review_digest_is_order_stable_on_object_keys(self):
        digest = final_gate.subject_digest(self.c, self.root)
        self.assertEqual(digest, final_gate.subject_digest(dict(reversed(list(self.c.items()))), self.root))
        self.c["proof"]["summary"] += " New step."
        self.assertNotEqual(digest, final_gate.subject_digest(self.c, self.root))

    def test_model_anchor_rejects_redefinition(self):
        real = (ROOT / final_gate.MODEL_FILE).read_text()
        self.write(final_gate.MODEL_FILE, real.replace("∀ L, InP L ↔ InNP L", "True"))
        with self.assertRaisesRegex(ValueError, "problem definition differs"):
            final_gate.check_model_anchor(self.root)

    @unittest.skipUnless(shutil.which("lake"), "exact-target test needs the pinned Lake toolchain")
    def test_real_kernel_rejects_inclusion_as_either_solution(self):
        for polarity in ("P=NP", "P!=NP"):
            with self.subTest(polarity=polarity):
                with self.assertRaisesRegex(ValueError, "does not prove the exact target"):
                    final_gate.check_goal_type(ROOT, polarity, "PvsNP.p_subset_np")

    def test_unrecognized_lean_names_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid Lean declaration name"):
            final_gate.check_goal_type(self.root, "P=NP", "PvsNP.fake\n#print axioms X")


class IntegrityFixture(unittest.TestCase):
    def test_changed_missing_extra_and_symlink_artefacts(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "reports").mkdir()
            original = root / "research.md"
            original.write_text("audited")
            (root / integrity.MANIFEST).write_text(json.dumps(integrity.inventory(root)))
            self.assertEqual(integrity.check(root), 1)
            original.write_text("edited")
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                integrity.check(root)
            original.unlink()
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                integrity.check(root)
            original.write_text("audited")
            (root / "unexpected").write_text("extra")
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                integrity.check(root)
            (root / "unexpected").unlink()
            (root / "alias").symlink_to(original)
            with self.assertRaisesRegex(ValueError, "not a regular release file"):
                integrity.check(root)


class PublishedRegistryMutations(unittest.TestCase):
    def test_real_records_reject_four_mutations_from_a_valid_snapshot(self):
        book = registry.read("protocols/claims.json")
        graph = registry.read("knowledge-graph/graph.json")
        registry.validate(book, graph)  # Positive control excludes incidental setup failures.

        cyclic = deepcopy(graph)
        edge = next(e for e in graph["edges"] if e["relation"] == "DEPENDS_ON")
        cyclic["edges"].append({"source": edge["target"], "relation": "DEPENDS_ON",
                                "target": edge["source"]})
        with self.assertRaisesRegex(ValueError, "circular"):
            registry.validate(book, cyclic)

        cases = {
            "unreviewed_change": ("PC-PORT2", "review"),
            "fake_kernel_state": ("SAT-05", "kernel|review"),
            "unsupported_final_claim": ("PNP-SEPARATE", "obligations|review|kernel|settled|final"),
        }
        for name, (ident, diagnostic) in cases.items():
            with self.subTest(mutation=name):
                altered = deepcopy(book)
                row = next(c for c in altered["claims"] if c["id"] == ident)
                if name == "unreviewed_change":
                    row["statement"] += " Questa versione afferma anche l'uniformità per ogni linguaggio."
                elif name == "fake_kernel_state":
                    row.update(status="FORMALLY_VERIFIED", obligations=[],
                               formal={"status":"none", "declarations":[], "evidence":[]})
                else:
                    row.update(status="INDEPENDENTLY_AUDITED", reviews=[],
                               obligations=["Manca una dimostrazione del problema aperto."])
                with self.assertRaisesRegex(ValueError, diagnostic):
                    registry.validate(altered, graph)
