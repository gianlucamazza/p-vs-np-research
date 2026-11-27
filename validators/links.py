"""Check relative Markdown file destinations in the source tree."""
import re
from pathlib import Path
from urllib.parse import unquote,urlsplit
from integrity import ROOT, inventory

fail=[]
checked=0
for rel in inventory(ROOT):
    if not rel.endswith(".md"):
        continue
    p=ROOT/rel
    fenced=False
    for number,line in enumerate(p.read_text().splitlines(),1):
        if line.lstrip().startswith(("```","~~~")):
            fenced=not fenced
            continue
        if fenced:
            continue
        for target in re.findall(r"\]\(([^\s)]+)\)",line):
            u=urlsplit(target.strip("<>"))
            if u.scheme or not u.path:
                continue
            checked+=1
            path=(p.parent/unquote(u.path)).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                fail.append(f"{rel} line {number}: {target}")
if fail:
    raise SystemExit("\n".join(fail))
print(f"{checked} local Markdown links resolve")
