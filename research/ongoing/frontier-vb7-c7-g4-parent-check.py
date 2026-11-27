"""Compose the checked c6 continuations and earlier preventive walls at c7."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "frontier-vb7-c6-g4-transpositions.py"))
P, REPLAY, LEGAL, read = (MODEL[key] for key in ("POLICY", "REPLAY", "LEGAL", "read"))


def main():
    assert not sys.flags.optimize
    scoped = read("frontier-vb7-c6-g4-transpositions-check.json")
    repairs = read("frontier-vb7-c6-g4-repairs-check.json")
    parent_history = scoped["parent_history"]
    assert repairs["parent_history"] == parent_history and repairs["c6_arrivals_scanned"] == 92
    expected = LEGAL(REPLAY(parent_history))
    assert scoped["arrivals_by_parent_reply"].keys() == expected.keys()
    known = {}
    for tail in ("", "-remaining"):
        for data in read(f"frontier-vb7-c7-prevent-double-cut{tail}-check.json"):
            if not data.get("proof"):
                continue
            reply = data["history"][-1]
            assert data["history"] == [*parent_history, reply]
            assert reply not in known
            bound, leaves = P["verify"](expected[reply], data["proof"])
            assert data["verified"] == [bound, leaves]
            known[reply] = {"action": data["action"], "bound_after_reply": bound}

    reference_file = HERE / "frontier-vb7-c6-contact-complete-check.json"
    family_bound = None
    family_history = None
    if reference_file.exists():
        result = read(reference_file.name)
        assert result["history"] == [*parent_history, "f4", "c6"]
        assert result["winner"] == "A" and result["all_replies"] == 94
        family = result["c4_family"]
        family_bound = family["half_turn_bound"]
        family_history = family["family_entry_history"]

    ready = {(p["arrival"], p["defense"]): p for p in repairs["newly_proved"]}
    conditional = {(p["arrival"], p["defense"]): p for p in repairs["awaiting_shared_c4_proof"]}
    waiting = []
    open_cases = []
    for reply, entry in scoped["arrivals_by_parent_reply"].items():
        if reply in known:
            continue
        gap_bounds = []
        unresolved = []
        pending = []
        for defense in entry["unresolved"]:
            key = reply, defense
            if key in ready:
                gap_bounds.append(ready[key]["bound"])
                continue
            if key not in conditional:
                unresolved.append(defense)
                continue
            if family_bound is None:
                pending.append(defense)
                continue
            resolution = conditional[key]
            board = LEGAL(LEGAL(expected[reply])["c6"])[defense]
            prepared = LEGAL(board)[resolution["action"]]
            options = LEGAL(prepared)
            routes = resolution["guarded_replies"]
            exits = resolution["family_transpositions"]
            shared = LEGAL(REPLAY(family_history))
            assert options.keys() == set(routes) | set(exits)
            assert set(routes).isdisjoint(exits)
            assert all(options[action] == shared[counterpart] for action, counterpart in exits.items())
            ranks = [P["verify"](options[action], route)[0] for action, route in routes.items()]
            gap_bounds.append(2 + max([4 + family_bound, *ranks]))

        if unresolved:
            open_cases.append({"reply": reply, "unresolved_c6_defenses": unresolved})
            continue
        if pending:
            waiting.append(reply)
            continue
        bound = max(entry["bound_over_covered"], 1 + max(gap_bounds, default=0))
        known[reply] = {"action": "c6", "bound_after_reply": 1 + bound}

    assert len(known) + len(waiting) + len(open_cases) == len(expected)
    report = {"parent": parent_history, "all_replies": len(expected),
              "covered": len(known), "max_half_turns_over_covered": 1 + max(
                  item["bound_after_reply"] for item in known.values()),
              "new_family_verified": family_bound is not None,
              "pending_shared_certificate": sorted(waiting),
              "open": open_cases, "proof_by_reply": known}
    destination = HERE / "frontier-vb7-c7-g4-parent-check.json"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(destination)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("parent", "proof_by_reply")}, indent=2))


if __name__ == "__main__":
    main()
