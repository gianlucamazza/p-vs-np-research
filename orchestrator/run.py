"""Execute a bounded dependency DAG and persist the receipt atomically per run."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from graphlib import TopologicalSorter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def execute(job):
    started=time.perf_counter()
    command=[sys.executable if v=="@python" else v for v in job["argv"]]
    env=dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    try:
        run=subprocess.run(command,cwd=ROOT,env=env,timeout=job["timeout_seconds"],
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        code=run.returncode
        output=run.stdout
    except (OSError,subprocess.TimeoutExpired) as err:
        code=-1
        output=str(err).encode()
    row={"id":job["id"],"status":"PASS" if code==0 else "FAIL","exit_code":code,
         "elapsed_s":round(time.perf_counter()-started,4),
         "stdout_sha256":hashlib.sha256(output).hexdigest()}
    if code:
        row["diagnostic"]=output[-3500:].decode(errors="replace")
    return row


def schedule(jobs,workers):
    indexed={j["id"]:j for j in jobs}
    if len(indexed)!=len(jobs) or any(set(j["requires"])-set(indexed) for j in jobs):
        raise ValueError("job identifiers/dependencies invalid")
    TopologicalSorter({k:set(j["requires"]) for k,j in indexed.items()}).prepare()
    pending=set(indexed)
    active={}
    result={}
    with ThreadPoolExecutor(max_workers=workers) as executor:
        while pending or active:
            for key in sorted(pending):
                deps=indexed[key]["requires"]
                if any(result.get(k,{}).get("status") in ("FAIL","BLOCKED") for k in deps):
                    result[key]={"id":key,"status":"BLOCKED","requires":deps}
                    pending.remove(key)
                elif len(active)<workers and all(k in result for k in deps):
                    active[executor.submit(execute,indexed[key])]=key
                    pending.remove(key)
            if active:
                done,_=wait(active,return_when=FIRST_COMPLETED)
                for future in done:
                    key=active.pop(future)
                    result[key]=future.result()
                    print(f"{result[key]['status']:5} {key} {result[key]['elapsed_s']:.2f}s",flush=True)
                    if result[key]["status"]=="FAIL":
                        print(result[key]["diagnostic"],file=sys.stderr,flush=True)
            elif pending:
                if all(not set(indexed[i]["requires"]).issubset(result) for i in pending):
                    raise ValueError("job dependency cycle")
    return [result[k] for k in sorted(result)]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--full",action="store_true",help="include both extended tree censuses")
    parser.add_argument("--workers",type=int,default=3,choices=(1,2,3))
    parser.add_argument("--receipt",type=Path,help="optional new JSON path; default unique .run subdirectory")
    args=parser.parse_args()
    plan=json.loads((ROOT/"orchestrator/jobs.json").read_text())
    jobs=[j for j in plan["jobs"] if args.full or not j.get("extended")]
    receipt={"format":1,"started_utc":utcnow(),"profile":"full" if args.full else "standard",
             "max_parallel_jobs":args.workers,"jobs":schedule(jobs,args.workers),"finished_utc":utcnow()}
    out=args.receipt or ROOT/".run"/(uuid.uuid4().hex+".json")
    out.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents a concurrent run from replacing an existing receipt.
    with out.open("x") as f:
        json.dump(receipt,f,indent=2)
        f.write("\n")
    print(f"receipt {out}")
    return int(any(r["status"]!="PASS" for r in receipt["jobs"]))


if __name__=="__main__":
    raise SystemExit(main())
