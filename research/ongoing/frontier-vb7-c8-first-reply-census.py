"""Compose complete plans for B's first replies after A's Vc7."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
LEGAL, REPLAY, G = ADAPT["LEGAL"], ADAPT["REPLAY"], ADAPT["GUARDS"]


def read(name):
    path = HERE / name
    return json.loads(path.read_text("utf-8")) if path.exists() else None


def main():
    assert not sys.flags.optimize
    funnel = read("frontier-vb7-c8-funnel.json")
    base = funnel["history"]
    census = read("frontier-vb7-c7-pair-census.json")
    assert census["history"] == base
    expected = LEGAL(REPLAY(base))
    assert len(expected) == 92 and expected.keys() == census["by_first"].keys()
    known = {}

    def record(first, action, bound, reference):
        if first not in known or bound < known[first]["bound_after_B_reply"]:
            known[first] = {"action": action, "bound_after_B_reply": bound, "source": reference}

    for first, row in census["by_first"].items():
        if not row["unresolved"]:
            children = LEGAL(LEGAL(expected[first])["c7"])
            bounds = [census["proofs"][first + "/" + second]["bound_from_A"] for second in children]
            assert len(bounds) == row["verified"] == row["total"]
            record(first, "c7", 2 + max(bounds), "proof census and two-reply transpositions")

    special = None
    for path in sorted(HERE.glob("frontier-vb7-c8-preemptive-*-check.json")):
        data = read(path.name)
        first = data["history"][-1]
        preparation = data["preparation"]
        assert data["history"] == [*base, first]
        if data["uncovered"]:
            if (first, preparation) == ("Vb5", "Vc5"):
                special = data
            continue
        proof = {"action": preparation, "replies": {r: p["proof"] for r, p in data["verified"].items()}}
        bound, leaves = G["verify"](expected[first], proof)
        assert [bound, leaves] == data["win"]
        record(first, preparation, bound, path.name)

    attempted = {}
    if special:
        first = "Vb5"
        after_prep = LEGAL(expected[first])["Vc5"]
        children = LEGAL(after_prep)
        all_after_prep = {}
        for reply, item in special["verified"].items():
            checked, _ = G["verify"](children[reply], item["proof"])
            assert checked == item["verified"][0]
            all_after_prep[reply] = checked
        family_prefix = "slice-c7-vb5-h4-family-certificate.json.proof-summary"
        family = read(family_prefix + "-native-verification.json")
        if family:
            summary, = read(family_prefix + ".json")
            assert family["family_entry_history"] == summary["history"] == [
                *base, first, "c7", "h3", "Vc5"]
            assert family["winner"] == "A" and family["certified_stock"] == [0, 4]
            assert family["seed_walls"] == summary["seedWalls"]
            assert family["starting_positions"] == len(family["seed_walls"]) == summary["seedCount"]
            assert family["reply_pairs"] == 2 * family["starting_positions"]
            assert family["full_rule_states"] == summary["certificate"]["rows"]
            assert family["layout_groups"] == summary["certificate"]["groups"]
            assert family["terminal_edges"] == summary["certificate"]["terminalEdges"]
        main_early = read("frontier-vb7-c7-early-vb5-complete-check.json")
        for reply in special["uncovered"]:
            current = LEGAL(children[reply]).get("c7")
            if current is None:
                continue
            if reply == "g4" and main_early:
                reference = REPLAY([*main_early["history"], main_early["action"]])
                assert current == reference
                all_after_prep[reply] = 1 + main_early["repair_replay"]["half_turn_bound"]
            elif len(reply) == 3 and family and reply in family["seed_walls"]:
                reference = REPLAY([*base, first, "c7", reply, "Vc5"])
                assert current == reference
                all_after_prep[reply] = 1 + family["half_turn_bound"]
        assert len(children) == special["all_replies"]
        pending = sorted(set(children) - all_after_prep.keys())
        attempted = {"preparation": "Vc5", "covered": len(all_after_prep), "uncovered": pending}
        if not pending:
            record(first, "Vc5", 2 + max(all_after_prep.values()), "c7 main and family replays")

    omitted = sorted(expected.keys() - known.keys())
    from_roof = None
    if not omitted:
        roof = base[:-4]
        assert base[-4:] == ["Vb7", "c8", "Hb8", "Vc7"]
        start = REPLAY([*roof, "Vb7"])
        responses = LEGAL(LEGAL(start)["c8"])
        assert set(responses) - {"Hb8"} == set(funnel["c8_immediate_finish_replies"])
        assert LEGAL(responses["Hb8"])["Vc7"] == REPLAY(base)
        assert all("A-wins" in LEGAL(value) for key, value in responses.items() if key != "Hb8")
        from_roof = 4 + max(proof["bound_after_B_reply"] for proof in known.values())
    report = {"history": base, "first_replies": len(expected), "fully_verified": len(known),
              "unresolved": omitted, "preemptive_Vb5": attempted,
              "win_bound_from_after_Vb7": from_roof, "certainty": known}
    target = HERE / "frontier-vb7-c8-first-reply-census-check.json"
    staging = target.with_suffix(".tmp")
    staging.write_text(json.dumps(report, indent=2) + "\n", "utf-8")
    staging.replace(target)
    print(json.dumps({key: value for key, value in report.items() if key not in ("history", "certainty")}))


if __name__ == "__main__":
    main()
