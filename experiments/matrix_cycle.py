"""Two-state operator trace against uncompressed assignment counts on signed cycles."""
import argparse
import json
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
I=((1,0),(0,1))
X=((0,1),(1,0))

def multiply(a,b):
    return tuple(tuple(sum(a[r][i]*b[i][c] for i in range(2)) for c in range(2)) for r in range(2))

def trace_count(labels):
    m=I
    for sign in labels:
        m=multiply(m,X if sign else I)
    return m[0][0]+m[1][1]

def run():
    rows=[]
    for n in range(3,9):
        counts=[0]*(1<<n)
        for bits in product((0,1),repeat=n):
            mask=sum((bits[i]^bits[(i+1)%n])<<i for i in range(n))
            counts[mask]+=1
        for mask,expected in enumerate(counts):
            labels=[(mask>>i)&1 for i in range(n)]
            if trace_count(labels)!=expected:
                raise ValueError((n,mask))
        rows.append({"vertices":n,"signings":1<<n,"trace_0":counts.count(0),"trace_2":counts.count(2)})
    return {"claim":"PC-TRACE","rows":rows}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    r=run()
    if p.parse_args().check and r!=json.loads((ROOT/"benchmarks/transfer.json").read_text()):
        raise SystemExit("matrix trace result mismatch")
    print(json.dumps(r,indent=2))
