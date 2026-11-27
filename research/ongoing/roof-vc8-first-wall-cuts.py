"""Enumerate legal first B wall replies that cut A's V(c,8) repaired route."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py')); R=F['rules']; actions=F['actions']; cell=R['cell']; ns=R['NEIGHBORS']; edge=R['edge']; closed=F['closed']; sq=lambda p:chr(96+p[0])+str(p[1]); ident=lambda *x:x

def distances(start,layout,goalrow):
    d={start:0}; q=deque([start]); blocked=closed(layout)
    while q:
        p=q.popleft()
        for z in ns[p]:
            if z not in d and edge(p,z) not in blocked:d[z]=d[p]+1;q.append(z)
    return min((d[p] for p in d if p[1]==goalrow),default=99)
def shortest(start,layout,goalrow):
    blocked=closed(layout); prev={start:None}; q=deque([start])
    while q:
        p=q.popleft()
        if p[1]==goalrow:break
        for z in sorted(ns[p]):
            if z not in prev and edge(p,z) not in blocked:prev[z]=p;q.append(z)
    goals=sorted((p for p in prev if p[1]==goalrow),key=lambda p:(pathlen(prev,p),p))
    p=goals[0]; out=[]
    while p is not None:out.append(p);p=prev[p]
    return list(reversed(out))
def pathlen(prev,p):
    n=0
    while prev[p] is not None:n+=1;p=prev[p]
    return n

case=next(x for x in json.loads((HERE/'roof-vc78-va5-g4-cases.json').read_text(encoding='utf-8-sig')) if x['name'].startswith('Vc8'))
s=(cell('e1'),cell('e9'),0,(10,10),())
for label in case['history']:s=dict(actions(s,ident))[label]
assert [sq(s[0]),sq(s[1]),'AB'[s[2]]]==['d7','g4','A']
route=shortest(s[0],s[-1],9); assert [sq(p) for p in route]==['d7','d6','d5','c5','c6','c7','c8','c9']
after_a=dict(actions(s,ident))['d6']; assert after_a[2]==1
base=closed(after_a[-1]); all_walls=[]; cuts=[]
for label,ch in actions(after_a,ident):
    if label[0] not in 'HV':continue
    all_walls.append(label); newly=closed(ch[-1])-base
    hit=[i for i,(u,v) in enumerate(zip(route,route[1:])) if i>=1 and edge(u,v) in newly]
    if hit:
        i=hit[0]; cuts.append({'wall':label,'first_cut_route_edge':[sq(route[i]),sq(route[i+1])],
            'A_distance_after_wall':distances(ch[0],ch[-1],9),
            'B_distance_after_wall':distances(ch[1],ch[-1],1),
            'stocks_after_wall':list(ch[3])})
assert len(all_walls)==91
assert {x['wall'] for x in cuts}=={'Hc5','Hd5','Vc4','Hb7','Hc7','Hb8'}
assert all(x['A_distance_after_wall']<=10 and x['B_distance_after_wall']>=15 for x in cuts)
out={'prefix':case['history'],'A_first_step':'d6','prescribed_shortest_route':[sq(p) for p in route],
     'legal_B_wall_replies':len(all_walls),'route_cutting_wall_replies':cuts,
     'quantifier':'Exhausts all legal B wall replies after A:d6 in this exact state; does not cover B pawn replies or later adaptive play.'}
(HERE/'roof-vc8-first-wall-cuts.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
