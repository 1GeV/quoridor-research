"""Search a one-action route repair after the Va7/Hb8 branch."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE=Path(__file__).resolve().parent
P=run_path(str(HERE/"frontier-roof-protected-detour.py"))
A, identity, path=P["actions"],P["literal"],P["protected_path"]
cases=json.loads((HERE/"frontier-roof-six-cases.json").read_text(encoding="utf-8-sig"))
root=P["replay"](next(c for c in cases if c["name"]=="Va7"))
after_c8=dict(A(root,identity))["c8"]
entry=dict(A(after_c8,identity))["Hb8"]
assert entry[:4]==((3,8),(8,4),0,(5,5))
best=[]
for first,child in A(entry,identity):
 if isinstance(child,str):
  print(json.dumps({"win":first}));raise SystemExit
 responses=dict(A(child,identity))
 covered={}
 for reply,s in responses.items():
  if isinstance(s,str):continue
  a,b,t,stock,L=s
  cert=path(a,b,L,stock[1],16)
  if cert:covered[reply]=cert
 best.append((len(covered),first,len(responses),covered))
 if len(covered)==len(responses):
  print(json.dumps({"policyFound":True,"first":first,"responses":covered},indent=2));raise SystemExit
best.sort(reverse=True)
print(json.dumps({"policyFound":False,"entry":"Va7,c8,Hb8","best":[{"first":m,"protected":n,"total":total,"examples":dict(list(w.items())[:3])} for n,m,total,w in best[:12]]},indent=2))

