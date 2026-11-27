"""Check a two-phase roof strategy, including legal countercuts and protected detours."""
from collections import Counter, deque
from functools import cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
actions, parse, parse_wall = F["actions"], F["parse_cell"], F["parse_wall"]
closed, goal_component, wall_layouts = F["closed"], F["goal_component"], F["wall_layouts"]
ADJ, EDGES, edge, movable = (R[k] for k in ("NEIGHBORS", "EDGES", "edge", "movable"))
literal = lambda *args: args
sq = lambda p: chr(96 + p[0]) + str(p[1])
wall_name = lambda w: w[0] + sq(w[1:])


def dist(blocked, starts):
    d = dict.fromkeys(starts, 0)
    queue = list(starts)
    for p in queue:
        for q in ADJ[p]:
            if q not in d and edge(p, q) not in blocked:
                d[q] = d[p] + 1
                queue.append(q)
    return d


@cache
def protected_hops(layout):
    blocked = closed(layout)
    # If W already exists, a wall compatible with a future superset
    # of W must also be in this (possibly larger) template list.
    relevant = {}
    for w, after in wall_layouts(layout):
        for e in EDGES[w]:
            relevant.setdefault(e, []).append(after)
    return {p: tuple(q for q in sorted(ADJ[p])
                     if edge(p,q) not in blocked
                     and all(p not in goal_component(after, 9)
                             for after in relevant.get(edge(p,q), ())))
            for p in ADJ}


def protected_path(a, b, layout, defender_stock, cap):
    blocked = closed(layout)
    d = dist(blocked, (b,))
    goal_distance = min((d.get(p, 82) for p in ADJ if p[1] == 1), default=82)
    cap = min(cap, goal_distance)
    if cap < 1:
        return None
    # At the i-th step B has used at most i ordinary actions. This
    # excludes contact at both turns and thus prevents a first jump.
    before = protected_hops(layout) if defender_stock else {
        p: tuple(q for q in sorted(ADJ[p]) if edge(p,q) not in blocked) for p in ADJ}
    todo = deque([(a,)])
    best = {a: 0}
    while todo:
        path = todo.popleft()
        p, i = path[-1], len(path) - 1
        if i >= cap or d.get(p, 82) <= i + 1:
            continue
        for q in before[p]:
            if q[1] == 9:
                return [sq(p) for p in (*path, q)]
            if best.get(q, 82) <= i + 1:
                continue
            best[q] = i + 1
            todo.append((*path, q))
    return None


def adjudicate(start, max_plies=11):
    a,b,t,stocks,layout = start
    assert t == 0
    blocked = closed(layout)
    first = {q for q in movable(a, b, blocked)
             if q in ADJ[a] and q != b and edge(a,q) not in blocked}
    best = None
    for entry in sorted(first):
        if entry[1] == 9:
            return {"first":sq(entry), "bound":1, "cuts":{}}
        direct = sorted(q for q in ADJ[entry]
                        if q != b and q[1] == 9 and edge(entry,q) not in blocked)
        if not direct:
            continue
        defender_moves = set(movable(b, entry, blocked))
        if any(p[1] == 1 for p in defender_moves):
            continue
        # Defender pawn moves do not close edges. A may use any
        # unoccupied direct finish in response (not necessarily chosen below).
        if any(not (set(direct) - {p}) for p in defender_moves):
            continue
        for fin in direct:
            cuts = {}
            verified = True
            for w, child in wall_layouts(layout) if stocks[1] else ():
                if edge(entry,fin) not in EDGES[w]:
                    continue
                if entry not in goal_component(child,9) or b not in goal_component(child,1):
                    continue
                path = protected_path(entry,b,child,stocks[1]-1,(max_plies-1)//2)
                if not path:
                    verified = False
                    break
                cuts[wall_name(w)] = path
            if not verified:
                continue
            bound = max([3, *(2*len(path)-1 for path in cuts.values())])
            witness = {"first":sq(entry),"finish":sq(fin),"bound":bound,"cuts":cuts}
            if best is None or bound < best["bound"]:
                best = witness
    return best


def replay(case):
    start = (5,1),(5,9),0,tuple(case["initial"]),()
    for move in case["history"]:
        start = dict(actions(start,literal))[move]
    a,b,t,stocks,_ = start
    assert [sq(a),sq(b),"AB"[t]] == case["position"] and list(stocks) == case["reserves"]
    return start


def verify_witness(start, witness):
    """Independently replay the witness and every immediate defender reply."""
    first = witness["first"]
    child = dict(actions(start,literal))[first]
    if isinstance(child,str):
        assert child == "A-wins" and witness["bound"] == 1
        return
    selected = start[0]
    entry = parse(first)
    assert entry in ADJ[selected] and edge(selected,entry) not in closed(start[-1])
    fin = parse(witness["finish"])
    assert fin in ADJ[entry] and fin[1] == 9 and edge(entry,fin) not in closed(start[-1])
    seen = set()
    for reply,state in actions(child,literal):
        assert not isinstance(state,str), "B can finish"
        a,b,turn,stock,layout = state
        blocked = closed(layout)
        if edge(a,fin) not in blocked and b != fin:
            assert fin in set(movable(a,b,blocked))
            continue
        if reply[0] not in "HV":
            assert any(q[1] == 9 for q in movable(a,b,blocked))
            continue
        # Verify the saved path one edge at a time, not by calling the search.
        seen.add(reply)
        path = list(map(parse,witness["cuts"][reply]))
        assert path[0] == a and path[-1][1] == 9 and 2*len(path)-1 <= witness["bound"]
        d = dist(blocked,(b,))
        assert all(d.get(p,82) >= len(path)-1 for p in ADJ if p[1] == 1)
        for i,(u,v) in enumerate(zip(path,path[1:])):
            e = edge(u,v)
            assert v in ADJ[u] and e not in blocked and u[1] < 9 and d.get(u,82) > i+1
            if stock[1]:
                for w,after in wall_layouts(layout):
                    if e in EDGES[w]:
                        assert u not in goal_component(after,9)
    assert seen == set(witness["cuts"])


def main(source):
    cases = json.loads(Path(source).read_text(encoding="utf-8-sig"))
    # Rebuild the entire predecessor's legal reply set, not a sampled list.
    history = cases[0]["history"][:-1]
    assert all(case["history"] == [*history,case["name"]] and case["initial"] == [10,10]
               for case in cases)
    parent = (5,1),(5,9),0,(10,10),()
    for move in history:
        parent = dict(actions(parent,literal))[move]
    assert set(dict(actions(parent,literal))) == {case["name"] for case in cases}
    found = {}
    for case in cases:
        state = replay(case)
        witness = adjudicate(state)
        if witness:
            verify_witness(state,witness)
            found[case["name"]] = witness
    counts = Counter(w["bound"] for w in found.values())
    print(json.dumps({"allReplies":len(cases), "verified":len(found), "byBound":counts,
                      "unresolved":[c["name"] for c in cases if c["name"] not in found],
                      "witnesses":found},indent=2))


if __name__ == "__main__":
    assert not sys.flags.optimize
    main(sys.argv[1])
