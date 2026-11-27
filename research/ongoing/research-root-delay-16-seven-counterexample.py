"""Check guarded turn-16 or turn-17 counterexamples under coordinate rules."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
COORDINATE = run_path(str(HERE / "research-root-delay-16-four-edge-counterexample.py"))
BFS = run_path(str(HERE / "parallel-root16-outer-instant-check.py"))
legal, defense, name = (COORDINATE[key] for key in ("legal", "defense", "name"))


def verify(witness, stock, horizon):
    assert len(witness["labels"]) == stock
    assert all(label.startswith(("H", "V")) for label in witness["labels"])
    assert len(witness["history"]) == 2 * horizon - 1 + int(not witness["attackerFirst"])
    state = ((5, 1), (5, 9), 0 if witness["attackerFirst"] else 1, (10, 10), ())
    high, guard, extra = 1, None, 2
    history = iter(witness["history"])
    if not witness["attackerFirst"]:
        opening, high, guard, extra = defense(state, state[0], high, guard, extra, 0)
        assert opening == next(history)
        state = legal(state)[opening]

    observed_walls = []
    repair, first_distance_exit = None, None
    for turn in range(1, horizon + 1):
        move = next(history)
        previous = state[0]
        assert state[2] == 0 and move in legal(state)
        child = legal(state)[move]
        if turn == horizon:
            assert move == child == "A-wins" and len(observed_walls) == stock
            break
        state = child
        if move.startswith(("H", "V")):
            observed_walls.append(move)
        reply, high, guard, extra = defense(state, previous, high, guard, extra, turn)
        assert reply == next(history)
        guard_installed = guard in {
            orientation + name((file, rank)) for orientation, file, rank in state[4]
        }
        if guard_installed and (repair is None or first_distance_exit is None):
            a, b, _, reserves, _ = state
            assert reserves[1] > 0 and b[1] == 9
            for wall, with_wall in legal(state).items():
                if not wall.startswith(("H", "V")):
                    continue
                layout = {orientation + name((file, rank)) for orientation, file, rank in with_wall[4]}
                assert guard in layout
                steps = BFS["distance"](BFS["cell"](name(a)), 9, BFS["blocked"](layout))
                if steps is not None and steps > horizon - turn:
                    exit_record = {"attacker_turn": turn, "position": [name(a), name(b)],
                                   "wall": wall, "distance": steps, "remaining": horizon - turn}
                    if first_distance_exit is None:
                        first_distance_exit = exit_record
                    if len(observed_walls) == stock:
                        repair = exit_record
                    break
        state = legal(state)[reply]
    assert set(observed_walls) == set(witness["labels"])
    assert next(history, None) is None
    return {"witness": witness, "canonical_policy_replayed": True, "distance_exit": repair,
            "earliest_distance_exit": first_distance_exit}


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("scan", type=Path)
    args = parser.parse_args()
    data = json.loads(args.scan.read_text("utf-8"))
    stock = data.get("stock", 7)
    assert stock in (7, 8)
    horizon = 17 if stock == 8 else 16
    checked = [verify(witness, stock, horizon) for witness in data["witnesses"]]
    assert checked
    target = args.scan.with_name(args.scan.stem + "-coordinate-check.json")
    target.write_text(json.dumps(checked, indent=2) + "\n", "utf-8")
    print(json.dumps({"witnesses": len(checked), "repairs": [row["distance_exit"] for row in checked],
                      "earliest": [row["earliest_distance_exit"] for row in checked]}))


if __name__ == "__main__":
    main()
