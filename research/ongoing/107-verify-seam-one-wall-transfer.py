"""Classify exactly-one-wall seam arrivals by replaying a finite route-policy family."""
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "106-verify-seam-pawn-approach-win.py"))
GRAPH = BASE["BASE"]
RULES, CELL, NAME, B5 = (BASE[key] for key in ("RULES", "CELL", "NAME", "B5"))
C5 = CELL("c5")
CENTER, WEST, SHAFT, VIA_C5, VIA_C6 = (BASE[k] for k in ("CENTER", "WEST", "SHAFT", "C5", "C6"))
OUT = HERE / "107-seam-one-wall-transfer-check.json"
OTHER_ROUTE = "b5 b6 b7 c7 c8 b8 a8 a9"

TEMPLATES = tuple(dict.fromkeys((
    *BASE["FIRST"].values(), BASE["FIRST_DEFAULT"], *BASE["SECOND"].values(), BASE["SECOND_DEFAULT"],
    ("Vb8", CENTER), ("Va7", VIA_C6), ("Ha8", CENTER), ("Vb8", VIA_C6), (None, WEST),
    ("Ha7", OTHER_ROUTE), (None, OTHER_ROUTE), ("Hb7", CENTER),
    (None, "b5 b6 b7 a7 a8 b8 c8 c9"), (None, VIA_C6),
)))
PARTITION_SQUARES = frozenset(map(CELL, ("c3", "d3", "d4", "d5")))


@lru_cache(maxsize=4096)
def attempt(layout, defenders, template):
    try:
        return BASE["verify_plan"](layout, defenders, template)["bound"]
    except AssertionError:
        return None


def direct(layout, defenders, preferred):
    for template in dict.fromkeys((*preferred, *TEMPLATES)):
        bound = attempt(layout, frozenset(defenders), template)
        if bound is not None:
            return {"kind": "route", "template": list(template), "bound": bound}
    return None


def repaired(layout, defenders):
    try:
        child = BASE["legal_wall"](layout, defenders, "Vb8")
    except AssertionError:
        return None
    branches = {}
    for reply, trial, projected in BASE["defender_observations"](child, defenders):
        proof = direct(trial, projected, (BASE["SECOND"].get(reply, BASE["SECOND_DEFAULT"]),))
        if proof is None and reply == "Vd5":
            parts = {
                "near": projected & PARTITION_SQUARES,
                "far": projected - PARTITION_SQUARES,
            }
            plans = {}
            for key, branch in parts.items():
                if branch:
                    option = BASE["SECOND_DEFAULT"] if key == "near" else (None, VIA_C5)
                    checked = direct(trial, branch, (option,))
                    if not checked:
                        break
                    plans[key] = checked
            else:
                proof = {"kind": "pawn split", "branches": plans,
                         "bound": max(plan["bound"] for plan in plans.values())}
        if proof is None:
            return None
        branches[reply] = proof
    return {"kind": "repair", "branches": branches,
            "bound": 2 + max(proof["bound"] for proof in branches.values())}


def verify(layout, defenders, proof):
    kind = proof["kind"]
    if kind == "route":
        return BASE["verify_plan"](layout, defenders, proof["template"])["bound"]
    if kind == "repair":
        layout = BASE["legal_wall"](layout, defenders, "Vb8")
        observed = {reply: (trial, projected) for reply, trial, projected
                    in BASE["defender_observations"](layout, defenders)}
        assert observed.keys() == proof["branches"].keys()
        return 2 + max(verify(*observed[key], branch) for key, branch in proof["branches"].items())
    assert kind == "pawn split"
    partitions = {"near": defenders & PARTITION_SQUARES, "far": defenders - PARTITION_SQUARES}
    assert {key for key, part in partitions.items() if part} == proof["branches"].keys()
    return max(verify(layout, partitions[key], branch) for key, branch in proof["branches"].items())


