"""Schema and cross-artifact validation. No inference from natural-language text."""
import hashlib
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

if __package__:
    from .final_gate import basis_digest, subject_digest, validate_millennium
else:
    from final_gate import basis_digest, subject_digest, validate_millennium

ROOT=Path(__file__).resolve().parents[1]
SETTLED={"INDEPENDENTLY_AUDITED","FORMALLY_VERIFIED"}
INVALID={"REJECTED","COUNTEREXAMPLE_FOUND"}
OPEN={"PROPOSED","PARTIALLY_PROVEN","UNDER_REVIEW","EXPERIMENTALLY_SUPPORTED"}
LOGICAL={"DEPENDS_ON","REQUIRES"}
ALLOW_AX={"propext","Quot.sound","Classical.choice"}


def read(key,root=ROOT):
    return json.loads((root/key).read_text())


def require(test,message):
    if not test:
        raise ValueError(message)


def file(root,key):
    p=root/key
    require(not Path(key).is_absolute() and ".." not in Path(key).parts and
            all(part not in {".git",".lake",".run",".venv"} for part in Path(key).parts)
            and p.resolve().is_relative_to(root.resolve()) and p.is_file(), "missing or unsafe artifact: "+key)
    return p


def index(rows):
    result={r["id"]:r for r in rows}
    require(len(result)==len(rows),"duplicate identifiers")
    return result


def walk(edges):
    """DFS with explicit recursion stack, producing transitive ancestors per node."""
    memo={}
    visiting=set()
    def collect(node):
        if node in visiting:
            raise ValueError("circular proof dependency at "+node)
        if node not in memo:
            visiting.add(node)
            result=set(edges[node])
            for parent in edges[node]:
                result.update(collect(parent))
            visiting.remove(node)
            memo[node]=result
        return memo[node]
    for node in edges:
        collect(node)
    return memo


