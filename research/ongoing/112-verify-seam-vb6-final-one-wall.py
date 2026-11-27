"""Verify the last one-wall seam arrival, with V(b,6) played early by B."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
TRANSFER, GRAPH, RULES = (PROBE[key] for key in ("Q", "G", "F"))
CELL, NAME, PREFIX = (PROBE[key] for key in ("CELL", "NAME", "PREFIX"))
REPLIES, LEGAL_WALL, FINISH = (PROBE[key] for key in ("replies", "wall", "finish"))
B5, D3 = map(CELL, ("b5", "d3"))
DETOUR = "b5 b4 b3 c3 c4 c5 c6 c7 c8 c9"
OUT = HERE / "112-seam-vb6-final-one-wall-check.json"
CONTACT_VERIFY = run_path(str(HERE / "91-b7-contact-projection.py"))["verify_route"]


def verify_plan(layout, defenders, plan):
    wall, route = plan
    path = GRAPH["path_cells"](route)
    assert path[0] == B5
    if wall is not None:
        layout = LEGAL_WALL(B5, layout, defenders, wall)
        assert layout is not None
        GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), B5, defenders)
        defenders = GRAPH["project"](defenders, B5, RULES["closed"](layout))
    if wall is None and route == DETOUR and defenders == {CELL("d5")}:
        exact = (B5, CELL("d5"), 0, (2, 1), layout)
        assert CONTACT_VERIFY(exact, path)
    else:
        GRAPH["verify_finish"](layout, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(wall)


def build_reply(layout, defenders):
    selected = FINISH(B5, layout, frozenset(defenders), 10)
    if selected is not None:
        return {"plan": selected}
    choices = {}
    for square in sorted(defenders):
        selected = FINISH(B5, layout, frozenset({square}), 10)
        if selected is None and square == CELL("d5"):
            try:
                verify_plan(layout, {square}, (None, DETOUR))
            except AssertionError:
                pass
            else:
                selected = (None, DETOUR)
        assert selected is not None, NAME(square)
        choices[NAME(square)] = selected
    return {"by_B_square": choices}


def cases():
    initial, arrival_squares = PROBE["LAYOUTS"]["Vb6"]
    assert B5 in GRAPH["neighbors"](CELL("c5"), RULES["closed"](initial))
    assert not arrival_squares & {B5, CELL("c5")}
    after_ha7, defenders = {reply: (layout, possible) for reply, layout, possible
                            in REPLIES(B5, initial, arrival_squares)}["Ha7"]
    assert D3 in defenders
    for key, projected, wall in (("d3", {D3}, "Hc3"), ("elsewhere", defenders - {D3}, "Vb8")):
        guarded = LEGAL_WALL(B5, after_ha7, projected, wall)
        assert guarded is not None
        yield key, projected, wall, {reply: (layout, possible) for reply, layout, possible in
                                      REPLIES(B5, guarded, projected)}


def replay(records):
    assert records.keys() == {"d3", "elsewhere"}
    bound = observations = 0
    for key, initial, wall, branches in cases():
        record = records[key]
        assert record["A_wall"] == wall and record["B_before_wall"] == sorted(map(NAME, initial))
        plans = record["B_observations"]
        assert plans.keys() == branches.keys()
        for label, (layout, projected) in branches.items():
            plan = plans[label]
            if "plan" in plan:
                branch_bound = verify_plan(layout, projected, plan["plan"])
            else:
                choices = plan["by_B_square"]
                assert choices.keys() == set(map(NAME, projected))
                branch_bound = max(verify_plan(layout, {b}, choices[NAME(b)]) for b in projected)
            bound = max(bound, 4 + branch_bound)
            observations += 1
    return {"B_observations_after_repair": observations, "bound_from_turn_54": bound,
            "latest_winning_half_turn": 54 + bound}


def main():
    assert not sys.flags.optimize
    stage107 = json.loads(TRANSFER["OUT"].read_text(encoding="utf-8"))
    assert stage107["history_after_repair"] == PREFIX
    assert stage107["summary"]["unresolved"]["Vb6"] == ["Ha7"]
    if sys.argv[1:] == ["--generate"]:
        records = {}
        for key, initial, wall, branches in cases():
            records[key] = {"A_wall": wall, "B_before_wall": sorted(map(NAME, initial)),
                            "B_observations": {reply: build_reply(layout, projected)
                                               for reply, (layout, projected) in branches.items()}}
        summary = replay(records)
        examples = {
            "d3": PREFIX + ["Vb6", "d4", "f5", "d3", "e5", "c3", "d5", "c4", "d4", "c5", "d3",
                             "b5", "Ha7", "Hc3"],
            "d5": PREFIX + ["Vb6", "d4", "f3", "d3", "f4", "c3", "f5", "c4", "e5", "c5", "d5",
                             "b5", "Ha7", "Vb8", "Vb4"],
        }
        result = {"prefix": PREFIX, "A_first": "b5", "response_to_Ha7": records,
                  "summary": summary, "illustrative_histories": examples}
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        result = json.loads(OUT.read_text(encoding="utf-8"))
        assert result["prefix"] == PREFIX and result["A_first"] == "b5"
        summary = replay(result["response_to_Ha7"])
        assert summary == result["summary"]
    example = result["illustrative_histories"]
    replay_history = TRANSFER["BASE"]["REPLAY"]
    assert replay_history(example["d3"])[:4] == (B5, D3, 1, (2, 2))
    exact_detour = replay_history(example["d5"])
    assert exact_detour[:4] == (B5, CELL("d5"), 0, (2, 1))
    assert verify_plan(exact_detour[4], {CELL("d5")}, (None, DETOUR)) == 17
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

