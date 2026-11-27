"""Stage 75 probe: exact visible wall branches and an ordinary-move envelope."""
from functools import cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
S = run_path(str(HERE / "74-verify-shared-roof-sprints.py"))
R = S["P"]["S56"]
G = R["RULES"]
SLOTS, EDGES, ADJ = (G[k] for k in ("SLOTS", "EDGES", "NEIGHBORS"))
compatible, edge = G["compatible"], G["edge"]
cell, name = S["cell"], S["name"]


class Limit(Exception):
    pass


class Trial:
    def __init__(self, layout, b, floor, stock, horizon, cap):
        self.layout, self.floor, self.stock, self.horizon, self.cap = layout, floor, stock, horizon, cap
        self.bdist = R["goal_distance"](b, 1, R["deleted"](layout))
        self.distance = R["RULES"]["distances"](b, R["deleted"](layout))
        self.vertices = {p for p in ADJ if p[1] >= floor}
        self.initial = S["geometry_graph"](layout, floor)
        self.walls = tuple(w for w in SLOTS if compatible(w, layout)
                           and any(p in self.vertices and q in self.vertices for p, q in EDGES[w]))
        self.deletions = tuple(frozenset((p, q) for p, q in EDGES[w]
                                         if p in self.vertices and q in self.vertices) for w in self.walls)
        self.candidates = tuple(tuple(i for i, u in enumerate(self.walls) if compatible(u, (w,)))
                                for w in self.walls)
        self.choose = cache(self.choose)
        self.model = cache(self.model)
        self.checked = 0

    def model(self, ws):
        closed = self.initial.union(*(self.deletions[i] for i in ws))
        distance = {p: 0 for p in self.vertices if p[1] == 9}
        pending = sorted(distance)
        graph = {p: tuple(q for q in ADJ[p] if q in self.vertices and edge(p, q) not in closed)
                 for p in self.vertices}
        for p in pending:
            for q in graph[p]:
                if q not in distance:
                    distance[q] = distance[p] + 1
                    pending.append(q)
        # A visible cut is illegal if it destroys all static routes even
        # after reopening the outside of the tracked strip.
        global_north = self.vertices.copy()
        if len(distance) != len(self.vertices):
            global_north = set(p for p in ADJ if p[1] == 9)
            visit = sorted(global_north)
            for p in visit:
                for q in ADJ[p]:
                    if q not in global_north and edge(p, q) not in closed:
                        global_north.add(q)
                        visit.append(q)
        return graph, distance, global_north

    def children(self, ws, p):
        if len(ws) == self.stock:
            return []
        return [tuple(sorted((*ws, i))) for i in range(len(self.walls))
                if i not in ws and all(i in self.candidates[j] for j in ws)
                if p in self.model(tuple(sorted((*ws, i))))[2]]

    def choose(self, a, ws, t):
        self.checked += 1
        if self.checked > self.cap:
            raise Limit
        ordinary = self.horizon - t - len(ws) # upper bound on B pawn turns
        assert ordinary >= 0
        graph, distance, _ = self.model(ws)
        if distance.get(a, 82) > t or self.bdist <= ordinary:
            return None
        for p in sorted(graph[a], key=lambda p: (distance.get(p, 82), p)):
            if self.distance.get(p, 82) <= ordinary:
                continue # B could occupy the endpoint
            if p[1] == 9:
                return p
            if t == 1 or self.distance.get(p, 82) < ordinary + 2:
                continue # do not allow an actual B jump
            if self.choose(p, ws, t - 1) is None:
                continue
            nxt = self.children(ws, p)
            # Refute candidates quickly with visible cuts increasing A's distance.
            nxt.sort(key=lambda ws: -self.model(ws)[1].get(p, 82))
            if all(self.choose(p, x, t - 1) is not None for x in nxt):
                return p
        return None

    def clear(self):
        self.choose.cache_clear()
        self.model.cache_clear()


def fixtures():
    checked = R["verify_preparation"]()
    for record in checked["terminal_histories"]:
        if record["distance"] < 9:
            continue
        history = tuple(record["B_destinations"])
        rounds = [*R["prefix"], *((R["table"][history[:i]], p)
                                  for i, p in enumerate(history))]
        yield history, rounds


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    all_cases = list(fixtures())
    for hist, rounds in all_cases[:3]:
        try:
            for a_step, reply in [("g8", "g3"), ("f8", "h3"), ("e8", "h4"), ("d8", "g4")]:
                nxt = [*rounds, (a_step, reply)]
                try:
                    (a, b), layout, stocks = R["move_prefix"](nxt)
                except AssertionError:
                    break
                for h in range(2, 8):
                    solver = Trial(tuple(layout), b, 7, stocks[1], h, limit)
                    try:
                        result = solver.choose(a, (), h)
                        print(hist, len(nxt)*2, a_step, reply, h,
                              name(result) if result else None, solver.checked, flush=True)
                        if result:
                            break
                    except Limit:
                        print(hist, len(nxt)*2, a_step, reply, h, "cap", solver.checked, flush=True)
                        break
                    finally:
                        solver.clear()
                rounds = nxt
        except KeyError as e:
            print(e, flush=True)

