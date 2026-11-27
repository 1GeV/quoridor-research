"""Verify the H(d,5) one-wall seam arrival and exact pawn-contact repair."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE / "107-verify-seam-one-wall-transfer.py"))
BASE = TRANSFER["BASE"]
GRAPH = TRANSFER["GRAPH"]
RULES = TRANSFER["RULES"]
CELL, NAME = TRANSFER["CELL"], TRANSFER["NAME"]
ACTIONS = BASE["ACTIONS"]
DETOUR = "b5 b4 b3 c3 c4 c5 c6 c7 c8 c9"
FRONTIER_REPAIR = "Vb8"


def prove_route(state, route):
    a, defender, turn, reserves, layout = state
    cells = GRAPH["path_cells"](route)
    assert turn == 0 and cells[0] == a
    GRAPH["verify_finish"](layout, cells, {defender}, b_has_walls=reserves[1] > 0)
    return 2 * len(cells) - 3


def prove_exchange(state, move, route, exception=None, continuation=None):
    after = ACTIONS(state)[move]
    assert isinstance(after, tuple)
    replies = ACTIONS(after)
    result = {}
    for reply, child in replies.items():
        assert isinstance(child, tuple)
        if reply == exception:
            result[reply] = continuation(child)
        else:
            result[reply] = {"route": route, "bound": prove_route(child, route)}
    assert result and (exception is None or exception in result)
    return {"A_action": move, "B_replies": result,
            "bound": 2 + max(policy["bound"] for policy in result.values())}


def d3_contact(state):
    a, defender = state[:2]
    assert defender == CELL("d3") and a in {CELL("b5"), CELL("b3")}
    route = "b5 b6 c6 c7 c8 c9" if a == CELL("b5") else "b3 b4 b5 b6 c6 c7 c8 c9"
    return prove_exchange(state, "Hc3", route)


def d5_contact(state):
    assert state[:2] == (CELL("b5"), CELL("d5"))

    def from_b4(child):
        assert child[:2] == (CELL("b4"), CELL("d4"))
        return prove_exchange(child, "b3", "b3 c3 c4 c5 c6 c7 c8 c9", "d3", d3_contact)

    return prove_exchange(state, "b4", "b4 b3 c3 c4 c5 c6 c7 c8 c9", "d4", from_b4)


def main():
    assert not sys.flags.optimize
    earlier = json.loads(TRANSFER["OUT"].read_text(encoding="utf-8"))
    prefix = earlier["history_after_repair"]
    assert earlier["summary"]["unresolved"]["Hd5"] == ["Ha7"]
    family = {name: (layout, defenders) for name, layout, defenders in TRANSFER["arrival_families"](prefix)}
    layout, defenders = family["Hd5"]
    with_ha7 = {name: (trial, projected) for name, trial, projected in
                BASE["defender_observations"](layout, defenders)}["Ha7"]
    layout, defenders = with_ha7
    guarded = BASE["legal_wall"](layout, defenders, FRONTIER_REPAIR)
    proof = {}
    examples = {}
    for reply, child, projected in BASE["defender_observations"](guarded, defenders):
        preferred = (BASE["SECOND"].get(reply, BASE["SECOND_DEFAULT"]),)
        if reply == "Vb4":
            by_square = {}
            for defender in sorted(projected):
                name = NAME(defender)
                if name in {"d3", "d5"}:
                    walks = {
                        "d3": ("f5", "e5", "d5", "d4", "d3"),
                        "d5": ("f3", "f4", "f5", "e5", "d5"),
                    }
                    approach = ["Hd5", "d4"]
                    for b_move, a_move in zip(walks[name], ("d3", "c3", "c4", "c5")):
                        approach.extend((b_move, a_move))
                    approach.append(walks[name][-1])
                    history = prefix + approach + ["b5", "Ha7", FRONTIER_REPAIR, "Vb4"]
                    state = BASE["REPLAY"](history)
                    assert state == (CELL("b5"), defender, 0, (2, 1), child) and len(history) == 58
                    examples[name] = history
                    by_square[name] = d3_contact(state) if name == "d3" else d5_contact(state)
                else:
                    leaf = TRANSFER["direct"](child, {defender}, (*preferred, (None, DETOUR)))
                    assert leaf is not None, name
                    assert TRANSFER["verify"](child, {defender}, leaf) == leaf["bound"]
                    by_square[name] = leaf
            assert set(by_square) == set(map(NAME, projected)) and set(examples) == {"d3", "d5"}
            proof[reply] = {"by_B_square": by_square, "bound": max(row["bound"] for row in by_square.values())}
        else:
            leaf = TRANSFER["direct"](child, projected, preferred)
            assert leaf is not None, reply
            assert TRANSFER["verify"](child, projected, leaf) == leaf["bound"]
            proof[reply] = leaf
    bound = max(4 + max(leaf["bound"] for leaf in proof.values()),
                earlier["layouts"]["Hd5"]["bound_for_covered_replies"])
    assert len(proof) == 72
    report = {"prefix": prefix, "illustrative_histories": examples, "first_A_repair": FRONTIER_REPAIR,
              "replies_after_A_repair": proof, "bound_from_turn_54": bound}
    (HERE / "109-seam-hd5-contact-repair-check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("H(d,5) through half-turn 54 is covered. Win by half-turn", 54 + bound)


if __name__ == "__main__":
    main()

