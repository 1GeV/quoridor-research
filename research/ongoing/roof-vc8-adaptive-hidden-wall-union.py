"""Replay a stored pass-closed policy tree and derive the exact wall
placements that project to PASS at each B node. This exposes more hidden
walls than one root-wide envelope when intermediate states collapse the
relevant edge footprint.
"""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py'));R=F['rules'];actions=F['actions'];cell=R['cell'];edge=R['edge'];closed=F['closed'];ident=lambda *xs:xs
E=run_path(str(HERE/'frontier-adaptive-wall-envelope-verify.py'))
EDGES=E['EDGES'];SLOTS=R['SLOTS'];square=lambda p:chr(96+p[0])+str(p[1])
def parse_wall(s):return s[0],ord(s[1])-96,int(s[2:])
def wall_index(w):o,x,y=w;return 16*(y-1)+2*(x-1)+(o=='V')
def name(w):return w[0]+chr(96+w[1])+str(w[2])
def replay(hist):
 s=(cell('e1'),cell('e9'),0,(10,10),())
 for m in hist:s=dict(actions(s,ident))[m]
 return s

cert=json.loads((HERE/'roof-vc8-hidden-wall-pass-certificates.json').read_text(encoding='utf-8-sig'))
reports=[]
for proof in cert['results']:
 rootActual=replay(proof['history']);a,b,t,stocks,layout=rootActual
 rows={}
 for raw,stk,labels,rank,action in proof['rows']:
  st=(cell(raw[0]),cell(raw[1]),'AB'.index(raw[2]),(0,0),tuple(sorted(map(parse_wall,labels),key=wall_index)))
  rows[st]=(rank,action)
 root=(a,b,0,(0,0),layout); assert root in rows
 seen=set();q=deque([root]);hidden_edges=set();hidden_walls=set();visible_walls=set();bwall_nodes=0
 while q:
  st=q.popleft()
  if st in seen:continue
  seen.add(st);a,b,t,stock,L=st;rank,choice=rows[st]
  legal=dict(actions(st,ident))
  if t==0:
   assert choice in legal
   ch=legal[choice]
   if not isinstance(ch,str):q.append(ch)
  else:
   bwall_nodes+=1
   # The stored proof contains all pawn replies and the pass child.
   pawn={k:v for k,v in legal.items() if k in ('A-wins','B-wins') or k[0] not in 'HV'}
   for ch in pawn.values():
    if not isinstance(ch,str):q.append(ch)
   passed=(a,b,0,(0,0),L);assert passed in rows and rows[passed][0]<rank;q.append(passed)
   footprint=E['envelope'](L,a,b,t,rank-1)
   for w in SLOTS:
    if not R['compatible'](w,L):continue
    if EDGES[w].isdisjoint(footprint):
     hidden_walls.add(name(w)); hidden_edges.update(EDGES[w])
    else:visible_walls.add(name(w))
 # root envelope comparison over the max rank, only an aggregate baseline
 rootFoot=E['envelope'](layout,a,b,0,proof['rootRank'])
 avail={name(w) for w in SLOTS if R['compatible'](w,layout)}
 rootHidden={name(w) for w in SLOTS if R['compatible'](w,layout) and EDGES[w].isdisjoint(rootFoot)}
 reports.append({'name':proof['name'],'policyBNodes':bwall_nodes,'reachedCertificateStates':len(seen),
   'rootEnvelopeHiddenTypes':len(rootHidden),'certificateStateAdaptiveHiddenUnion':len(hidden_walls),
   'adaptiveHiddenWallTypes':sorted(hidden_walls),'visibleAtSomeBNode':len(visible_walls),
   'scope':'For each B policy node, compatible placements deleting none of the edges inspected by the remaining-rank envelope project to PASS. This is a union of per-node hidden sets; it does not yet prove every sequence preserves compatibility/path legality under omitted hidden placements.'})
out={'reports':reports,'totalDistinctAdaptiveHiddenWallTypesAcrossCases':sum(r['certificateStateAdaptiveHiddenUnion'] for r in reports)}
(HERE/'roof-vc8-adaptive-hidden-wall-union.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(reports,indent=2))
