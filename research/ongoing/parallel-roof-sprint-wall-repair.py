"""Replay one-wall repairs at the reachable g8/c5 sprint checkpoint."""
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SOLVER = run_path(str(HERE / "62-verify-occupancy-sprints.py"))
REPLAY = run_path(str(HERE / "62-replay-occupancy-sprints.py"))
ROOF = SOLVER["S56"]
CERTIFICATE = HERE / "parallel-roof-sprint-wall-repair-check.json"
PREPARATION = [
    (("H", 2, 2), "d4"),
    (("H", 6, 2), "c4"),
    (("V", 1, 3), "c5"),
]
REPAIRS = {
    ("H", 1, 8): (("V", 2, 5), 6, 10),
    ("H", 2, 8): (("V", 1, 5), 7, 8),
    ("V", 3, 8): (("V", 1, 5), 7, 8),
    ("V", 5, 8): (("V", 1, 5), 7, 8),
}


def board_after(attack):
    prefix = [*ROOF["prefix"], *PREPARATION, ("g8", attack)]
    (a, b), walls, stocks = ROOF["move_prefix"](prefix)
    assert stocks == [6, 6]
    return a, b, tuple(walls), stocks[0], 2 * len(prefix)


def generate():
    def bounded_plan(model, a, b):
        for turns in range(max(1, model.optimistic_a.get(a, 82)), 11):
            if model.rank(a, b, turns) is not None:
                return turns
        return None

    SOLVER["Sprint"].plan = bounded_plan
    plans = []
    for attack, (wall, floor, _) in REPAIRS.items():
        a, b, walls, _, _ = board_after(attack)
        plan = SOLVER["solve"](a, b, walls, floor, (wall,))
        assert plan is not None
        plans.append({"defender_wall": attack, "strategy": plan})
    CERTIFICATE.write_text(json.dumps(plans, indent=2) + "\n", encoding="utf-8")


def replay():
    plans = json.loads(CERTIFICATE.read_text(encoding="utf-8"))
    assert len(plans) == len(REPAIRS)
    assert {tuple(record["defender_wall"]) for record in plans} == REPAIRS.keys()
    report = []
    for record in plans:
        attack = tuple(record["defender_wall"])
        wall, floor, limit = REPAIRS[attack]
        a, b, walls, stock, half_turn = board_after(attack)
        plan = record["strategy"]
        assert plan["preparation"] == [[0, "c5", list(wall)]]
        verified = REPLAY["replay_plan"](
            a, b, walls, (wall,), plan, floor=floor, limit=limit, stock=stock
        )
        report.append({
            "defender_wall": attack,
            "compensating_wall": wall,
            "sprint_floor": floor,
            "replay_totals": verified,
            "A_turns_remaining": plan["max_total_A_turns"],
            "last_finishing_half_turn": half_turn + 2 * plan["max_total_A_turns"] - 1,
        })
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    if parser.parse_args().generate:
        generate()
    print(json.dumps(replay(), indent=2))
