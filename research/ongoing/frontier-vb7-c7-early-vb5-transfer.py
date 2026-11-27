"""Verify all exits from the earlier V(c,5) repair when B plays V(b,5) before c6."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "frontier-vb7-c4-after-double-cut.py"))
LEGAL, REPLAY = BASE["LEGAL"], BASE["REPLAY"]
REF, CELL, NAME = (BASE[key] for key in ("REF", "CELL", "NAME"))


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def wall_label(wall):
    return wall[0] + NAME(wall[1:])


def advance(frontier, target):
    landed = set()
    transitions = 0
    for start in frontier:
        for reply, after in LEGAL(start).items():
            assert after != "B-wins"
            assert after[2] == 0
            try:
                landed.add(BASE["pawn_step"](after, CELL(target)))
            except AssertionError as error:
                raise AssertionError((target, tuple(map(NAME, after[:2])), reply, after[3],
                                      tuple(map(wall_label, after[4])))) from error
            transitions += 1
    return landed, transitions


def rebuild(show_progress=False):
    base_history = read("frontier-vb7-c8-funnel.json")["history"]
    prefix = [*base_history, "g4", "c7", "Vb5", "Vc5"]
    start = REPLAY(prefix)
    assert start[:4] == (CELL("c7"), CELL("g4"), 1, (3, 4))
    reference_history, reference_entries, _, _ = BASE["rebuild"]()
    assert REPLAY(reference_history)[4] == start[4]
    stage = {start}
    stages = []
    for target in ("c6", "c5", "c4"):
        stage, transitions = advance(stage, target)
        metric = {"destination": target, "transitions": transitions, "unique_states": len(stage)}
        stages.append(metric)
        if show_progress:
            print(json.dumps(metric), flush=True)
    assert all(item[2] == 1 and item[3][0] == 3 for item in stage)
    return prefix, start, stages, stage, reference_entries


def main():
    assert not sys.flags.optimize
    prefix, start, stages, stage, reference_entries = rebuild(show_progress=True)
    seed = [dict(name="c7 after early Vb5 and repair Vc5", history=prefix,
                 position=["c7", "g4", "B"], actualStock=[3, 4])]
    base = set(start[4])
    missing = stage - reference_entries.keys()
    queries = []
    for a, b, side, stocks, layout in sorted(missing):
        assert len(layout) - len(base) == 4 - stocks[1]
        queries.append({"position": [NAME(a), NAME(b), "B"],
                        "added": sorted(map(wall_label, set(layout) - base))})
    report = {"prefix": prefix, "stages": stages, "shared_reference": len(stage) - len(missing),
              "new_arrivals": len(missing)}
    (HERE / "frontier-vb7-c7-early-vb5-transfer-check.json").write_text(json.dumps(report, indent=2) + "\n")
    (HERE / "slice-c4-early-vb5-seed.json").write_text(json.dumps(seed, indent=2) + "\n")
    (HERE / "slice-c4-early-vb5-queries.json").write_text(json.dumps({
        "base": sorted(map(wall_label, base)), "queries": queries,
    }) + "\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
