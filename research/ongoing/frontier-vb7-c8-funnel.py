"""Verify the forced c8 reply and the defended pawn descent to c6."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-verify.py"))
ACTIONS, CELL, WALL = (RULES[key] for key in ("actions", "parse_cell", "parse_wall"))
EDGES = RULES["rules"]["EDGES"]


def unchanged(*fields):
    return fields


def legal(state):
    return dict(ACTIONS(state, unchanged))


def label(cell):
    return chr(96 + cell[0]) + str(cell[1])


def main():
    source = json.loads((HERE / "frontier-roof-six-cases.json").read_text("utf-8-sig"))
    case = next(row for row in source if row["name"] == "Vb7")
    root = (CELL("e1"), CELL("e9"), 0, (10, 10), ())
    for action in case["history"]:
        root = legal(root)[action]
    assert root[:4] == (CELL("d8"), CELL("h4"), 0, (5, 6))

    c8_replies = legal(legal(root)["c8"])
    can_finish = {}
    must_continue = {}
    for reply, state in c8_replies.items():
        assert isinstance(state, tuple), reply
        if "A-wins" in legal((*state[:3], (0, 0), state[4])):
            can_finish[reply] = "A-wins"
        else:
            must_continue[reply] = state
    assert set(must_continue) == {"Hb8"}

    pocket = legal(must_continue["Hb8"])["Vc7"]
    a, b, turn, reserves, layout = pocket
    assert (a, b, turn, reserves) == (CELL("c8"), CELL("h4"), 1, (4, 5))
    protected_path = [CELL("c8"), CELL("c7"), CELL("c6")]
    cuts = []
    for index, loc in enumerate(protected_path[:-1]):
        remaining = {RULES["edge"](x, y)
                     for x, y in zip(protected_path[index:], protected_path[index + 1:])}
        closing = []
        for slot, candidate in RULES["wall_layouts"](layout):
            if EDGES[slot].isdisjoint(remaining):
                continue
            assert loc not in RULES["goal_component"](candidate, 9), (loc, slot)
            closing.append(slot[0] + label(slot[1:]))
        cuts.append({"from": label(loc), "too_blocking": sorted(closing)})

    outcomes = {}
    first_replies = legal(pocket)
    positions_after_c7 = set()
    for first, after_first in first_replies.items():
        assert isinstance(after_first, tuple)
        c7 = legal(after_first)["c7"]
        positions_after_c7.add(c7)
        for second, after_second in legal(c7).items():
            assert isinstance(after_second, tuple)
            c6 = legal(after_second)["c6"]
            outcomes.setdefault(c6, []).append((first, second))

    projected = {
        "history": case["history"] + ["c8", "Hb8", "Vc7"],
        "c8_defenses": len(c8_replies),
        "c8_single_reply": next(iter(must_continue)),
        "c8_immediate_finish_replies": sorted(can_finish),
        "walls_ruled_out_by_A_route": cuts,
        "first_B_replies": len(first_replies),
        "reached_c7_states": len(positions_after_c7),
        "B_reply_pairs_to_c6": sum(map(len, outcomes.values())),
        "reached_c6_states": len(outcomes),
        "B_squares_at_c6": sorted({label(state[1]) for state in outcomes}),
        "layouts_where_b6_is_already_cut": sum(
            RULES["edge"](CELL("c6"), CELL("b6")) in RULES["closed"](state[4])
            for state in outcomes),
        "stocks_at_c6": sorted({state[3] for state in outcomes}),
    }
    print(json.dumps(projected, indent=2))


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    main()
