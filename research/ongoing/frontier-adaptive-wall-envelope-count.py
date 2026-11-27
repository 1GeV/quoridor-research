"""Check a concrete family represented by the all-hidden three-wall branch."""
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
V = run_path(str(HERE / "frontier-adaptive-wall-envelope-verify.py"))
case, = json.loads((HERE / "frontier-adaptive-wall-envelope-multiturn.json").read_text())
assert V["verify"](case)["bound"] == 6

cell, wall, edge, name = (V[k] for k in ("cell", "wall", "edge", "name"))
placed = tuple(wall(action) for action in case["history"] if action[0] in "HV")
a_path = list(map(cell, ("e6", "e7", "e8", "e9")))
b_path = [cell(f"i{rank}") for rank in range(9, 0, -1)]
routes = {edge(p, q) for path in (a_path, b_path) for p, q in zip(path, path[1:])}
assert routes.isdisjoint(V["closed"](placed))

footprint = V["envelope"](placed, a_path[0], b_path[0], 1, 6)
compatible = V["R"]["compatible"]
eligible = sorted((w for w in V["SLOTS"] if compatible(w, placed)
                   and V["EDGES"][w].isdisjoint(footprint | routes)), key=name)
triples = sum(compatible(y, (x,)) and compatible(z, (x, y))
              for x, y, z in combinations(eligible, 3))

# The policy actually follows the two protected ordinary edges and finishes
# on the third A turn after a wall turn each time.
p = {tuple(row[:5]): row[-1] for row in case["proof"] if not row[-2]}
assert [p[(sq, "i9", 0, 6-i, 5-2*i)] for i, sq in enumerate(("e6", "e7", "e8"))] == [
    "e7", "e8", "goal"]
assert triples > 0
print(json.dumps({"eligibleHiddenSlots": len(eligible), "distinctWallTriples": triples,
                  "distinctPlacementOrders": 6 * triples, "projectedHistory": "hidden,e7,hidden,e8,hidden,goal",
                  "count": "lower bound for this projected history"}, indent=2))
