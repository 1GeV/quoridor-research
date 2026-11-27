"""Audit the 17-turn fixed-trace coverage for eight attacking walls."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
STEM = "research-root-delay-17-eight-incidences"
TRACES = [(direction, [rank]) for direction in (-1, 1) for rank in range(1, 9)]
HORIZONTAL_SWITCH = "-suffix-global-stop-audit-distance-repair-any-horizontal.json"
TWO_WALL_SWITCH = "-suffix-global-stop-audit-distance-repair-two-walls.json"


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def audit_file(name, verticals, start, stop):
    data = read(name)
    assert data["stock"] == 8 and data["attackerVerticals"] == verticals
    assert data["traceRange"] == [start, stop] and data["checkedGuardBoards"] == 246
    rows = data["traces"]
    assert len(rows) <= stop - start
    assert [(r["dir"], r["pivots"]) for r in rows] == TRACES[start:start + len(rows)]
    witnesses = data["witnesses"]
    assert len(witnesses) <= 1
    if witnesses:
        witness, = witnesses
        assert len(witness["labels"]) == 8
        assert sum(label.startswith("V") for label in witness["labels"]) == verticals
        assert (witness["dir"], witness["pivots"]) == TRACES[start + len(rows) - 1]
    # The row on which a witness stopped need not have inspected every candidate.
    for row in rows[:len(rows) - len(witnesses)]:
        retained = row["inspected"] - sum(row[key] for key in
            ("prunedByGuard", "prunedByStrip", "prunedByGlobalStop"))
        assert 0 <= retained <= row["exactCalls"] <= 2 * retained
        assert row.get("twoWallRepairCalls", 0) <= row["distanceRepairCalls"] <= row["exactCalls"]
        assert 0 <= row["auditedGlobalStopCalls"] <= 2 * row["prunedByGlobalStop"]
    return len(rows) - len(witnesses), witnesses


def audit_two_wall_witness(witness):
    rules = run_path(str(HERE / "research-root-delay-17-two-wall.py"))
    verify = rules["RULES"]["verify"]
    coordinates = verify(witness, 8, 17)
    supplied = read(STEM + "-8" + HORIZONTAL_SWITCH.removesuffix(".json") + "-coordinate-check.json")
    assert [coordinates] == supplied and coordinates["earliest_distance_exit"] is None
    certificate = read("research-root-delay-17-two-wall-check.json")
    assert certificate["witness"] == witness
    answer = certificate["settled_prefix"]
    state = (5, 1), (5, 9), 0, (10, 10), ()
    legal, distance = rules["legal"], rules["distance"]
    for action in witness["history"][:2 * answer["turn"] - 1]:
        state = legal(state)[action]
    assert state[:2] == ((5, 2), (5, 9)) and state[2] == 1 and state[3][1] >= 2
    assert ("H", 4, 8) in state[4]
    after = legal(state)[answer["wall"]]
    replies = legal(after)
    assert "A-wins" not in replies
    assert replies.keys() == answer["by_attacker_reply"].keys()
    assert len(replies) == 101
    remaining = 17 - answer["turn"] - 1
    for reply, child in replies.items():
        repair = answer["by_attacker_reply"][reply]
        if repair != "shuttle":
            assert repair[0] in "HV"
            child = legal(child)[repair]
        assert distance(child[0], child[4]) > remaining
    return len(replies)


def main():
    assert not sys.flags.optimize
    rows = []
    for verticals in range(9):
        suffix = HORIZONTAL_SWITCH if verticals in (2, 3, 4, 8) else TWO_WALL_SWITCH
        filename = f"{STEM}-{verticals}{suffix}"
        length, witnesses = audit_file(filename, verticals, 0, 16) if (HERE / filename).exists() else (0, [])
        if verticals == 8:
            witness, = witnesses
            assert length == 9
            length2, unresolved = audit_file(f"{STEM}-8-9-16{TWO_WALL_SWITCH}", 8, 9, 16)
            assert length2 == 7 and not unresolved
            repairs = audit_two_wall_witness(witness)
            rows.append({"verticals": verticals, "checked_traces": length + length2,
                         "witnesses": unresolved, "replayed_witness_replies": repairs})
        else:
            if verticals in (6, 7):
                prefix = f"{STEM}-{verticals}-"
                tails = {}
                for file in HERE.glob(f"{prefix}*{TWO_WALL_SWITCH}"):
                    ranges = file.name.removeprefix(prefix).removesuffix(TWO_WALL_SWITCH)
                    start, stop = map(int, ranges.split("-"))
                    assert 0 < start < stop <= 16 and start not in tails
                    tails[start] = (file.name, stop)
                while length in tails and not witnesses:
                    tail, stop = tails.pop(length)
                    checked, witnesses = audit_file(tail, verticals, length, stop)
                    length += checked
                    if not checked:
                        break
                assert not tails, "Unexpected overlap or gap among continuation files"
            rows.append({"verticals": verticals, "checked_traces": length, "witnesses": witnesses})
    complete = all(row["checked_traces"] == 16 and not row["witnesses"] for row in rows)
    result = {"attacker_walls": 8, "attacker_horizon": 17, "complete": complete, "splits": rows}
    target = HERE / "research-root-delay-17-eight-coverage-check.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
