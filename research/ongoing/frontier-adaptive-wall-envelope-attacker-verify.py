"""Independently replay a mixed visible-wall/pawn certificate."""
from collections import deque
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import json
import sys

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/"frontier-verify.py"))
R=F["rules"]
actions,cell,wall=F["actions"],F["parse_cell"],F["parse_wall"]
closed,reachable,movable=F["closed"],F["goal_component"],F["movable"]
SLOTS,ADJ,EDGES,edge=(R[x] for x in ("SLOTS","NEIGHBORS","EDGES","edge"))
identity=lambda *args:args
target_row=(9,1)
square=lambda p:chr(p[0]+96)+str(p[1])
wall_name=lambda w:w[0]+chr(w[1]+96)+str(w[2])


def robust_wall_rule(known, hidden_slots, w, a, b):
    possible = {h for h in hidden_slots if R["compatible"](h, known)}
    if not R["compatible"](w, possible):
        return None
    blocked = closed(known) | EDGES[w] | set().union(*(EDGES[h] for h in possible))
    component = {}

    def reached(start):
        if start not in component:
            seen, todo = {start}, deque([start])
            while todo:
                p = todo.popleft()
                for q in ADJ[p]:
                    if q not in seen and edge(p,q) not in blocked:
                        seen.add(q)
                        todo.append(q)
            component.update(dict.fromkeys(seen, seen))
        return component[start]

    if all(q in reached(p) for p,q in EDGES[w]):
        return "detours"
    if any(p[1] == 9 for p in reached(a)) and any(p[1] == 1 for p in reached(b)):
        return "common-paths"
    return None


def envelope(layout,a,b,turn,horizon):
    blocked=closed(layout)
    open_edges={p:set(q for q in ADJ[p] if edge(p,q) not in blocked) for p in ADJ}
    pairs={(a,b)}; observed=set()
    for _ in range(horizon):
        following=set(pairs)
        for pair in pairs:
            own,other=pair[turn],pair[1-turn]
            for q in open_edges[own]:
                observed.add(edge(own,q))
                if q!=other:
                    dests=(q,)
                else:
                    dests=tuple(z for z in open_edges[other] if z!=own)
                    observed.update(edge(other,z) for z in open_edges[other])
                for p in dests:
                    if p[1]!=target_row[turn]:
                        following.add((pair[0],p) if turn else (p,pair[1]))
        pairs=following
        turn^=1
    return observed


