"""Try bounded local repairs only at failed checks in the reference transfer."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
EXACT = run_path(str(HERE / "120-verify-seam-exact-leaf-transfer.py"))
PRIOR, GRAPH, RULES, PROBE, SLOT, SLOT_MASK, PREFIX, B5, NAME, MASK = (
    EXACT[key] for key in ("PRIOR", "GRAPH", "RULES", "PROBE", "SLOT", "SLOT_MASK",
                           "PREFIX", "B5", "NAME", "MASK"))
read_json, overlay, compatible, feasible = (EXACT[key] for key in
    ("read_json", "overlay", "compatible", "feasible_leaf"))
OUT = HERE / "121-seam-local-alternate-routes-check.json"
BUDGET = 650


def with_hidden(board, pair):
    # V(b,8) at the virtual pass node may already appear in the reference.
    return tuple(sorted(set(board) | {SLOT[label] for label in pair}, key=RULES["wall_index"]))


def actual_squares(board, possible):
    if B5 not in RULES["goal_component"](board, 9):
        return set()
    return possible & RULES["goal_component"](board, 1)


def verify_alternate(board, possible, plan):
    wall, route = plan
    path = GRAPH["path_cells"](route)
    assert path[0] == B5
    if wall:
        board = PROBE["wall"](B5, board, possible, wall)
        assert board is not None
        GRAPH["check_cuts"](board, GRAPH["path_edges"](path), B5, possible)
        possible = GRAPH["project"](possible, B5, RULES["closed"](board))
    GRAPH["verify_finish"](board, path, possible, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(wall)


def certify(pair, setup, followup, budget, recorded=None):
    hidden = set(pair)
    mask = overlay(*(SLOT_MASK[wall] for wall in pair))
    repairs = {}
    read = set()
    bound = 0

    def check_alternate(location, board, possible):
        if not possible:
            return True
        if recorded is None:
            if budget["remaining"] <= 0:
                return False
            budget["remaining"] -= 1
            plan = PROBE["finish"](B5, board, frozenset(possible), 8)
            if plan is None:
                budget["failed"] += 1
                return False
        else:
            plan = recorded[location]["plan"]
            read.add(location)
        repairs[location] = {"plan": plan, "bound": verify_alternate(board, possible, plan)}
        return True

    def check_leaf(location, reference, possible, policy, entry):
        if feasible(entry, hidden, mask, Counter()):
            return policy["bound"]
        board = with_hidden(reference, pair)
        if check_alternate(location, board, actual_squares(board, possible)):
            return repairs[location]["bound"] if location in repairs else 0
        return None

    for reply, (board, possible, policy, entry) in setup.items():
        if not compatible(hidden, reply):
            continue
        if reply != "Ha7":
            current = check_leaf(reply, board, possible, policy, entry)
            if current is None:
                return None
        elif "Vb8" in hidden:
            current = check_leaf("Ha7/existing Vb8", *followup["pawn"])
            if current is None:
                return None
        elif not compatible(hidden, "Vb8"):
            board = with_hidden(board, pair)
            if not check_alternate("Ha7", board, actual_squares(board, possible)):
                return None
            current = repairs.get("Ha7", {"bound": 0})["bound"]
        else:
            current = 0
            for action, details in followup.items():
                if action != "pawn" and not compatible(hidden, action):
                    continue
                child = check_leaf(f"Ha7/{action}", *details)
                if child is None:
                    return None
                current = max(current, 2 + child)
        bound = max(bound, current)
    if recorded is not None:
        assert read == recorded.keys()
    return {"repairs": repairs, "wall_branch_bound_from_turn_54": 2 + bound}


def main():
    assert not sys.flags.optimize
    stage118 = read_json("118-seam-hidden-wall-family-check.json")
    stage120 = read_json("120-seam-exact-leaf-transfer-check.json")
    assert stage118["prefix"] == stage120["prefix"] == PREFIX
    state = PRIOR["STAGE118"]["BASE"]["REPLAY"](PREFIX)
    ref = state[4]
    defenders = {state[1]}
    for _ in range(4):
        defenders = {q for p in defenders for q in GRAPH["neighbors"](p, RULES["closed"](ref))}
    menu = stage118["B_wall_policy"]
    setup = {reply: (board, possible, menu[reply],
                     EXACT["leaf"](board, possible, menu[reply]) if reply != "Ha7" else None)
             for reply, board, possible in PROBE["replies"](B5, ref, defenders) if reply != "pawn"}
    board, possible, policy, _ = setup["Ha7"]
    guarded = GRAPH["add_wall"](board, "Vb8")
    followup = {
        reply: (board, possible, candidate, EXACT["leaf"](board, possible, candidate))
        for reply, board, possible in PROBE["replies"](B5, guarded, possible)
        for candidate in (policy["responses"][reply],)
    }
    pending = stage120["remaining_pairs"]
    if sys.argv[1:] == ["--generate"]:
        budget = Counter(remaining=BUDGET)
        results = {}
        for pair in pending:
            if not budget["remaining"]:
                break
            if result := certify(tuple(pair.split("/")), setup, followup, budget):
                results[pair] = result
        data = {"prefix": PREFIX, "new_wins": results, "route_searches": BUDGET - budget["remaining"],
                "failed_route_searches": budget["failed"]}
        OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        data = json.loads(OUT.read_text(encoding="utf-8"))
        assert data["prefix"] == PREFIX and data["new_wins"].keys() <= pending.keys()
        for pair, result in data["new_wins"].items():
            checked = certify(tuple(pair.split("/")), setup, followup, Counter(), result["repairs"])
            assert checked is not None
            assert checked["wall_branch_bound_from_turn_54"] == result["wall_branch_bound_from_turn_54"]
    results = data["new_wins"]
    bound = max(result["wall_branch_bound_from_turn_54"] for result in results.values())
    print(f"Verified {len(results)} additional pairs. Wall-branch bound {bound} half-turns.")
    print(f"Full-rule coverage {2215 + len(results)} of 3139 projected two-wall layouts.")


if __name__ == "__main__":
    main()

