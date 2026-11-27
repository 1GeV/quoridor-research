"""Complete the race tests for the deferred cases from Stage 54."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
AUDIT = run_path(str(HERE / "54-audit-two-wall-obstructions.py"))
SLOTS, EDGES, can_place, deleted, edge, goal_distance, lateral_routes, straight = (
    AUDIT[name] for name in (
        "SLOTS", "EDGES", "can_place", "deleted", "edge", "goal_distance",
        "lateral_routes", "straight"
    )
)


def select_proactive_wall(a, b, walls, bypass, remaining):
    x, y, z = bypass
    path_edges = {edge(x, y), edge(y, z)} | straight(z)
    for wall in SLOTS:
        if EDGES[wall] & path_edges or not can_place(wall, walls, [a, b]):
            continue
        new_distance = goal_distance(b, 1, deleted((*walls, wall)))
        if new_distance >= remaining + 3:
            return wall
    return None


def check(report):
    counts = Counter()
    examples = {}
    for record in report["unresolved"]:
        a, b = tuple(record["A"]), tuple(record["B"])
        walls = tuple(map(tuple, record["wall_layout"]))
        remaining = 9 - a[1]
        current = deleted(walls)
        assert not list(lateral_routes(a, current, 1))
        bypasses = list(lateral_routes(a, current, 2))
        distance = goal_distance(b, 1, current)
        assert distance == record["distance"]
        if record["condition"] == "row_gap":
            assert a[1] - b[1] == 2 and distance >= remaining + 2
            bypass = next(route for route in bypasses if route[-1][0] != b[0])
            assert bypass[-1][0] != b[0]
            label = "different_file"
        else:
            assert record["condition"] == "no_single_repair"
            assert a[1] - b[1] >= 4
            chosen = None
            for bypass in bypasses:
                wall = select_proactive_wall(a, b, walls, bypass, remaining)
                if wall:
                    chosen = wall, bypass
                    break
            assert chosen is not None, record
            label = "proactive_wall"
            examples.setdefault(label, {
                "position": record, "repair": chosen[0], "bypass": chosen[1],
            })
        counts[label] += 1
    assert counts["different_file"] == report["counts"].get("row_gap", 0)
    assert counts["proactive_wall"] == report["counts"]["no_single_repair"]
    return {"seed_gap": report["seed_gap"], "counts": counts, "examples": examples}


if __name__ == "__main__":
    probe = json.loads((HERE / "54-two-wall-obstruction-audit.json").read_text(encoding="utf-8-sig"))
    result = [check(report) for report in probe]
    assert [dict(record["counts"]) for record in result] == [
        {"proactive_wall": 2}, {"proactive_wall": 12, "different_file": 84},
    ]
    print(json.dumps(result, indent=2))

