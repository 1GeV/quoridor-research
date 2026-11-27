"""Independently verify six fixed-board pawn-only strategy certificates.
Each full-stock prefix is replayed first; only then are wall actions disabled
for the explicitly restricted pawn-only subgame.
"""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py')); R=F['rules']; actions=F['actions']; cell=R['cell']; ident=lambda *xs:xs

def wall_index(w):
    o,x,y=w; return 16*(y-1)+2*(x-1)+(o=='V')
def parse_wall(s):return s[0],ord(s[1])-96,int(s[2])
def parse_cell(s):return cell(s)
def replay(history):
    s=(cell('e1'),cell('e9'),0,(10,10),())
    for label in history:
        choices=dict(actions(s,ident)); assert label in choices, ('illegal prefix',label)
        s=choices[label]; assert not isinstance(s,str), ('terminal prefix',label)
    return s
def key(raw,stocks,labels):
    assert stocks==[0,0]
    a,b=map(parse_cell,raw[:2]); turn='AB'.index(raw[2])
    layout=tuple(sorted((parse_wall(w) for w in labels),key=wall_index))
    return a,b,turn,(0,0),layout

cert=json.loads((HERE/'roof-vc8-first-wall-pawn-tablebase-certificates.json').read_text(encoding='utf-8-sig'))
manifest={x['name']:x for x in json.loads((HERE/'roof-vc8-first-wall-fixed-states.json').read_text(encoding='utf-8-sig'))}
reports=[]
for item in cert['results']:
    actual=replay(item['history']); spec=manifest[item['name']]
    a,b,t,stock,layout=actual
    labels=[o+chr(96+x)+str(y) for o,x,y in layout]
    assert [chr(96+a[0])+str(a[1]),chr(96+b[0])+str(b[1]),'AB'[t]]==item['position']
    assert list(stock)==item['actual_reserves_after_prefix']==[4,4]
    assert labels==spec['layout'] and t==0
    root=(a,b,t,(0,0),layout)
    proof=item['answer']; assert proof['winner']=='A'
    rows={}
    for raw,stocks,wall_labels,rank,action in proof['rows']:
        s=key(raw,stocks,wall_labels)
        assert s not in rows and type(rank) is int and rank>0
        rows[s]=(rank,action)
    assert root in rows and rows[root][0]==proof['rank']
    queue=deque([root]); seen={root}; edges=0
    while queue:
        s=queue.popleft(); rank,choice=rows[s]; legal=dict(actions(s,ident))
        assert legal
        if s[2]==0:
            assert choice in legal, ('illegal A choice',item['name'],choice)
            legal={choice:legal[choice]}
        else:
            assert choice is None
        edges+=len(legal)
        for label,ch in legal.items():
            if isinstance(ch,str):
                assert ch=='A-wins', ('opponent goal',item['name'],label,ch)
            else:
                assert ch in rows and rows[ch][0]<rank, ('missing/decreasing rank',item['name'],label)
                if ch not in seen:seen.add(ch);queue.append(ch)
    assert seen==rows.keys(), ('unreachable extra rows',item['name'])
    reports.append({'name':item['name'],'verified_full_stock_prefix':True,
        'restricted_subgame':'both players pawn moves only; fixed walls',
        'winner':'A','half_turn_bound':rows[root][0],
        'positions':len(rows),'checked_edges':edges})
out={'reports':reports,'warning':'These certificates do not cover any further wall placement. In the actual position both players still have four walls.'}
(HERE/'roof-vc8-first-wall-pawn-tablebase-verification.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