def validate(book,graph,root=ROOT):
    for label,data in (("claims",book),("graph",graph)):
        schema=read(f"schemas/{label}.schema.json",root)
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
    claims=index(book["claims"])
    nodes=index(graph["nodes"])
    require(set(claims)<=set(nodes),"claim missing from graph")
    for k in ("key","statement"):
        values={" ".join(c[k].casefold().split()) for c in claims.values()}
        require(len(values)==len(claims),"duplicate semantic tracking key or text")
    for node in nodes.values():
        if "artifact" in node:
            file(root,node["artifact"])
        if node["type"]=="Reference":
            require("url" in node,"reference lacks a source")
    for n in nodes.values():
        require(all(k in nodes and nodes[k]["type"]=="Reference" for k in n.get("reference_ids",[])), "dangling bibliographic reference")
    deps={i:set() for i in nodes}
    requirements={i:set() for i in nodes}
    verified={i:set() for i in nodes}
    invalidated=set()
    witnesses={i:set() for i in nodes}
    for e in graph["edges"]:
        a,b,rel=e["source"],e["target"],e["relation"]
        require(a in nodes and b in nodes and a!=b,"dangling edge or self-reference")
        if rel in LOGICAL:
            deps[a].add(b)
        if rel=="REQUIRES":
            require(nodes[b]["type"] in {"Axiom","Assumption"},"untyped required premise")
            requirements[a].add(b)
        if rel=="VERIFIED_BY":
            require(nodes[b]["type"] in {"Proof","Experiment","Counterexample"} and "artifact" in nodes[b],
                    "invalid verification evidence")
            verified[a].add(nodes[b]["artifact"])
        if rel=="INVALIDATES":
            require(nodes[a]["type"]=="Counterexample" and b in claims and "artifact" in nodes[a],
                    "invalid refutation edge")
            invalidated.add(b)
            witnesses[b].add(nodes[a]["artifact"])
    closure=walk(deps)
    contracts=read("protocols/kernel-bindings.json",root)
    reviews=read("reviews/attestations.json",root)
    kernel=read("formal/verification/results.json",root)
    require(kernel["kernel_replay"]["trust_level"]==0 and kernel["kernel_replay"]["initial_environment"]=="empty",
            "kernel replay trust mismatch")
    for relative,digest in kernel["source_sha256"].items():
        require(hashlib.sha256(file(root,"formal/"+relative).read_bytes()).hexdigest()==digest,
                "stale kernel record: "+relative)
    for i,c in claims.items():
        st=c["status"]
        if "reference_ids" in nodes[i]:
            require(nodes[i]["reference_ids"]==c["references"],f"{i}: bibliography disagrees")
        require(nodes[i]["type"]==c["type"],f"{i}: graph type disagrees")
        for k,t in (("definitions","Definition"),("assumptions","Assumption"),("references","Reference")):
            require(all(x in nodes and nodes[x]["type"]==t for x in c[k]),f"{i}: invalid {k}")
        required=set(c["assumptions"])
        mathematical=set(c["dependencies"]+c["definitions"])
        extra_ax={k for k in requirements[i] if nodes[k]["type"]=="Axiom"}
        require(deps[i]==required|mathematical|extra_ax and requirements[i]==required|extra_ax,
                f"{i}: proof dependency declarations disagree")
        inherited={a for a in closure[i] if nodes[a]["type"]=="Assumption"}
        require(inherited==required,f"{i}: undeclared transitive assumptions")
        require(not (closure[i]&invalidated) or st in INVALID,f"{i}: relies on an invalidated result")
        require(not any(k in claims and claims[k]["status"] in INVALID for k in closure[i]) or st in INVALID,
                f"{i}: rejected parent")
        if st in SETTLED:
            require(all(k not in claims or claims[k]["status"] in SETTLED for k in closure[i]),
                    f"{i}: settled status above an open claim")
        for p in c["counterexamples"]+c["experiments"]+c["proof"]["artifacts"]+c["formal"]["evidence"]:
            file(root,p)
        for r in c["reviews"]:
            require(r["agent"]!=c["agent"],f"{i}: self-review")
            p=file(root,r["path"])
            require(any(entry["agent"]==r["agent"] and entry["path"]==r["path"] and i in entry["claims"]
                        and entry["sha256"]==hashlib.sha256(p.read_bytes()).hexdigest()
                        and entry.get("subjects",{}).get(i)==subject_digest(c,root)
                        and entry.get("bases",{}).get(i)==basis_digest(closure[i],nodes,claims,root) for entry in reviews),
                    f"{i}: review does not bind this claim and artifact")
        allowed_evidence=set(c["experiments"]+c["proof"]["artifacts"]+c["counterexamples"]+c["formal"]["evidence"]+[r["path"] for r in c["reviews"]])
        require(verified[i]<=allowed_evidence,f"{i}: unrelated experiment or proof evidence")
        require(i not in {"PNP-EQUAL","PNP-SEPARATE"} or c["scope"]=="millennium",
                f"{i}: reserved Millennium goal has an invalid scope")
        if st in OPEN:
            require(bool(c["obligations"]),f"{i}: missing open obligation")
        if st in SETTLED:
            require(c["proof"]["artifacts"] and not c["obligations"],f"{i}: unfulfilled proof obligations")
        if st=="INDEPENDENTLY_AUDITED":
            require(c["reviews"] and bool(verified[i]),f"{i}: independent review or evidence missing")
        if st=="EXPERIMENTALLY_SUPPORTED":
            require(c["experiments"] and set(c["experiments"])<=verified[i],f"{i}: no experimental evidence")
        if st=="PARTIALLY_PROVEN":
            require(bool(c["proof"]["artifacts"]),f"{i}: no partial proof")
        if st=="CONDITIONAL":
            require(required and c["proof"]["artifacts"],f"{i}: conditional evidence missing")
        if st in INVALID or i in invalidated:
            require(st in INVALID and i in invalidated and c["counterexamples"] and set(c["counterexamples"])==witnesses[i],f"{i}: counterexample not bound")
        f=c["formal"]
        if st=="FORMALLY_VERIFIED":
            require(f["status"]=="kernel",f"{i}: no exact kernel proof")
        if f["status"]!="none":
            require(f["declarations"] and "formal/verification/results.json" in f["evidence"] and set(f["evidence"])<=verified[i],f"{i}: incomplete formal evidence")
            require(set(contracts.get(i,[]))==set(f["declarations"]),f"{i}: unbound theorem names")
            for theorem in f["declarations"]:
                require(theorem in kernel["theorems"] and set(kernel["theorems"][theorem])<=ALLOW_AX,
                        f"{i}: theorem missing from audited kernel or unapproved axiom")
                sources=list((root/"formal/lean/PvsNP").glob("*.lean"))
                require(any(("theorem "+theorem.split(".")[-1]+" ") in p.read_text() or
                            ("theorem "+theorem.split(".")[-1]+"\n") in p.read_text() for p in sources),
                        f"{i}: declaration missing: {theorem}")
        else:
            require(not f["declarations"] and not f["evidence"],f"{i}: mislabeled formal evidence")
        if c["scope"]=="millennium" and st in SETTLED:
            # A separate evidence contract, checked against the theorem actually printed by Lean,
            # is mandatory to advance this gate. There is no such contract in cycle 001.
            require(f["status"]=="kernel" and st=="INDEPENDENTLY_AUDITED" and
                    len({r["agent"] for r in c["reviews"]})>=2 and not required and
                    i in read("protocols/millennium-contracts.json",root),
                    f"{i}: final acceptance gate closed")
            validate_millennium(c,read("protocols/millennium-contracts.json",root),closure[i],nodes,claims,root)
    require(all(k in claims and claims[k]["formal"]["status"]!="none" for k in contracts),
            "kernel binding has no owner")
    return len(claims),len(nodes),len(graph["edges"])


if __name__=="__main__":
    try:
        sizes=validate(read("protocols/claims.json"),read("knowledge-graph/graph.json"))
        print("claims=%d nodes=%d edges=%d"%sizes)
    except (ValueError,KeyError) as e:
        print(str(e),file=sys.stderr)
        sys.exit(1)
