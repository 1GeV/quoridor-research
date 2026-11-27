"""Check the preparation strategy for all 25 rank-six upper replies."""
import argparse
from collections import Counter
from functools import cache
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SETUP = run_path(str(HERE / "64-verify-all-lower-walls.py"))
S61, S56, RULES = (SETUP[key] for key in ("S61", "S56", "RULES"))
can_place, deleted = SETUP["can_place"], SETUP["deleted"]
open_neighbors, describe = SETUP["open_neighbors"], SETUP["describe"]
first_preparation = ("H", 6, 2)
palette = (
    ("H", 8, 2), ("V", 1, 3), ("H", 1, 1), ("H", 8, 1), ("H", 7, 1), ("H", 6, 1),
    ("H", 2, 1), ("H", 3, 1), ("H", 4, 1), ("H", 5, 1),
    ("V", 1, 2), ("V", 1, 4), ("H", 7, 2),
)
lower = tuple(wall for wall, edges in RULES["EDGES"].items()
              if all(min(p[1], q[1]) < 7 for p, q in edges))


def initial_replies(a, b, before, preparation_wall=first_preparation):
    assert can_place(preparation_wall, before, (a, b))
    layout = (*before, preparation_wall)
    assert a[1] - b[1] >= 2
    return {
        **{(describe(q),): (q, layout) for q in open_neighbors(b, deleted(layout))},
        **{w: (b, (*layout, w)) for w in lower if can_place(w, layout, (a, b))},
    }


@cache
def distance_to_south(layout):
    closed = deleted(layout)
    distance = {p: 0 for p in S61["cells"] if p[1] == 1}
    queue = list(distance)
    for p in queue:
        for q in open_neighbors(p, closed):
            if q not in distance:
                distance[q] = distance[p] + 1
                queue.append(q)
    return distance


def generate(a, replies, candidate_walls=palette):
    @cache
    def plan(b, layout, limit):
        if distance_to_south(layout)[b] >= 6:
            return {}
        if b[1] > 5 or limit == 0:
            return None
        for w in candidate_walls:
            if not can_place(w, layout, (a, b)):
                continue
            after = (*layout, w)
            if distance_to_south(after)[b] < 6:
                continue
            continuations = {}
            for q in sorted(open_neighbors(b, deleted(after))):
                continuation = plan(q, after, limit - 1)
                if continuation is None:
                    break
                continuations[describe(q)] = continuation
            else:
                return {"wall": w, "replies": continuations}
        return None

    output = [{"reply": reply, "plan": plan(b, layout, 3)}
              for reply, (b, layout) in sorted(replies.items())]
    assert all(row["plan"] is not None for row in output)
    return output


def replay(a, replies, certificate, counts):
    def sprint_ready(b, layout):
        distance = S56["goal_distance"](b, 1, deleted(layout))
        assert distance is not None and distance >= 6

    def visit(b, layout, node, spent):
        assert b[1] > 1 and spent <= 4
        counts["max_preparation_wall_count"] = max(counts["max_preparation_wall_count"], spent)
        if not node:
            sprint_ready(b, layout)
            counts["sprint_entries_on_pawn_reply"] += 1
            return
        assert a[1] - b[1] >= 2 and spent < 4
        wall = tuple(node["wall"])
        assert wall in lower and can_place(wall, layout, (a, b))
        after = (*layout, wall)
        sprint_ready(b, after)
        counts["sprint_entries_on_wall_reply"] += 1
        counts["max_preparation_wall_count"] = max(counts["max_preparation_wall_count"], spent + 1)
        neighbors = open_neighbors(b, deleted(after))
        assert set(node["replies"]) == {describe(q) for q in neighbors}
        for q in neighbors:
            visit(q, after, node["replies"][describe(q)], spent + 1)

    reached = set()
    for row in certificate:
        key = tuple(row["reply"])
        assert key in replies and key not in reached
        reached.add(key)
        counts["first_pawn_replies" if len(key) == 1 else "first_lower_wall_replies"] += 1
        visit(*replies[key], row["plan"], 1)
    assert reached == replies.keys()


def run(make_certificate=False):
    cert_file = HERE / "65-rank-six-preparation-certificate.json"
    certificate = [] if make_certificate else json.loads(cert_file.read_text(encoding="utf-8-sig"))
    saved = {tuple(row["upper_wall"]): row["table"] for row in certificate}
    assert len(saved) == len(certificate)
    ranks = {}
    counts = Counter()
    a, b, prefix = S61["entry"]()
    for w in S61["upper_replies"](a, b, prefix):
        before = (*prefix, w)
        rank = S61["upper_ranks"](deleted(before)).get(a)
        if rank != 6:
            continue
        ranks[w] = rank
        replies = initial_replies(a, b, before)
        if make_certificate:
            table = generate(a, replies)
            certificate.append({"upper_wall": w, "table": table})
            saved[w] = table
        replay(a, replies, saved[w], counts)
        distance_to_south.cache_clear()
    assert set(ranks) == set(saved) and len(ranks) == 25
    assert counts["first_pawn_replies"] == 75 and counts["first_lower_wall_replies"] == 1934
    if make_certificate:
        cert_file.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return {"upper_entries": len(ranks), **counts,
            "finishing_half_turn_bound": 19 + 2 * (counts["max_preparation_wall_count"] + 6)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.generate), indent=2))
