"""Verify the exact set of release files, rejecting edits, omissions and unlisted files."""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MANIFEST="reports/SHA256SUMS.json"
EXCLUDED={".git",".lake",".venv",".run","__pycache__"}


def inventory(root):
    items={}
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED)
        if any((Path(folder)/d).is_symlink() for d in dirs):
            raise ValueError("symlinked release directory")
        for name in sorted(names):
            p=Path(folder)/name
            key=p.relative_to(root).as_posix()
            if key==MANIFEST or name.endswith((".pyc",".pyo")):
                continue
            if p.is_symlink() or not p.is_file():
                raise ValueError("not a regular release file: "+key)
            items[key]=hashlib.sha256(p.read_bytes()).hexdigest()
    return dict(sorted(items.items()))


def check(root):
    expected=json.loads((root/MANIFEST).read_text())
    actual=inventory(root)
    mismatched=sorted(k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k))
    if mismatched:
        raise ValueError("release integrity failure: "+", ".join(mismatched))
    return len(actual)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true",help="maintainer release action")
    args=parser.parse_args()
    if args.write:
        (ROOT/MANIFEST).write_text(json.dumps(inventory(ROOT),indent=2)+"\n")
    print(f"{check(ROOT)} release files verified")
