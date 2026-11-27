"""Replay the counterexample and test every single wall from each guarded prefix."""
from collections import deque
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WALLS = [kind + file + str(row) for kind in "HV" for file in "abcdefgh" for row in range(1, 9)]


def cell(label):
    return ord(label[0]) - ord("a"), int(label[1])


def deleted(wall):
    x, y = cell(wall[1:])
    if wall[0] == "H":
        return {((u, y), (u, y+1)) for u in (x,x+1)}
    return {((x, v), (x+1, v)) for v in (y,y+1)}


def blocked(layout):
    return set().union(*(deleted(w) for w in layout))


def options(p, cuts):
    x, y = p
    for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if 0 <= q[0] <= 8 and 1 <= q[1] <= 9 and tuple(sorted((p,q))) not in cuts:
            yield q


def distance(p, goal, cuts):
    queue = deque([(p,0)])
    seen = {p}
    while queue:
        u,d = queue.popleft()
        if u[1] == goal:
            return d
        for v in options(u,cuts):
            if v not in seen:
                seen.add(v)
                queue.append((v,d+1))
    return None


def after_wall(w,layout,a,b):
    if any(v[1:] == w[1:] for v in layout):
        return None
    cuts = blocked(layout)
    new = deleted(w)
    if cuts & new:
        return None
    cuts |= new
    return distance(a,9,cuts) if distance(b,1,cuts) is not None else None


def play(action,who,pawns,layout):
    if action in WALLS:
        assert after_wall(action,layout,*pawns) is not None
        layout.add(action)
    else:
        # The supplied witness has ordinary steps only.
        dest = cell(action)
        assert dest != pawns[1-who] and dest in options(pawns[who],blocked(layout))
        pawns[who] = dest


def response(t,previous,pawns,layout,guard,highest,extra):
    a,b=pawns
    file,rank=a
    if guard is None and t==1 and a==cell("e2") and not layout:
        return "Hd2",None,2,extra
    first=rank>highest
    repeat=rank==highest and a!=previous and extra>0
    if guard and 2<=rank<=8 and (first or repeat):
        for x in (file-1,file):
            if 0<=x<8:
                w="H"+chr(97+x)+str(rank)
                if after_wall(w,layout,a,b) is not None:
                    return w,guard,rank,extra-int(repeat)
    highest=max(highest,rank)
    if guard is None:
        for w in ("Hd8","He8"):
            if w in layout:
                guard=w
                break
            if after_wall(w,layout,a,b) is not None:
                return w,w,highest,extra
    x,_=cell(guard[1:])
    assert b in ((x,9),(x+1,9))
    return chr(97+(2*x+1-b[0]))+"9",guard,highest,extra


if __name__ == "__main__":
    assert __debug__
    raw = (HERE / "parallel-root16-outer-instant.json").read_bytes()
    witness = json.loads(raw)["witness"]
    assert witness["first"] and len(witness["answer"]) == 31
    pawns,layout,guards = [cell("e1"),cell("e9")],set(),{"Hd8","He8"}
    guard,highest,extra=None,1,2
    for ply,action in enumerate(witness["answer"],1):
        previous=pawns[0]
        play(action,(ply-1)%2,pawns,layout)
        if ply%2==1 and ply<31:
            expected,guard,highest,extra=response((ply+1)//2,previous,pawns,layout,guard,highest,extra)
            assert expected==witness["answer"][ply]
        if ply%2 == 1 and ply < 31 and layout & guards:
            t=(ply+1)//2
            legal=[d for w in WALLS if (d:=after_wall(w,layout,*pawns)) is not None]
            best=max(legal)
            assert t+best<=16
            print(t, action, len(legal), best, t+best)
    assert pawns[0][1]==9
