"""Check the Vg3 family by fixed routes and static cuts on an 81-cell graph.
Run with Python 3.13, without -O. Prints JSON. No game-tree search.
"""
import json
import sys
from collections import deque
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
cell, wall = F["parse_cell"], F["parse_wall"]
edges, adj = F["rules"]["EDGES"], F["NEIGHBORS"]
edge, compatible = F["edge"], F["compatible"]
closed, component = F["closed"], F["goal_component"]

OUTER = "c7 c6 b6 a6 a7 a8 a9"
MIDDLE = "c7 c6 b6 b7 a7 a8 a9"
INNER = "c7 c6 b6 b7 b8 a8 a9"
DEFAULT = ("Va7", OUTER)
SPECIAL = {"Va5": (None, MIDDLE), "Va6": ("Vc5", INNER),
           "Va7": (None, OUTER), "Va8": ("Vc5", OUTER)}
PAWNS = ("h3", "h5", "i4")


def layout(names):
    return tuple(sorted(map(wall, names), key=F["wall_index"]))


def open_neighbours(p, cuts):
    return {q for q in adj[p] if edge(p, q) not in cuts}


def projected(p, a, cuts):
    first = open_neighbours(p, cuts)
    moves = first - {a}
    if a in first:
        moves |= open_neighbours(a, cuts) - {p}
    return moves


def certify_route(board, route, b, b_first):
    """Check all suffix cuts at the time of placement and overestimate contact."""
    deleted = closed(board)
    remaining = [edge(p, q) for p, q in zip(route, route[1:])]
    assert route[0] == cell("c7") and route[-1][1] == 9
    assert all(q in adj[p] and p[1] != 9 for p, q in zip(route, route[1:]))
    assert deleted.isdisjoint(remaining)
    cutters = [(slot, after) for slot, after in F["wall_layouts"](board)
               if not edges[slot].isdisjoint(remaining)]
    possible = {b}
    for i, (a, dest) in enumerate(zip(route, route[1:])):
        if i or b_first:
            for slot, after in cutters:
                if not edges[slot].isdisjoint(remaining[i:]):
                    assert a not in component(after, 9) or possible.isdisjoint(component(after, 1)), (
                        "suffix cut", slot, a, dest)
            assert a not in possible
            possible |= {q for p in possible for q in projected(p, a, deleted)}
        assert dest not in possible and all(p[1] != 1 for p in possible), ("race", i)
    return len(route) - 1


def placements(board_names, a, b):
    board = layout(board_names)
    return a in component(board, 9) and b in component(board, 1)


def one_path(board, source, goal_row):
    """A surviving path witnesses guard legality without retesting connectivity."""
    parent = {source: None}
    queue = deque([source])
    cuts = closed(board)
    while queue:
        p = queue.popleft()
        if p[1] == goal_row:
            path = set()
            while parent[p] is not None:
                path.add(edge(p, parent[p]))
                p = parent[p]
            return path
        for q in sorted(open_neighbours(p, cuts)):
            if q not in parent:
                parent[q] = p
                queue.append(q)
    return None


def label(slot):
    o, x, y = slot
    return o + chr(96 + x) + str(y)


def read_witnesses():
    rows = {}
    history = None
    for span in ("0-24", "24-76"):
        path = HERE / f"frontier-vb7-c7-two-wall-adaptive-Vg3-{span}-check.json"
        data = json.loads(path.read_text("utf-8"))
        assert data["complete"] and not data["uncovered"]
        assert history is None or history == data["history"]
        history = data["history"]
        for row in data["verified"]:
            p, q = row["paired_placements"][0]
            assert [q, p] in row["paired_placements"] and "Vg3" in (p, q)
            w = q if p == "Vg3" else p
            assert w not in rows
            rows[w] = row
    assert len(rows) == 76 and history[-4:] == ["Vb7", "c8", "Hb8", "Vc7"]
    return rows, history


def check_entry(history, rows):
    pawns, stock, board = [cell("e1"), cell("e9")], [10, 10], set()
    for i, action in enumerate(history):
        side = i % 2
        if len(action) == 3:
            assert stock[side] and compatible(wall(action), layout(board))
            board.add(action)
            assert placements(board, *pawns)
            stock[side] -= 1
        else:
            dest = cell(action)
            assert dest in F["movable"](pawns[side], pawns[1-side], closed(layout(board)))
            assert dest[1] != (9, 1)[side]
            pawns[side] = dest
    assert len(history) % 2 == 1 and pawns == [cell("c8"), cell("h4")] and stock == [4, 5]
    for w in rows:
        for first, second in (("Vg3", w), (w, "Vg3")):
            assert compatible(wall(first), layout(board))
            mid = board | {first}
            assert placements(mid, *pawns)
            assert cell("c7") in F["movable"](*pawns, closed(layout(mid)))
            assert compatible(wall(second), layout(mid))
            assert placements(mid | {second}, cell("c7"), pawns[1])
    return board | {"Vg3"}


