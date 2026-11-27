"""Verify selected shortest A routes after each V(c,8) first wall cut,
against the complete pawn-only response tree of B (subsequent B walls excluded)."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py')); R=F['rules']; actions=F['actions']; cell=R['cell']; ns=R['NEIGHBORS']; edge=R['edge']; closed=F['closed']; sq=lambda p:chr(96+p[0])+str(p[1]); ident=lambda *xs:xs

def distances(start,layout):
    blocked=closed(layout); d={start:0}; q=deque([start])
    while q:
        p=q.popleft()
        for z in ns[p]:
            if z not in d and edge(p,z) not in blocked:d[z]=d[p]+1;q.append(z)
    return d

def shortest_paths(start,layout,goalrow):
    d=distances(start,layout); best=min(d[p] for p in d if p[1]==goalrow)
    paths=[]
    def walk(p,path):
        if len(path)-1==best:
            if p[1]==goalrow:paths.append(path)
            return
        for z in sorted(ns[p]):
            if edge(p,z) not in closed(layout) and d.get(z)==d[p]+1:walk(z,path+[z])
    walk(start,[start]); return best,paths

def audit(start,path):
    memo={}; stats={'A_nodes':0,'B_nodes':0,'B_pawn_edges':0}
    def visit(state,i):
        if isinstance(state,str):return state=='A-wins',[]
        key=(state,i)
        if key in memo:return memo[key]
        if state[2]==0:
            stats['A_nodes']+=1
            if i+1>=len(path):return False,['route exhausted']
            q=path[i+1]; label='A-wins' if q[1]==9 else sq(q)
            child=dict(actions(state,ident)).get(label)
            if child is None:return False,['illegal A '+label]
            ok,line=visit(child,i+1)
            memo[key]=(ok,[] if ok else [label,*line]);return memo[key]
        stats['B_nodes']+=1
        for label,child in actions(state,ident):
            if label in ('A-wins','B-wins') or label[0] not in 'HV':
                stats['B_pawn_edges']+=1
                ok,line=visit(child,i)
                if not ok:memo[key]=(False,[label,*line]);return memo[key]
        memo[key]=(True,[]);return True,[]
    ok,line=visit(start,0)
    return {'survives_all_B_pawn_only_replies':ok,'counterline':line or None,
            'memoized_states':len(memo),**stats}

cases=json.loads((HERE/'roof-vc8-first-wall-cut-cases.json').read_text(encoding='utf-8-sig'))
results=[]
for case in cases:
    state=(cell('e1'),cell('e9'),0,(10,10),())
    for label in case['history']:
        state=dict(actions(state,ident))[label]; assert not isinstance(state,str)
    assert state[2]==0 and [sq(state[0]),sq(state[1])]==['d6','g4']
    length,paths=shortest_paths(state[0],state[-1],9)
    assert paths and all(len(p)-1==length for p in paths)
    # Choose the unique shortest route when unique; otherwise audit each of the
    # deterministic shortest alternatives until one survives.
    audits=[audit(state,p) for p in paths]
    passing=next((i for i,a in enumerate(audits) if a['survives_all_B_pawn_only_replies']),None)
    chosen=passing if passing is not None else 0
    results.append({'case':case['name'],'history':case['history'],
        'position':[sq(state[0]),sq(state[1]),'AB'[state[2]]],'stocks':list(state[3]),
        'shortest_distance':length,'number_of_shortest_paths':len(paths),
        'tested_shortest_paths':len(audits),'selected_path':[sq(p) for p in paths[chosen]],
        **audits[chosen],
        'scope':'B is restricted to pawn actions after the named first wall; all subsequent B walls are excluded.'})
out={'method':'Exact prefix replay; BFS shortest-path enumeration; universal recursion on all legal B pawn moves, using the full Quoridor pawn generator at every node.', 'results':results}
(HERE/'roof-vc8-first-wall-pawn-audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{k:v for k,v in r.items() if k!='history'} for r in results],indent=2))

