"""Enumerate legal A wall first-moves at the exact Va7 exception."""
import json
from pathlib import Path
from runpy import run_path

HERE=Path(__file__).resolve().parent
P=run_path(str(HERE/"80-verify-roof-wall-repair.py"))
V=run_path(str(HERE/"frontier-roof-protected-detour.py"))
F=P["F"]; actions=F["actions"]; identity=P["identity"]
sq=lambda p: chr(96+p[0])+str(p[1])
cases=json.loads((HERE/"frontier-roof-six-cases.json").read_text(encoding="utf-8-sig"))
case=next(c for c in cases if c["name"]=="Va7")
root=V["replay"](case)
rows=[]
for move,child in actions(root,identity):
 if move[0] not in "HV": continue
 a,b,t,stocks,layout=child
 rows.append({"name":move,"initial":case["initial"],"history":[*case["history"],move],
              "position":[sq(a),sq(b),"AB"[t]],"reserves":list(stocks)})
(HERE/"frontier-roof-va7-wall-cases.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"case":"Va7","legalAFirstWalls":len(rows)}))


