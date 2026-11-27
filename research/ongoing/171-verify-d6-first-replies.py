"""Replay first certified replies at the d6/g4 predecessor."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
SEARCH = run_path(str(HERE / "169-verify-d5-adaptive-residual.py"))
OLD = SEARCH["PREVIOUS"]
ACTIONS, CELL, REPLAY, load = (OLD[name] for name in ("ACTIONS", "CELL", "REPLAY", "load"))
OUT = HERE / "171-d6-first-replies-check.json"
EARLY_CUTS = ("Hc5", "Hd5", "Vc4", "Hb7", "Hc7", "Hb8")


def main():
    assert sys.flags.optimize == 0
    target = load("170-d5-composition-check.json")
    history = target["history"][:-2]
    state = REPLAY(history)
    assert target["history"][-2:] == ["f4", "d5"]
    assert len(history) == 39 and state[:4] == (CELL("d6"), CELL("g4"), 1, (4, 5))
    menu = ACTIONS(state)
    pawn_replies = {key for key in menu if key[0] not in "HV"}
    assert pawn_replies == {"f4", "g3", "g5", "h4"}
    assert len(menu) == 95
    assert ACTIONS(menu["f4"])["d5"] == REPLAY(target["history"])
    target_state = REPLAY(target["history"])
    assert target_state[2] == 1 and target["latest_finish"] == 91
    target_menu = ACTIONS(target_state)
    commuting_replies = []
    for wall, after_wall in sorted(menu.items()):
        if wall in pawn_replies:
            continue
        after_d5 = ACTIONS(after_wall).get("d5")
        if after_d5 is None:
            continue
        after_f4 = ACTIONS(after_d5).get("f4")
        if after_f4 is None:
            continue
        assert target_menu[wall] == after_f4
        commuting_replies.append(wall)
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        proofs = load(OUT.name)["proofs"] if OUT.exists() else {}
        selected = sys.argv[2:] or sorted(pawn_replies - {"f4"}) + list(EARLY_CUTS)
        until = perf_counter() + 72
        for reply in selected:
            if reply == "f4" or reply in proofs:
                continue
            seconds = min(8, until - perf_counter())
            if seconds <= 0:
                break
            budget = SEARCH["Adaptive"](seconds, 350000, 20000)
            try:
                plan = budget.cover(menu[reply], 2, 10, root=True)
            except SEARCH["BudgetReached"]:
                plan = None
            if plan is None:
                print("Open", reply, budget.counts, flush=True)
                continue
            deadline = 40 + OLD["check"](menu[reply], plan, Counter())
            proofs[reply] = {"history": history + [reply], "policy": plan, "deadline": deadline}
            print("Solved", reply, plan.get("action", plan.get("finish")), deadline, flush=True)
    else:
        assert not sys.argv[1:]
        saved = load(OUT.name)
        proofs = saved["proofs"]
    counts = Counter()
    for name, record in sorted(proofs.items()):
        assert record["history"] == history + [name] and REPLAY(record["history"]) == menu[name]
        assert record["deadline"] == 40 + OLD["check"](menu[name], record["policy"], counts)
    remaining = sorted(menu.keys() - proofs.keys() - {"f4"})
    result = {"history": history, "B_legal_menu": sorted(menu), "proofs": proofs,
              "commuting_f4_after_W_and_d5": commuting_replies, "open_replies": remaining,
              "by_transposition": {"f4": 91}, "checks": dict(counts)}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Certified", len(proofs) + 1, "of", len(menu), "first replies.",
          len(commuting_replies), "commuting orders after a first wall.", dict(counts))


if __name__ == "__main__":
    main()