def arrival_families(prefix):
    repair = BASE["REPLAY"](prefix)
    layout = repair[4]
    closed = RULES["closed"](layout)
    endpoints = {repair[1]}
    for _ in range(5):
        endpoints = {q for square in endpoints for q in GRAPH["neighbors"](square, closed)}
    assert len(endpoints) == 17 and not endpoints & {C5, B5}
    assert all(square[1] > 1 for square in endpoints)
    for slot, child in RULES["wall_layouts"](layout):
        if C5 in RULES["goal_component"](child, 9):
            defenders = endpoints & RULES["goal_component"](child, 1)
            if defenders:
                yield slot[0] + NAME(slot[1:]), child, defenders


def can_complete_guard(label, layout, defenders):
    missing = {"Ha7": "Hb8", "Hb8": "Ha7"}.get(label)
    if missing is None:
        return False
    completed = GRAPH["add_wall"](layout, missing)
    assert C5 in RULES["goal_component"](completed, 9)
    assert defenders <= RULES["goal_component"](completed, 1)
    return True


def generate(prefix):
    results = {}
    for label, layout, defenders in arrival_families(prefix):
        if can_complete_guard(label, layout, defenders):
            results[label] = {"method": "Stage 104", "bound": 25}
            continue
        if B5 not in GRAPH["neighbors"](C5, RULES["closed"](layout)):
            results[label] = {"method": "b5 unavailable"}
            continue
        branches, open_replies = {}, []
        for reply, child, projected in BASE["defender_observations"](layout, defenders):
            preferred = (BASE["FIRST"].get(reply, BASE["FIRST_DEFAULT"]),
                         BASE["FIRST"].get(label, BASE["FIRST_DEFAULT"]))
            proof = direct(child, projected, preferred)
            if proof is None and reply == "Ha7":
                proof = repaired(child, projected)
            if proof is None:
                open_replies.append(reply)
            else:
                branches[reply] = proof
        bound = 2 + max(proof["bound"] for proof in branches.values())
        results[label] = {"method": "b5", "bound_for_covered_replies": bound,
                          "open_replies": open_replies, "branches": branches}
    return {"history_after_repair": prefix, "layouts": results}


def replay(result):
    exact = {label: (layout, defenders) for label, layout, defenders
             in arrival_families(result["history_after_repair"])}
    assert exact.keys() == result["layouts"].keys()
    unresolved = {}
    bounds = []
    checked = 0
    for label, record in result["layouts"].items():
        layout, defenders = exact[label]
        if record["method"] == "Stage 104":
            assert can_complete_guard(label, layout, defenders) and record["bound"] == 25
            bounds.append(25)
        elif record["method"] == "b5 unavailable":
            assert B5 not in GRAPH["neighbors"](C5, RULES["closed"](layout))
            unresolved[label] = ["b5 unavailable"]
        else:
            assert record["method"] == "b5" and B5 in GRAPH["neighbors"](C5, RULES["closed"](layout))
            observations = {reply: (child, projected) for reply, child, projected
                            in BASE["defender_observations"](layout, defenders)}
            branches = record["branches"]
            assert set(observations) - branches.keys() == set(record["open_replies"])
            bound = 2 + max(verify(*observations[reply], proof) for reply, proof in branches.items())
            assert bound == record["bound_for_covered_replies"]
            checked += len(branches)
            if record["open_replies"]:
                unresolved[label] = record["open_replies"]
            else:
                bounds.append(bound)
    return {"layouts": len(exact), "covered": len(bounds), "bound": max(bounds),
            "verified_first_replies": checked, "unresolved": unresolved}


def main():
    assert not sys.flags.optimize
    prior = json.loads((HERE / "103-seam-guarded-continuation-check.json").read_text(encoding="utf-8"))
    if sys.argv[1:] == ["--generate"]:
        result = generate(prior["prefix"])
        result["summary"] = replay(result)
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        result = json.loads(OUT.read_text(encoding="utf-8"))
        assert result["history_after_repair"] == prior["prefix"]
        assert replay(result) == result["summary"]
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()

