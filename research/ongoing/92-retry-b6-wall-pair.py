"""Transfer the verified b7 policy to the preceding B turn after b6."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOF = run_path(str(HERE / "89-check-after-c7-projected-finishes.py"))
ACTIONS = ROOF["ACTIONS"]
CELL = ROOF["CELL"]
EDGE = ROOF["EDGE"]
REPLAY = ROOF["REPLAY"]
VERIFY_ROUTE = run_path(str(HERE / "91-b7-contact-projection.py"))["verify_route"]
REF = ROOF["REF"]
COMPATIBLE = REF["compatible"]

FORK_EDGES = frozenset(EDGE(CELL(a), CELL(b)) for a, b in
                       (("b7", "b8"), ("b8", "b9"), ("a8", "a9"),
                        ("c8", "c9"), ("b8", "a8"), ("b8", "c8")))


def load(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8-sig"))


def put_wall(state, label):
    a, b, turn, stocks, layout = state
    assert turn == 0 and stocks[0] > 0
    slot = REF["parse_wall"](label)
    if not COMPATIBLE(slot, layout):
        return None
    after = tuple(sorted((*layout, slot), key=REF["wall_index"]))
    if (a not in REF["goal_component"](after, 9)
            or b not in REF["goal_component"](after, 1)):
        return None
    return a, b, 1, (stocks[0] - 1, stocks[1]), after


def pawn(state, dest):
    a, b, turn, stock, layout = state
    assert turn == 0
    if dest in REF["movable"](a, b, REF["closed"](layout)) and dest[1] != 9:
        return dest, b, 1, stock, layout
    return None


def route_plan(state, path, wall):
    position = put_wall(state, wall) if wall is not None else state
    route = tuple(map(CELL, path.split()))
    if position is None or not VERIFY_ROUTE(position, route):
        return None
    return (2 * (len(route) - 1) - 1 + 2 * int(wall is not None), wall, path)


def fixed_templates(state, previous_reply, fixed_repairs, transferred_wall=None):
    # The core from Stage 86 applies to any board satisfying its five open
    # edges, with b7-b8 also open and H(d,8) already present.
    a, b, turn, _, layout = state
    assert (a, turn) == (CELL("b7"), 0)
    if (3 <= b[1] <= 6 and REF["parse_wall"]("Hd8") in layout
            and not (FORK_EDGES & REF["closed"](layout))):
        return 5, "b8-fork"
    candidates = list(fixed_repairs.get(previous_reply, ()))
    if transferred_wall is not None:
        candidates.extend(option for option in fixed_repairs.get(transferred_wall, ())
                          if option not in candidates)
    for wall, path in candidates:
        result = route_plan(state, path, wall)
        if result is not None:
            return result
    for path in ("b7 b8 b9", "b7 a7 a8 a9", "b7 c7 c8 c9",
                 "b7 b8 c8 c9", "b7 b8 a8 a9"):
        result = route_plan(state, path, None)
        if result is not None:
            return result
    return None


def c8_plan(state):
    chosen = pawn(state, CELL("c8"))
    if chosen is None:
        return None
    responses = {}
    for reply, after in ACTIONS(chosen).items():
        if not isinstance(after, tuple):
            return None
        for path, wall in (("c8 c9", None), ("c8 b8 a8 a9", None),
                           ("c8 b8 b9", None), ("c8 b8 a8 a9", "Va8")):
            result = route_plan(after, path, wall)
            if result is not None:
                responses[reply] = result
                break
        else:
            return None
    assert responses
    return 2 + max(p[0] for p in responses.values()), "c8", responses

def c7_plan(state):
    chosen = pawn(state, CELL("c7"))
    if chosen is None:
        return None
    responses = {}
    for reply, after in ACTIONS(chosen).items():
        if not isinstance(after, tuple):
            return None
        for path, wall in (("c7 c8 c9", None), ("c7 c8 c9", "Ha8"),
                           ("c7 c8 b8 a8 a9", None),
                           ("c7 b7 a7 a8 b8 c8 c9", None),
                           ("c7 b7 a7 a8 b8 c8 c9", "Hb5"),
                           ("c7 b7 b8 c8 c9", "Hc5")):
            result = route_plan(after, path, wall)
            if result is not None:
                responses[reply] = result
                break
        else:
            extended = c8_plan(after)
            if extended is None:
                return None
            responses[reply] = extended
    assert responses
    return 2 + max(p[0] for p in responses.values()), "c7", responses


def lift_one_b_turn(frontier_proof, fixed_repairs, retry_only=None):
    prefix = frontier_proof["history"]
    assert prefix[-3:] == ["b6", "b4", "b7"]
    root = REPLAY(prefix[:-2])
    assert root[:4] == (CELL("b6"), CELL("c4"), 1, (4, 5))
    accepted, unproved = {}, {}
    tested_b7_children = 0
    for reply, after in ACTIONS(root).items():
        assert isinstance(after, tuple)
        if retry_only is not None and reply not in retry_only:
            continue
        b7 = pawn(after, CELL("b7"))
        if b7 is None:
            unproved[reply] = "b7 illegal"
            continue
        candidates = {}
        for b7_reply, after_b7 in ACTIONS(b7).items():
            assert isinstance(after_b7, tuple)
            tested_b7_children += 1
            summary = fixed_templates(after_b7, b7_reply, fixed_repairs, reply)
            if summary is None:
                summary = c7_plan(after_b7)
            if summary is None:
                for extra_path, extra_repair in (
                    ("b7 a7 a8 b8 c8 c9", "Hb7"),
                    ("b7 b8 c8 c9", "Hc7"),
                    ("b7 a7 a8 b8 c8 c9", "Hb4"),
                    ("b7 b6 c6 c7 c8 c9", "Hb4"),
                    ("b7 a7 a8 b8 c8 c9", "Hb5"),
                    ("b7 b6 c6 c7 c8 c9", "Hc5"),
                ):
                    summary = route_plan(after_b7, extra_path, extra_repair)
                    if summary is not None:
                        break
            if summary is None:
                unproved[reply] = {"b7_reply_outside_policy": b7_reply}
                break
            candidates[b7_reply] = summary
        else:
            accepted[reply] = {"bound_from_after_B_reply": 2 + max(p[0] for p in candidates.values()),
                               "policy_after_A_b7": candidates}
    return {"branch": frontier_proof["initial_branch"], "history": prefix[:-2],
            "covered": accepted, "unproved": unproved, "tested_b7_children": tested_b7_children}


def main():
    assert not sys.flags.optimize
    results = []
    prior = {report["branch"]: report for report in load("91-b6-b7-policy-transfer-contact-check.json")}
    for record in load("89-b7-full-frontier-check.json"):
        templates = {
            "Vb7": [("Va7", "b7 b8 b9")],
            "Vb8": [("Va7", "b7 b8 b9"), ("Hc7", "b7 b8 b9")],
        }
        for repair_entry in load("88-b7-short-fixed-repair-replay.json"):
            for plan in repair_entry["verified_policies"]:
                template = plan["first_A_wall"], " ".join(plan["route"])
                options = templates.setdefault(repair_entry["history"][-1], [])
                if template not in options:
                    options.append(template)
        baseline = prior[record["initial_branch"]]
        if record["initial_branch"] == "Vc7":
            results.append(baseline)
            continue
        improved = lift_one_b_turn(record, templates, baseline["unproved"])
        result = {**improved, "covered": {**baseline["covered"], **improved["covered"]}}
        result["tested_b7_children"] += baseline["tested_b7_children"]
        results.append(result)
        print(result["branch"], "covered", len(result["covered"]),
              "unproved", len(result["unproved"]), "tested_b7_children", result["tested_b7_children"],
              "summary", Counter(str(w) for w in result["unproved"].values()), flush=True)
    (HERE / "92-b6-b7-policy-transfer-wall-pair-check.json").write_text(
        json.dumps(results, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
