"""Compare coordinate and bitboard route checks, then replay known certificates."""
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "slice-verify-streamed-pawn.py"))
REF = CHECK["REF"]
HELPER = run_path(str(HERE / "slice-bit-route-components.py"))
ID = CHECK["ID"]


def main():
    assert not sys.flags.optimize
    initial = json.loads((HERE / "slice-c4-bottom-up-4-certificate.json.proof-summary.json").read_text())[0]
    reachable_layout = REF["replay"](
        dict(initial, initial=[10, 10], reserves=initial["actualStock"])
    )[4]
    rng = Random(20261127)
    boundary = (("H", 1, 1), ("H", 2, 2), ("H", 6, 2), ("V", 5, 3),
                ("V", 2, 4), ("V", 6, 4), ("V", 8, 4), ("H", 1, 5),
                ("H", 3, 5), ("H", 1, 7), ("V", 2, 8))
    masks = HELPER["make_components"](frozenset(), CHECK["WALL_EDGES"])
    upper, lower = masks(tuple(sorted(map(ID, boundary))))
    assert upper == HELPER["FULL_BOARD"] and lower != upper

    compared = 0
    for base in ((), reachable_layout):
        masks = HELPER["make_components"](CHECK["CLOSED"](base), CHECK["WALL_EDGES"])
        wall_ids = set(map(ID, base))
        for _ in range(1800):
            layout = base
            for _ in range(rng.randrange(12)):
                options = CHECK["LAYOUTS"](layout)
                if not options:
                    break
                _, layout = rng.choice(options)
            anchors = tuple(sorted(set(map(ID, layout)) - wall_ids))
            upper, lower = masks(anchors)
            for row, board in ((9, upper), (1, lower)):
                expected = sum(1 << HELPER["square_index"](cell)
                               for cell in CHECK["COMPONENT"](layout, row))
                assert board == expected, (row, layout)
                compared += 1
    print(json.dumps({"route_mask_parity": compared}), flush=True)

    for name in ("slice-c4-bottom-up-partition-regression", "slice-c4-bottom-up-mixed-regression",
                 "slice-c4-bottom-up-proof-a-2", "slice-early-va8-two-a-walls-certified"):
        prefix = name + ".json.proof"
        certificate, summary = HERE / (prefix + ".jsonl"), HERE / (prefix + "-summary.json")
        start = perf_counter()
        original = CHECK["verify"](certificate, summary, publish=False)
        coordinate = perf_counter() - start
        start = perf_counter()
        accelerated = CHECK["verify"](certificate, summary, publish=False, bit_components=True)
        assert original == accelerated
        print(json.dumps({"case": name, "states": original["full_rule_states"],
                          "coordinate_seconds": round(coordinate, 3),
                          "bit_seconds": round(perf_counter() - start, 3)}), flush=True)


if __name__ == "__main__":
    main()
