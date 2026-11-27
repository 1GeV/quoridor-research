"""Compose the contact corridor and the remaining b6 arrival certificates."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
SPECIAL = run_path(str(HERE / "183-verify-d6-b6-b5-contact.py"))
ONE = run_path(str(HERE / "182-verify-d6-contact-one-early-wall.py"))
ACTIONS, CELL, REPLAY, load, RULES = (SPECIAL[key] for key in ("ACTIONS", "CELL", "REPLAY", "load", "RULES"))
OUT = HERE / "184-d6-f5-contact-composition-check.json"
B4, B5, B6, C4 = map(CELL, ("b4", "b5", "b6", "c4"))


def states_and_menus():
    arrival = load(ONE["OUT"].name)
    main = load(SPECIAL["OUTPUT"].name)
    state = REPLAY(main["history"])
    assert state[:4] == (B6, B5, 1, (3, 2))
    domain = ACTIONS(state)
    assert domain.keys() == main["policies"].keys() and not main["open"]
    assert arrival["missing_pawn_destinations"] == ["b4", "b5", "c4"]
    reference = state[4]

    # The zero-early-wall b5/b4 case plays b6. Its exact B menu supplies
    # the b4 one-wall states and the three no-wall defender destinations.
    zero_after_b6 = ACTIONS((B5, B4, 0, (3, 2), reference))["b6"]
    exact = ACTIONS(zero_after_b6)
    assert {k for k in exact if k[0] not in "HV"} == {"b3", "b5", "c4"}
    tasks = {f"b4/{label}": child for label, child in exact.items() if label[0] in "HV"}
    tasks.update({f"zero/{label}": child for label, child in exact.items() if label[0] not in "HV"})

    # With one placement already present and a B pawn on c4, legality is
    # tested on the ultimate board. B's position before the pawn move may
    # further constrain reachability, so this is a covering set.
    c4_walls = ACTIONS((B6, C4, 1, (3, 2), reference))
    tasks.update({f"c4/{label}": child for label, child in c4_walls.items() if label[0] in "HV"})
    q_checks = {"b4": 0, "b5": 0, "c4": 0}
    for (orientation, x, y), layout in RULES["wall_layouts"](reference):
        if B6 not in RULES["goal_component"](layout, 9):
            continue
        b_goal = RULES["goal_component"](layout, 1)
        label = orientation + chr(96 + x) + str(y)
        for name, q in (("b4", B4), ("b5", B5), ("c4", C4)):
            if q not in b_goal:
                continue
            entry = domain[label] if q == B5 else tasks[f"{name}/{label}"]
            assert entry == (B6, q, 0, (3, 1), layout)
            q_checks[name] += 1
    return arrival, main, tasks, q_checks


def main():
    assert sys.flags.optimize == 0
    arrival, contact, tasks, q_checks = states_and_menus()
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        proofs = load(OUT.name)["policies"] if OUT.exists() else {}
        targets = sys.argv[2:] or list(tasks)
        until = perf_counter() + 65
        for key in targets:
            if key in proofs:
                continue
            seconds = min(until - perf_counter(), 5)
            if seconds <= 0:
                break
            engine = SPECIAL["LIB"]["Adaptive"](seconds, 175000, 5000)
            try:
                proof = SPECIAL["discover"](tasks[key], engine, 3 if key.startswith("zero/") else 2)
            except SPECIAL["LIB"]["BudgetReached"]:
                proof = None
            if proof is not None:
                proofs[key] = proof
            else:
                print("Open", key, flush=True)
    else:
        assert not sys.argv[1:]
        saved = load(OUT.name)
        proofs = saved["policies"]
    counts = Counter()
    deadlines = {key: 66 + SPECIAL["check"](tasks[key], proof, counts)
                 for key, proof in sorted(proofs.items())}
    remaining = sorted(tasks.keys() - proofs.keys())
    two_spent = load(ONE["PARTIAL"]["OUTPUT"].name)
    assert two_spent["history"] == arrival["history"]
    inherited = max(arrival["last_wall_finish_by"], arrival["pawn_transfer_finish_by"],
                    two_spent["zero_stock_finish_by"], *contact["deadlines"].values(),
                    # The b5 pawn target with one wall is certified as if
                    # that wall arrived at half-turn 58 rather than 66.
                    max(finish for key, finish in contact["deadlines"].items() if key[0] in "HV") + 8)
    result = {"history": arrival["history"], "policies": proofs, "verification": dict(counts),
              "last_pawn_destinations_by_walls": q_checks, "open": remaining,
              "new_cases": len(proofs), "case_count": len(tasks),
              "latest_finish": None if remaining else max(inherited, *deadlines.values())}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Contact composition cases", len(proofs), "/", len(tasks), "remaining", remaining)
    print("Deadlines and checks", result["latest_finish"], dict(counts), q_checks)


if __name__ == "__main__":
    main()
