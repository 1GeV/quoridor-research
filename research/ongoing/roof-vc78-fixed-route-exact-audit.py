"""Exact adversarial audit of a fixed A pawn route in two V(c,7/8) descendants.
The opponent's complete legal pawn/wall action set is regenerated at every B turn.
A state cap returns UNKNOWN; a refutation is a concrete legal counterline.
"""
from collections import deque
from pathlib import Path
from runpy import run_path
import json

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py'))
R=F['rules']; actions=F['actions']; identity=lambda *xs:xs
cell=R['cell']; neighbors=R['NEIGHBORS']; edge=R['edge']; closed=F['closed']; sq=lambda p:chr(96+p[0])+str(p[1])
TERMS={'A-wins':'A','B-wins':'B'}

def route(state):
    a,b,t,stocks,layout=state; blocked=closed(layout); prev={a:None}; q=deque([a])
    while q:
        p=q.popleft()
        if p[1]==9: break
        for z in sorted(neighbors[p]):
            if z not in prev and edge(p,z) not in blocked:
                prev[z]=p; q.append(z)
    goal=next((p for p in sorted(prev) if p[1]==9),None)
    if goal is None:return None
    out=[]
    while goal is not None:out.append(goal);goal=prev[goal]
    return list(reversed(out))

def solve_fixed_route(start, route_cells, cap=12000):
    memo={}; visited=0
    def rec(state,i):
        nonlocal visited
        if isinstance(state,str): return (state=='A-wins',[] if state=='A-wins' else ['B-wins'])
        key=(state,i)
        if key in memo:return memo[key]
        visited+=1
        if visited>cap: raise RuntimeError('state cap')
        a,b,t,stock,layout=state
        if t==0:
            if i+1>=len(route_cells):
                ans=(False,['A route exhausted without terminal win']); memo[key]=ans; return ans
            target=route_cells[i+1]
            label='A-wins' if target[1]==9 else sq(target)
            choices=dict(actions(state,identity))
            if label not in choices:
                ans=(False,['A route action illegal at '+sq(a)+': '+label]); memo[key]=ans; return ans
            child=choices[label]
            ok,line=rec(child,i+1)
            ans=(ok,([] if ok else [label,*line])); memo[key]=ans; return ans
        # B is adversarial: one legal reply that spoils this fixed route suffices.
        for label,child in actions(state,identity):
            ok,line=rec(child,i)
            if not ok:
                ans=(False,[label,*line]); memo[key]=ans; return ans
        ans=(True,[]); memo[key]=ans; return ans
    try:
        ok,line=rec(start,0)
        return {'status':'fixed-route survives every legal B continuation' if ok else 'concrete B refutation',
                'visited_states':visited,'route':[sq(p) for p in route_cells],
                'counterline':line if not ok else None}
    except RuntimeError:
        return {'status':'unknown (state cap)','visited_states':visited,'route':[sq(p) for p in route_cells]}

cases=json.loads((HERE/'roof-vc78-va5-g4-cases.json').read_text(encoding='utf-8-sig'))
out=[]
for case in cases:
    state=(cell('e1'),cell('e9'),0,(10,10),())
    for action in case['history']:
        state=dict(actions(state,identity))[action]
        if isinstance(state,str):raise AssertionError('terminal before target')
    route_cells=route(state)
    assert route_cells and state[2]==0
    result=solve_fixed_route(state,route_cells)
    result.update({'case':case['name'],'full_history':case['history'],'stocks':list(state[3]),'start':['d7','g4']})
    out.append(result)
(HERE/'roof-vc78-fixed-route-exact-audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
