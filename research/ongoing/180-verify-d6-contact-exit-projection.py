"""Project the contact corridor through b4, keeping exact wall counts."""
from collections import defaultdict
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "179-verify-d6-contact-corridor.py"))
REPLAY, load, GRAPH, RULES, CELL, NAME = (
    CONTACT[key] for key in ("REPLAY", "load", "GRAPH", "RULES", "CELL", "NAME")
)
OUT = HERE / "180-d6-contact-exit-projection-check.json"


def project():
    theorem = load(CONTACT["OUT"].name)
    state = REPLAY(theorem["history"])
    path = tuple(map(CELL, theorem["protected_path"]))
    assert state[:4] == (path[0], CELL("f5"), 1, (3, 2))
    closed = RULES["closed"](state[4])
    neighbors = {point: GRAPH["neighbors"](point, closed) for point in RULES["NEIGHBORS"]}
    b3, b4, b5, b6 = map(CELL, ("b3", "b4", "b5", "b6"))
    assert path[-2:] == (b3, b4)
    stock = state[3][1]

    def defender_pawns(a, b):
        ordinary = neighbors[b] - {a}
        return ordinary | (neighbors[a] - {b} if b in neighbors[a] else set())

    def defender_actions(a, b, spent):
        moves = {(destination, spent) for destination in defender_pawns(a, b)}
        if spent < stock:
            moves.add((b, spent + 1))
        assert a not in {q for q, _ in moves} and all(q[1] > 1 for q, _ in moves)
        return moves

    at_b4 = defaultdict(set)
    interior = {(0, state[1], 0)}
    trace_counts = []
    for time in range(1, len(path)):
        remaining = set()
        for index, defender, spent in interior:
            assert index < len(path) - 1
            for next_b, next_spent in defender_actions(path[index], defender, spent):
                advance = 2 if path[index + 1] == next_b else 1
                dest = index + advance
                assert dest < len(path), (index, NAME(next_b), spent)
                if dest == len(path) - 1:
                    at_b4[(time, next_spent)].add(next_b)
                else:
                    remaining.add((dest, next_b, next_spent))
        interior = remaining
        trace_counts.append(len(interior))
    assert not interior
    all_b4_defenders = set.union(*at_b4.values())
    assert b3 in all_b4_defenders
    assert all_b4_defenders & ({b4} | neighbors[b4]) == {b3}
    GRAPH["check_cuts"](state[4], GRAPH["path_edges"]((b4, b5)), b4, all_b4_defenders)
    GRAPH["check_cuts"](state[4], GRAPH["path_edges"]((b5, b6)), b4, all_b4_defenders)
    assert b5 in neighbors[b4] and b6 in neighbors[b5]

    projected_b5 = defaultdict(set)
    projected_b6 = defaultdict(set)
    for (round_at_b4, spent), defenders in at_b4.items():
        for defender in defenders:
            if defender == b3:
                # This straight landing is protected at the B turn.
                moves = {(q, spent) for q in (neighbors[b3] - {b4}) | {b5}}
                if spent < stock:
                    moves.add((defender, spent + 1))
            else:
                moves = defender_actions(b4, defender, spent)
            for q, new_spent in moves:
                if q == b5:
                    projected_b6[(round_at_b4 + 1, new_spent)].add(q)
                else:
                    projected_b5[(round_at_b4 + 1, new_spent)].add(q)
    assert list(projected_b6.values()) == [{b5}] and set(projected_b6) == {(4, 0)}

    # The A turn following the b5 landing. Stock spent remains explicit.
    before_a_at_b5 = defaultdict(set)
    for (round_at_b5, spent), defenders in projected_b5.items():
        for defender in defenders:
            for q, new_spent in defender_actions(b5, defender, spent):
                before_a_at_b5[(round_at_b5, new_spent)].add(q)

    def name_rows(rows):
        return {f"{time}/{spent}": sorted(map(NAME, defenders))
                for (time, spent), defenders in sorted(rows.items())}

    return {"history": theorem["history"], "interior_counts": trace_counts,
            "at_b4_B_turn": name_rows(at_b4), "at_b5_B_turn": name_rows(projected_b5),
            "at_b6_B_turn": name_rows(projected_b6), "at_b5_A_turn": name_rows(before_a_at_b5)}


def main():
    assert sys.flags.optimize == 0
    result = project()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("All projected arrivals enter b4.", result["interior_counts"])
    print("The only forced b6 jump has A at b6, B at b5, with both B walls left.")
    for spent in range(3):
        possible = set()
        for key, squares in result["at_b5_A_turn"].items():
            if key.endswith(f"/{spent}"):
                possible.update(squares)
        print("b5 A turn", spent, len(possible), sorted(possible))


if __name__ == "__main__":
    main()
