"""Compare the actual graph→CNF→frontier path to combinatorial definitions."""
import argparse
import json
import sys
from itertools import combinations, product, permutations
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from algorithms.graph_cnf import graph_cnf
from algorithms.SAT_frontier import frontier_profile


def control(n, edges, problem, k):
    if problem == "color":
        return any(all(cs[a] != cs[b] for a,b in edges) for cs in product(range(k), repeat=n))
    if problem == "clique":
        return any(all(e in edges for e in combinations(subset,2)) for subset in combinations(range(n),k))
    if n < 3:
        return False
    return any(all(tuple(sorted((seq[i-1],seq[i]))) in edges for i in range(n))
               for seq in permutations(range(n)))


def run():
    rows=[]
    for n in range(5):
        pairs=list(combinations(range(n),2))
        by_problem={k:{"cases":0,"yes":0,"max_frontier":0} for k in ("clique","color","hamilton")}
        for mask in range(1<<len(pairs)):
            edges={e for i,e in enumerate(pairs) if mask & (1<<i)}
            for kind,row in by_problem.items():
                for k in ([0] if kind=="hamilton" else range(n+2)):
                    v, f=graph_cnf(n,edges,kind,k)
                    result=frontier_profile(v,f,list(range(1,v+1)))
                    if result["sat"] != control(n,edges,kind,k):
                        raise RuntimeError((n, mask, kind, k))
                    row["cases"]+=1
                    row["yes"]+=result["sat"]
                    row["max_frontier"]=max(row["max_frontier"], max(result["widths"]))
        rows.append({"vertices":n,"graphs":1<<len(pairs),"checks":by_problem})
    return {"claim":"GRAPH-01","simple_undirected":True,"rows":rows}


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    r=run()
    if args.check and r!=json.loads((ROOT/"benchmarks/graph.json").read_text()):
        raise SystemExit("graph evidence mismatch")
    print(json.dumps(r,indent=2))