def verify(result):
    assert result["win"] is True
    initial=tuple(result["initial"])
    assert len(initial)==2 and all(type(x) is int and 0<=x<=10 for x in initial)
    state=((5,1),(5,9),0,initial,())
    for label in result["history"]:
        assert isinstance(state,tuple),"The history continued after goal arrival"
        state=dict(actions(state,identity))[label]
    assert isinstance(state,tuple),"Expected a nonterminal entry"
    a,b,turn,stocks,layout=state
    assert [square(a),square(b),"AB"[turn]]==result["position"]
    assert list(stocks)==result["reserves"]
    attacker,horizon=result["attacker"],result["horizon"]
    assert type(attacker) is int and attacker in (0,1)
    assert type(horizon) is int and 0<horizon<=40
    robust=result.get("robustHiddenLegality",False)
    assert type(robust) is bool

    footprint=envelope(layout,a,b,turn,horizon)
    available={w for w in SLOTS if R["compatible"](w,layout)}
    visible={w for w in available if footprint.intersection(EDGES[w])}
    hidden_slots=available-visible
    hidden=len(hidden_slots)
    assert len(footprint)==result["edges"]
    assert set(map(wall_name,visible))==set(result["visibleWalls"])
    assert len(visible)==result["visible"] and hidden==result["hidden"]

    def sort(ws): return tuple(sorted(ws,key=F["wall_index"]))
    rows={}
    for pa,pb,side,sa,sb,hidden_used,time,extra,choice in result["proof"]:
        parsed=tuple(map(wall,extra))
        assert parsed==sort(set(parsed)) and set(parsed)<=visible
        assert type(sa) is int and type(sb) is int and 0<=sa<=stocks[0] and 0<=sb<=stocks[1]
        assert type(hidden_used) is bool and type(time) is int and 0<time<=horizon
        assert type(side) is int and side in (0,1)
        assert choice is None or type(choice) is str
        key=(cell(pa),cell(pb),side,sa,sb,hidden_used,time,parsed)
        assert key not in rows
        rows[key]=choice

    root=(a,b,turn,stocks[0],stocks[1],False,horizon,())
    todo,seen=deque([root]),{root}
    visible_replies=hidden_passes=pawn_replies=attacker_walls=robust_walls=0

    def push(s):
        if s not in seen:seen.add(s);todo.append(s)

    while todo:
        s=todo.popleft()
        assert s in rows,f"Missing projected state: {s}"
        a,b,turn,sa,sb,hidden_used,time,extra=s
        board=sort((*layout,*extra))
        pawns=(a,b)
        stocks_at_node=(sa,sb)
        spent=(sa-(turn==0),sb-(turn==1))
        raw=list(movable(pawns[turn],pawns[1-turn],closed(board)))
        moves=[("goal" if p[1]==target_row[turn] else square(p),p) for p in raw]
        choice=rows[s]
        if turn==attacker:
            assert choice is not None
            options={label:p for label,p in moves}
            if choice not in options:
                assert stocks_at_node[turn] and (not hidden_used or robust)
                w=wall(choice)
                assert w in visible and R["compatible"](w,board)
                child=sort((*board,w))
                assert a in reachable(child,9) and b in reachable(child,1)
                if hidden_used:
                    assert robust_wall_rule(board,hidden_slots,w,a,b)
                    robust_walls+=1
                options[choice]=w
            assert choice in options,"Illegal attacker action"
            selected=options[choice]
            if choice in {label for label,_ in moves}:
                pawn_replies+=1
                if choice=="goal":
                    assert turn==attacker
                    continue
                na,nb=(selected,b) if turn==0 else (a,selected)
                assert time>1
                push((na,nb,turn^1,sa,sb,hidden_used,time-1,extra))
            else:
                attacker_walls+=1
                assert time>1
                push((a,b,turn^1,*spent,hidden_used,time-1,sort((*extra,selected))))
        else:
            assert choice is None
            has_reply=bool(moves)
            for label,p in moves:
                pawn_replies+=1
                if label=="goal":
                    assert turn!=attacker,"Defender goal cannot be in an A-win certificate"
                    raise AssertionError("Defender has a winning terminal reply")
                assert time>1
                na,nb=(p,b) if turn==0 else (a,p)
                push((na,nb,turn^1,sa,sb,hidden_used,time-1,extra))
            if stocks_at_node[turn]:
                if hidden:
                    hidden_passes+=1;has_reply=True
                    assert time>1
                    push((a,b,turn^1,*spent,True,time-1,extra))
                for w in visible:
                    if not R["compatible"](w,board):continue
                    child=sort((*board,w))
                    if a not in reachable(child,9) or b not in reachable(child,1):continue
                    visible_replies+=1;has_reply=True
                    assert time>1
                    push((a,b,turn^1,*spent,hidden_used,time-1,sort((*extra,w))))
            assert has_reply
    assert seen==rows.keys()
    return {"name":result["name"],"winner":"AB"[attacker],"bound":horizon,
            "rows":len(rows),"attackerVisibleWalls":attacker_walls,"robustAttackerWalls":robust_walls,
            "defenderVisibleWalls":visible_replies,"hiddenPasses":hidden_passes,
            "pawnMoves":pawn_replies,"prefixVerified":True}


def reject_tampering(result):
    for mutate in (
        lambda r:r["proof"].pop(),
        lambda r:r["proof"][0].__setitem__(5,not r["proof"][0][5]),
    ):
        broken=deepcopy(result);mutate(broken)
        try:verify(broken)
        except (AssertionError,KeyError,ValueError):continue
        raise AssertionError("Tampered certificate was accepted")


if __name__=="__main__":
    if sys.flags.optimize:raise RuntimeError("Run without Python optimization")
    payload=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    # The paired generator writes {"results": [...]}; also accept a bare list
    # so archived fixtures remain replayable.
    data=payload.get("results") if isinstance(payload,dict) else payload
    if not isinstance(data,list):
        raise ValueError("Expected a result list or an object containing 'results'")
    if any(not isinstance(r,dict) or "win" not in r or
           (r["win"] is not None and type(r["win"]) is not bool) for r in data):
        raise ValueError("Malformed result row or unknown outcome value")
    certificates=[r for r in data if r["win"] is True]
    checked=[verify(r) for r in certificates]
    if certificates:
        reject_tampering(certificates[0])
    print(json.dumps({"verified":checked,"certificatesFound":len(certificates),
                      "inconclusive":sum(r["win"] is None for r in data),
                      # False rows are solver-bounded non-wins, not independently
                      # checked losing certificates or full-game outcomes.
                      "searchNoWinWithinHorizon":sum(r["win"] is False for r in data),
                      "negativeChecks":2 if certificates else 0},indent=2))
