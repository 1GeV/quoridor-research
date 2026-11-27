"""Verify the early V(b,5) seam layout with a late diagonal finish."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
HD5 = run_path(str(HERE / "109-verify-seam-hd5-contact-repair.py"))
TRANSFER, GRAPH, BASE, CELL, NAME, ACTIONS = (HD5[k] for k in
    ("TRANSFER", "GRAPH", "BASE", "CELL", "NAME", "ACTIONS"))
RULES = GRAPH["RULES"]
ORDINARY = "c5 c6 c7 c8 c9"
WEST_DETOUR = "c5 c4 b4 b5 b6 b7 a7 a8 b8 c8 c9"
ROUTES_AFTER_HA8 = {
    "Ha7": (None, ORDINARY),
    "Vb7": (None, ORDINARY),
    "Vb8": (None, ORDINARY),
    "Hb7": (None, "c5 c6 c7 b7 a7 a8 b8 c8 c9"),
    "Hc7": (None, "c5 c6 c7 b7 b8 c8 c9"),
    "Hd5": ("Vb8", ORDINARY),
    "Vb3": ("Vb8", ORDINARY),
}


def follow_contact(state):
    exchange = HD5["prove_exchange"]

    def win(child):
        a, b, _, _, layout = child
        assert a == CELL("b8") and b == CELL("c8")
        assert CELL("c9") in RULES["movable"](a, b, RULES["closed"](layout))
        assert "A-wins" in ACTIONS(child)
        return {"A_move": "c9", "bound": 1}

    def after_a8(child):
        return exchange(child, "b8", "b8 c8 c9", "c8", win)

    def after_b7(child):
        return exchange(child, "a7", "a7 a8 b8 c8 c9", "a8", after_a8)

    def after_b5(child):
        return exchange(child, "b6", "b6 b7 a7 a8 b8 c8 c9", "b7", after_b7)

    def after_b3(child):
        return exchange(child, "b4", "b4 b5 b6 b7 a7 a8 b8 c8 c9", "b5", after_b5)

    assert state[:2] == (CELL("c5"), CELL("c3"))
    return exchange(state, "c4", "c4 b4 b5 b6 b7 a7 a8 b8 c8 c9", "b3", after_b3)


def wall_for_all(layout, defenders, wall):
    trial = GRAPH["add_wall"](layout, wall)
    assert CELL("c5") in RULES["goal_component"](trial, 9)
    assert defenders <= RULES["goal_component"](trial, 1)
    return trial


def grouped_replies(layout, defenders):
    a = CELL("c5")
    for slot, trial in RULES["wall_layouts"](layout):
        if a in RULES["goal_component"](trial, 9):
            surviving = defenders & RULES["goal_component"](trial, 1)
            if surviving:
                yield slot[0] + NAME(slot[1:]), trial, surviving
    yield "pawn", layout, GRAPH["project"](defenders, a, RULES["closed"](layout))


def verify_grouped_route(layout, defenders, wall, route):
    cells = GRAPH["path_cells"](route)
    if wall:
        layout = wall_for_all(layout, defenders, wall)
        GRAPH["check_cuts"](layout, GRAPH["path_edges"](cells), cells[0], defenders)
        defenders = GRAPH["project"](defenders, cells[0], RULES["closed"](layout))
    GRAPH["verify_finish"](layout, cells, defenders, b_has_walls=True)
    return {"A_wall": wall, "route": route, "bound": 2 * len(cells) - 3 + 2 * bool(wall)}


def verify_hc5(layout, defenders):
    repaired = wall_for_all(layout, defenders, "Hb7")
    observations = {}
    for defender in sorted(defenders):
        state = CELL("c5"), defender, 1, (1, 2), repaired
        replies = {}
        for reply, child in ACTIONS(state).items():
            assert isinstance(child, tuple)
            if defender == CELL("d3") and reply == "c3":
                replies[reply] = follow_contact(child)
            else:
                replies[reply] = {"route": WEST_DETOUR, "bound": HD5["prove_route"](child, WEST_DETOUR)}
        observations[NAME(defender)] = replies
    assert "c3" in observations["d3"]
    return {"A_wall": "Hb7", "by_B_square": observations,
            "bound": 2 + max(policy["bound"] for replies in observations.values() for policy in replies.values())}


def main():
    assert not sys.flags.optimize
    stage107 = json.loads(TRANSFER["OUT"].read_text(encoding="utf-8"))
    prefix = stage107["history_after_repair"]
    family = {label: (layout, defenders) for label, layout, defenders in TRANSFER["arrival_families"](prefix)}
    layout, defenders = family["Vb5"]
    repaired = wall_for_all(layout, defenders, "Ha8")
    policies = {}
    for reply, trial, projected in grouped_replies(repaired, defenders):
        if reply == "Hc5":
            policies[reply] = verify_hc5(trial, projected)
        else:
            wall, route = ROUTES_AFTER_HA8.get(reply, ("Vb7", ORDINARY))
            policies[reply] = verify_grouped_route(trial, projected, wall, route)
    assert len(policies) == 76 and ROUTES_AFTER_HA8.keys() <= policies.keys()
    history = prefix + ["Vb5", "d4", "f5", "d3", "e5", "c3", "d5", "c4", "d4", "c5", "d3",
                        "Ha8", "Hc5", "Hb7", "c3", "c4", "b3", "b4", "b5", "b6", "b7",
                        "a7", "a8", "b8", "c8"]
    assert BASE["REPLAY"](history)[:4] == (CELL("b8"), CELL("c8"), 0, (1, 2))
    final_state = BASE["REPLAY"](history)
    assert CELL("c9") in RULES["movable"](*final_state[:2], RULES["closed"](final_state[4]))
    assert ACTIONS(final_state)["A-wins"] == "A-wins"
    bound = 2 + max(result["bound"] for result in policies.values())
    assert bound == 23
    count = sum(len(replies) for replies in policies["Hc5"]["by_B_square"].values())
    result = {"prefix": prefix, "arrival_wall": "Vb5", "A_first": "Ha8", "first_replies": policies,
              "hc5_branch_second_replies": count, "contact_example": history + ["c9"],
              "bound_from_turn_54": bound}
    (HERE / "110-seam-vb5-west-detour-check.json").write_text(json.dumps(result, indent=2) + "\n",
                                                           encoding="utf-8")
    print("Verified", len(policies), "first observations and", count,
          "exact replies after Hb7. Deadline", 54 + bound)


if __name__ == "__main__":
    main()

