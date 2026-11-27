"""Verify pass-closed pawn policies and independently derive their hidden-wall sets."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-verify.py')); R=F['rules']; actions=F['actions']; cell=R['cell']; ident=lambda *xs:xs
E=run_path(str(HERE/'frontier-adaptive-wall-envelope-verify.py'))

def parse_wall(s):return s[0],ord(s[1])-96,int(s[2])
def wall_index(w):o,x,y=w;return 16*(y-1)+2*(x-1)+(o=='V')
def square(p):return chr(96+p[0])+str(p[1])
def wall_name(w):return w[0]+chr(96+w[1])+str(w[2])
def replay(history):
    s=(cell('e1'),cell('e9'),0,(10,10),())
    for label in history:
        choices=dict(actions(s,ident));assert label in choices,('illegal prefix',label)
        s=choices[label];assert not isinstance(s,str),('terminal prefix',label)
    return s

def cert_key(raw,stock,labels):
    assert stock==[0,0]
    layout=tuple(sorted((parse_wall(w) for w in labels),key=wall_index))
    return cell(raw[0]),cell(raw[1]),'AB'.index(raw[2]),(0,0),layout

cert=json.loads((HERE/'roof-vc8-hidden-wall-pass-certificates.json').read_text(encoding='utf-8-sig'))
reports=[]
for proof in cert['results']:
    actual=replay(proof['history']);root_a,root_b,root_turn,root_stocks,root_layout=actual
    assert [square(root_a),square(root_b),'AB'[root_turn]]==proof['position']
    assert list(root_stocks)==proof['actualReservesAfterPrefix']==[4,4]
    labels=[wall_name(w) for w in root_layout]
    assert labels==proof['fixedLayout'] and root_turn==0
    root=(root_a,root_b,0,(0,0),root_layout)
    rows={}
    for raw,stock,wall_labels,rank,action in proof['rows']:
        key=cert_key(raw,stock,wall_labels)
        assert key not in rows and type(rank) is int and rank>0
        rows[key]=(rank,action)
    assert root in rows and rows[root][0]==proof['rootRank']
    queue=deque([root]);seen={root};pawn_edges=0;pass_edges=0
    while queue:
        state=queue.popleft();rank,choice=rows[state];a,b,t,stock,board=state
        legal=dict(actions(state,ident))
        assert legal
        if t==0:
            assert choice in legal,('illegal A choice',proof['name'],choice)
            moves={choice:legal[choice]}
        else:
            assert choice is None
            moves={k:v for k,v in legal.items() if k in ('A-wins','B-wins') or k[0] not in 'HV'}
            pawn_edges+=len(moves)
            moves['PASS']=(a,b,0,stock,board)
            pass_edges+=1
        for label,child in moves.items():
            if isinstance(child,str):
                assert child=='A-wins',('B terminal',proof['name'],label)
            else:
                assert child in rows and rows[child][0]<rank,('missing/pass rank',proof['name'],label)
                if child not in seen:seen.add(child);queue.append(child)
    assert seen==rows.keys()
    # Independent coordinate-level envelope contains all move-inspected edges
    # up to the proven rank bound, including jump-priority queries and stays.
    footprint=E['envelope'](root_layout,root_a,root_b,root_turn,proof['rootRank'])
    available=[w for w in R['SLOTS'] if R['compatible'](w,root_layout)]
    visible=[w for w in available if E['EDGES'][w] & footprint]
    hidden=[w for w in available if not (E['EDGES'][w] & footprint)]
    assert len(hidden)+len(visible)==len(available)
    reports.append({'name':proof['name'],'verified_full_stock_prefix':True,
        'root_rank_bound':proof['rootRank'],'pass_policy_positions':len(rows),
        'checked_pawn_edges':pawn_edges,'checked_pass_edges':pass_edges,
        'pawn_edge_footprint':len(footprint),'compatible_wall_slots':len(available),
        'visible_wall_slots':len(visible),'hidden_wall_slots':len(hidden),
        'hidden_wall_types':[wall_name(w) for w in hidden],
        'scope':'A wins if every future B wall is hidden relative to this N-ply envelope; visible walls remain uncovered.'})
out={'reports':reports,'totals':{'positions':sum(x['pass_policy_positions'] for x in reports),
    'pawnEdges':sum(x['checked_pawn_edges'] for x in reports),'passEdges':sum(x['checked_pass_edges'] for x in reports),
    'hiddenWallSlotsAcrossCases':sum(x['hidden_wall_slots'] for x in reports)},
    'warning':'This is not a full-stock win certificate; an actual B wall that touches the footprint must be handled by another branch.'}
(HERE/'roof-vc8-hidden-wall-pass-verification.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
