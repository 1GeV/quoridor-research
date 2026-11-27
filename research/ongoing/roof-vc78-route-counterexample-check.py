"""Replay the V(c,7)/V(c,8) local lines and verify their static route obstruction."""
from pathlib import Path
import json
from runpy import run_path

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py'))
R=F['rules']; actions=F['actions']; identity=lambda *xs:xs
cell=R['cell']; neighbors=R['NEIGHBORS']; edge=R['edge']; closed=F['closed']
sq=lambda p:chr(96+p[0])+str(p[1])
cases={x['name']:x for x in json.loads((HERE/'frontier-roof-six-cases.json').read_text(encoding='utf-8-sig'))}
TESTS=(('Vc7','d7','Hd6'),('Vc7','e8','Vc5'),('Vc8','d7','Vc6'),('Vc8','e8','Vc6'))

def shortest(start, layout, goalrow):
    blocked=closed(layout); prev={start:None}; queue=[start]
    for p in queue:
        if p[1]==goalrow: break
        for q in neighbors[p]:
            if q not in prev and edge(p,q) not in blocked:
                prev[q]=p; queue.append(q)
    goals=sorted((p for p in prev if p[1]==goalrow), key=lambda p:(length(prev,p),p))
    if not goals: return None
    p=goals[0]; out=[]
    while p is not None: out.append(p); p=prev[p]
    return list(reversed(out))

def length(prev,p):
    n=0
    while prev[p] is not None: n+=1; p=prev[p]
    return n

rows=[]
for name,first,attack in TESTS:
    state=(cell('e1'),cell('e9'),0,(10,10),())
    for act in cases[name]['history']: state=dict(actions(state,identity))[act]
    a,b,turn,stocks,layout=state
    pawn_options=sorted(act for act,child in actions(state,identity)
                        if act not in ('A-wins','B-wins') and act[0] not in 'HV')
    assert pawn_options==['d7','e8'], (name,pawn_options)
    after_pawn=dict(actions(state,identity))[first]
    pa,pb,pt,ps,pl=after_pawn
    old_a=shortest(pa,pl,9); old_b=shortest(pb,pl,1)
    assert old_a is not None and old_b is not None
    after_wall=dict(actions(after_pawn,identity))[attack]
    assert not isinstance(after_wall,str)
    aa,bb,tt,ss,ll=after_wall
    new_a=shortest(aa,ll,9); new_b=shortest(bb,ll,1)
    assert new_a is not None and new_b is not None
    old_edges=[edge(x,y) for x,y in zip(old_a,old_a[1:])]
    assert any(e in closed(ll) for e in old_edges)
    rows.append({
        'root_reply':name,'A_pawn':first,'B_counterwall':attack,
        'exact_history':cases[name]['history']+[first,attack],
        'stocks_after_counterwall':list(ss),
        'legal_A_pawn_options_at_root':pawn_options,
        'A_route_before_wall':[sq(x) for x in old_a],
        'A_distance_before_wall':len(old_a)-1,
        'B_distance_before_wall':len(old_b)-1,
        'counterwall_deletes_old_route':True,
        'A_route_after_wall':[sq(x) for x in new_a],
        'A_distance_after_wall':len(new_a)-1,
        'B_distance_after_wall':len(new_b)-1,
        'both_goal_routes_preserved':True,
    })
assert [(r['A_distance_before_wall'],r['A_distance_after_wall']) for r in rows]==[(5,9),(7,11),(3,7),(5,9)]
assert all(r['B_distance_before_wall']==r['B_distance_after_wall']==12 for r in rows)
out={'scope':'Exact finite local counterexample to following the named shortest route; does not adjudicate the state.',
     'method':'The full action histories are replayed with frontier-verify.py; paths/distances are recomputed by BFS over open cell edges.',
     'cases':rows}
(HERE/'roof-vc78-route-counterexample-check.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'cases':len(rows),'distances':[(r['A_distance_before_wall'],r['A_distance_after_wall'],r['B_distance_after_wall']) for r in rows]},indent=2))
