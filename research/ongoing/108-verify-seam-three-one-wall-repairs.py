"""Verify the Stage 108 repairs for three early walls after a seam arrival."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE / "107-verify-seam-one-wall-transfer.py"))
BASE = TRANSFER["BASE"]
CENTER = TRANSFER["CENTER"]
DETOUR = "b5 b4 b3 c3 c4 c5 c6 c7 c8 c9"
PARTITION = frozenset(map(TRANSFER["CELL"], ("d7", "e6", "e8", "f7")))


def show_squares(defenders):
    return sorted(map(TRANSFER["NAME"], defenders))


def policy_after_ha7(label, layout, defenders):
    wall = "Vb8" if label == "Vd5" else "Hc5"
    repaired = BASE["legal_wall"](layout, defenders, wall)
    replies = {}
    for reply, child, projected in BASE["defender_observations"](repaired, defenders):
        if label == "Vd5" and reply == "Vb4":
            assert PARTITION <= projected
            near = projected & PARTITION
            other = projected - near
            near_policy = BASE["verify_plan"](child, near, ("Vb6", DETOUR))
            rest = {}
            for defender in sorted(other):
                singleton = {defender}
                plan = TRANSFER["direct"](child, singleton, (BASE["SECOND_DEFAULT"], (None, DETOUR), ("Vb6", DETOUR)))
                assert plan is not None, (label, reply, show_squares(singleton))
                assert TRANSFER["verify"](child, singleton, plan) == plan["bound"]
                rest[TRANSFER["NAME"](defender)] = plan
            result = {"split": show_squares(near), "in_split": near_policy, "outside_split": rest,
                      "bound": max(near_policy["bound"], *(p["bound"] for p in rest.values()))}
        else:
            preferred = (BASE["SECOND"].get(reply, BASE["SECOND_DEFAULT"]),
                         ("Vb8", CENTER), ("Hb8", TRANSFER["OTHER_ROUTE"]),
                         (None, TRANSFER["OTHER_ROUTE"]))
            result = TRANSFER["direct"](child, projected, preferred)
            if result is None:
                assert label == "Vd5"
                separate = {}
                for defender in sorted(projected):
                    singleton = {defender}
                    plan = TRANSFER["direct"](child, singleton, preferred)
                    assert plan is not None, (label, reply, show_squares(singleton))
                    assert TRANSFER["verify"](child, singleton, plan) == plan["bound"]
                    separate[TRANSFER["NAME"](defender)] = plan
                assert separate.keys() == set(show_squares(projected))
                result = {"by_B_square": separate, "bound": max(p["bound"] for p in separate.values())}
            else:
                assert TRANSFER["verify"](child, projected, result) == result["bound"]
        replies[reply] = result
    return {"A_wall": wall, "replies": replies,
            "bound_from_turn_56": 2 + max(result["bound"] for result in replies.values())}


def main():
    assert not sys.flags.optimize
    earlier = json.loads(TRANSFER["OUT"].read_text(encoding="utf-8"))
    prefix = earlier["history_after_repair"]
    families = {label: (layout, defenders) for label, layout, defenders
                in TRANSFER["arrival_families"](prefix)}
    completed = {}
    for label in ("Hd7", "Vd6", "Vd5"):
        layout, defenders = families[label]
        assert earlier["summary"]["unresolved"][label] == ["Ha7"]
        after_b5 = {action: (child, projected) for action, child, projected
                    in BASE["defender_observations"](layout, defenders)}
        result = policy_after_ha7(label, *after_b5["Ha7"])
        example = prefix + [label, "d4", "e4", "d3", "f4", "c3", "e4",
                            "c4", "f4", "c5", "e4", "b5", "Ha7", result["A_wall"]]
        assert len(example) == 57
        state = BASE["REPLAY"](example)
        assert state[4] == BASE["legal_wall"](*after_b5["Ha7"], result["A_wall"])
        result["history_through_repair"] = example
        result["bound_from_turn_54"] = max(earlier["layouts"][label]["bound_for_covered_replies"],
                                            2 + result["bound_from_turn_56"])
        completed[label] = result
    bounds = {label: value["bound_from_turn_54"] for label, value in completed.items()}
    counts = {label: len(value["replies"]) for label, value in completed.items()}
    unresolved = sorted(earlier["summary"]["unresolved"].keys() - completed.keys())
    report = {"prefix": prefix, "repaired": completed, "second_reply_counts": counts,
              "bounds_from_turn_54": bounds, "remaining_one_wall_layouts": unresolved,
              "one_wall_layouts_covered": earlier["summary"]["covered"] + len(completed)}
    (HERE / "108-seam-three-one-wall-repairs-check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Covered", report["one_wall_layouts_covered"], "of 82 layouts. Repairs:", bounds, counts)
    print("Remaining:", unresolved)


if __name__ == "__main__":
    main()

