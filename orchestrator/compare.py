"""Replay an independent enumerator, using its saved bytes as the expectation."""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("python","cpp","lean","lake"))
    parser.add_argument("source",type=Path)
    parser.add_argument("expected",type=Path)
    args=parser.parse_args()
    src=(ROOT/args.source).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        cwd=ROOT
        if args.mode=="cpp":
            exe=Path(tmp)/"checker"
            subprocess.run([os.environ.get("CXX","c++"),"-std=c++17","-O2",str(src),"-o",str(exe)],check=True)
            cmd=[str(exe)]
        elif args.mode=="lake":
            cwd=ROOT/"formal/lean"
            cmd=["lake","env","lean",str(src)]
        else:
            cmd=([sys.executable,"-B"] if args.mode=="python" else ["lean"])+[str(src)]
        result=subprocess.run(cmd,cwd=cwd,check=True,stdout=subprocess.PIPE)
        expected=(ROOT/args.expected).read_bytes()
        if result.stdout!=expected:
            raise SystemExit(f"evidence mismatch for {args.source}")
    print(f"matched {args.expected}")


if __name__=="__main__":
    main()
