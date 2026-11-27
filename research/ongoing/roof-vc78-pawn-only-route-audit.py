"""Exhaustively audit a fixed shortest A path against every B pawn-only reply."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py'))
R=F['rules']; actions=F['actions']; cell=R['cell']; neighbors=R['NEIGHBORS']; edge=R['edge']; closed=F['closed']; sq=lambda p:chr(96+p[0])+str(p[1]); ident=lambda *xs:xs

def shortest(a,layout):
    blocked=closed(layout); prev={a:None}; q=deque([a])
    while q:
        p=q.popleft()
        if p[1]==9:break
        for z in sorted(neighbors[p]):
            if z not in prev and edge(p,z) not in blocked:prev[z]=p;q.append(z)
    goals=sorted((p for p in prev if p[1]==9),key=lambda p:(length(prev,p),p))
    if not goals:return None
    p=goals[0]; out=[]
    while p is not None:out.append(p);p=prev[p]
    return list(reversed(out))
def length(prev,p):
    n=0
    while prev[p] is not None:n+=1;p=prev[p]
    return n

def audit(start,path):
    memo={}; stats={'A_nodes':0,'B_nodes':0,'B_pawn_edges':0}
    def visit(state,i):
        if isinstance(state,str):return state=='A-wins',[]
        key=(state,i)
        if key in memo:return memo[key]
        a,b,turn,stock,layout=state
        if turn==0:
            stats['A_nodes']+=1
            if i+1>=len(path):return False,['route exhausted']
            target=path[i+1]; label='A-wins' if target[1]==9 else sq(target)
            child=dict(actions(state,ident)).get(label)
            if child is None:return False,['illegal A '+label]
            ok,line=visit(child,i+1)
            memo[key]=(ok,[] if ok else [label,*line]);return memo[key]
        stats['B_nodes']+=1; choices=[]
        for label,child in actions(state,ident):
            if label in ('A-wins','B-wins') or label[0] not in 'HV':
                stats['B_pawn_edges']+=1
                choices.append((label,child))
        for label,child in choices:
            ok,line=visit(child,i)
            if not ok:
                memo[key]=(False,[label,*line]);return memo[key]
        memo[key]=(True,[]);return memo[key]
    ok,line=visit(start,0)
    return {'survives_all_B_pawn_only_replies':ok,'counterline':line or None,
            'memoized_states':len(memo),**stats}

cases=json.loads((HERE/'roof-vc78-va5-g4-cases.json').read_text(encoding='utf-8-sig'))
results=[]
for case in cases:
    state=(cell('e1'),cell('e9'),0,(10,10),())
    for label in case['history']:
        state=dict(actions(state,ident))[label]
        assert not isinstance(state,str)
    assert state[2]==0 and [sq(state[0]),sq(state[1])]==['d7','g4']
    path=shortest(state[0],state[-1]); assert path
    result=audit(state,path)
    results.append({'case':case['name'],'exact_history':case['history'],
                    'position':[sq(state[0]),sq(state[1]),'AB'[state[2]]],
                    'stocks':list(state[3]),'fixed_shortest_path':[sq(p) for p in path],
                    'path_length':len(path)-1,**result,
                    'scope':'B is restricted to pawn actions; this is not a full-rule result.'})
out={'method':'Replay exact prefix; BFS for the prescribed shortest A path; memoized universal recursion over every legal B pawn reply at each B turn, using exact Quoridor pawn legality. Any B wall is excluded by hypothesis.', 'results':results}
(HERE/'roof-vc78-pawn-only-route-audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{k:v for k,v in x.items() if k not in ('exact_history',)} for x in results],indent=2))
