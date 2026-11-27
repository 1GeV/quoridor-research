"""Repair c6 leaves with both route constraints or a transposition to the c4 family."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE / "frontier-vb7-c6-g4-transpositions.py"))
POLICY = PARENT["POLICY"]
REPLAY, LEGAL, read = (PARENT[name] for name in ("REPLAY", "LEGAL", "read"))


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    suffix = "-partial" if args.partial else ""
    arrivals = read(f"frontier-vb7-c6-g4-transpositions{suffix}-check.json")

    rebuild = run_path(str(HERE / "frontier-vb7-c4-after-double-cut.py"))["rebuild"]
    history, c4, reply_pairs, first_replies = rebuild()
    after_prepare = LEGAL(REPLAY(history))
    assert (len(c4), reply_pairs, len(after_prepare)) == (3306, 6603, first_replies)
    into_family = {position: move for move, position in after_prepare.items()}
    assert len(into_family) == first_replies
    reference = HERE / "frontier-vb7-c6-contact-complete-check.json"
    family_bound = None
    if reference.exists():
        completed = read(reference.name)["c4_family"]
        assert completed["family_entry_history"] == history and completed["winner"] == "A"
        assert (completed["starting_positions"], completed["reply_pairs"]) == (len(c4), reply_pairs)
        family_bound = completed["half_turn_bound"]

    remaining, available, wait_for_family = Counter(), [], []
    for move, entry in arrivals["arrivals_by_parent_reply"].items():
        root = REPLAY([*arrivals["parent_history"], move, "c6"])
        defenses = LEGAL(root)
        for defense in entry["unresolved"]:
            position = defenses[defense]
            if position == "B-wins":
                remaining[defense] += 1
                continue
            direct = POLICY["CONTACT"]["find_leaf"](position, both_routes=True)
            if direct:
                bound, _ = POLICY["verify"](position, direct)
                available.append({"arrival": move, "defense": defense, "bound": bound, "proof": direct})
                continue

            # The two B placements can appear in either order around c6.
            if "Vb5" not in (move, defense) or "Vc5" not in LEGAL(position):
                remaining[defense] += 1
                continue
            prepared = LEGAL(position)["Vc5"]
            answers = LEGAL(prepared)
            exits, routes = {}, {}
            route_bound = 0
            for action, answer in answers.items():
                if answer == "B-wins":
                    break
                if answer in into_family:
                    exits[action] = into_family[answer]
                    continue
                finish = POLICY["leaf"](answer)
                if finish is None:
                    finish = POLICY["CONTACT"]["find_leaf"](answer, both_routes=True)
                if finish is None:
                    break
                route_bound = max(route_bound, POLICY["verify"](answer, finish)[0])
                routes[action] = finish
            else:
                assert set(routes) | set(exits) == answers.keys()
                repair = {"arrival": move, "defense": defense, "action": "Vc5",
                          "guarded_replies": routes, "family_transpositions": exits}
                if exits and family_bound is None:
                    wait_for_family.append(repair)
                else:
                    bound = max(route_bound, 4 + family_bound if exits else 0)
                    available.append({**repair, "bound": 2 + bound})
                continue
            remaining[defense] += 1

    result = {"parent_history": arrivals["parent_history"],
              "c6_arrivals_scanned": arrivals["c6_arrivals"],
              "independent_c4_family_bound": family_bound,
              "newly_proved": available,
              "awaiting_shared_c4_proof": wait_for_family,
              "unresolved_after_repairs": dict(remaining)}
    output = HERE / f"frontier-vb7-c6-g4-repairs{suffix}-check.json"
    temp = output.with_suffix(".tmp")
    temp.write_text(json.dumps(result) + "\n", encoding="utf-8")
    temp.replace(output)
    print(json.dumps({"newly_proved": len(available),
                      "awaiting_shared_c4_proof": len(wait_for_family),
                      "remaining": remaining}, indent=2))


if __name__ == "__main__":
    main()