def main():
    if sys.flags.optimize:
        raise SystemExit("Run without -O so every proof check is active.")
    rows, history = read_witnesses()
    base = check_entry(history, rows)
    a, b = cell("c7"), cell("h4")
    prep = base | {"Hb5"}
    neck = edge(cell("c6"), cell("b6"))
    assert {label(slot) for slot, cut in edges.items() if neck in cut} == {"Vb5", "Vb6"}
    assert not compatible(wall("Vb5"), layout({"Hb5"}))
    assert not compatible(wall("Vb6"), layout({"Vb7"}))
    assert {cell(x) for x in PAWNS} == projected(b, a, closed(layout(prep)))
    # Use the weakest board in each branch. In the default wall branch
    # both the historical wall and B's immediate reply are omitted.
    ranks = {}
    for reply in ("ordinary wall", *PAWNS, *SPECIAL):
        guard, path = SPECIAL.get(reply, DEFAULT)
        retained = prep | ({reply} if reply in SPECIAL else set())
        board = retained | ({guard} if guard else set())
        start = cell(reply) if reply in PAWNS else b
        steps = certify_route(layout(board), tuple(map(cell, path.split())), start, bool(guard))
        ranks[reply] = 2 + 2 * steps - 1 + 2 * bool(guard)
    # Cover replies on the superboard once. Additional historical deletions
    # can only shrink wall legality with the same pawns; contact is impossible.
    replies = list(PAWNS) + [label(slot) for slot, board in F["wall_layouts"](layout(prep))
                             if a in component(board, 9) and b in component(board, 1)]
    issues = {w: [] for w in rows}
    for w in rows:
        if (not compatible(wall("Hb5"), layout(base | {w}))
                or not placements(prep | {w}, a, b)):
            issues[w].append("Hb5 illegal")
    for reply in replies:
        guard, path = SPECIAL.get(reply, DEFAULT)
        pawn = reply in PAWNS
        start = cell(reply) if pawn else b
        before = prep if pawn else prep | {reply}
        after = before if guard is None else before | {guard}
        trail = tuple(map(cell, path.split()))
        route_edges = {edge(p, q) for p, q in zip(trail, trail[1:])}
        # Tests involving the ordinary reply omitted from the route model.
        assert closed(layout(after)).isdisjoint(route_edges)
        if guard:
            assert compatible(wall(guard), layout(before))
        b_path = one_path(layout(after), start, 1)
        assert b_path is not None
        for w in rows:
            if issues[w] or (not pawn and not compatible(wall(reply), layout({w}))):
                continue
            cuts = edges[wall(w)]
            if pawn and edge(b, start) in cuts:
                continue
            # If w already is the guard, A immediately walks the route.
            # The certified initial B move includes a stay, so this is covered.
            reason = None
            if not cuts.isdisjoint(route_edges):
                reason = "blocks prescribed route"
            elif guard and guard != w and not compatible(wall(guard), layout({w})):
                reason = f"conflicts with {guard}"
            elif guard and not cuts.isdisjoint(b_path):
                if start not in component(layout(after | {w}), 1):
                    reason = f"{guard} disconnects B"
            # A's route itself witnesses A's static path after the guard.
            # A post-Hb5 wall reply illegal in the concrete graph is irrelevant.
            if reason and (pawn or placements(before | {w}, a, b)):
                issues[w].append(f"after {reply}: {reason}")

    exceptions = {w: issues[w][0] for w in sorted(rows) if issues[w]}
    covered = sorted(set(rows) - exceptions.keys())
    archived_other = {w: row["proof"]["action"] for w, row in sorted(rows.items())
                      if row["proof"]["action"] != "Hb5"}
    for w, row in rows.items():
        if w in archived_other:
            continue
        assert row["verification"][0] == 15
        for reply, leaf in row["proof"]["replies"].items():
            assert (leaf["guard"], " ".join(leaf["route"])) == SPECIAL.get(reply, DEFAULT)
    assert set(covered) & set(archived_other) == {"Hb3", "Hc4", "Vc5"}
    assert set(exceptions) == {"Hc5", "Va6", "Va8", "Vb5", "Vc3", "Vc4"}
    print(json.dumps({"family_size": len(rows), "covered": covered,
                      "covered_count": len(covered), "exceptions": exceptions,
                      "archived_other_preparations": archived_other,
                      "superboard_reply_labels": len(replies),
                      "rank_from_A_before_Hb5": ranks}, indent=2))
if __name__ == "__main__":
    main()

