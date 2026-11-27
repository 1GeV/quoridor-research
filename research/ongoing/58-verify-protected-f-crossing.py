"""Verify the replacement wall table after V(f,2)."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PREPARATION = run_path(str(HERE / "57-verify-third-roof-lower-waits.py"))
ROOF = PREPARATION["ROOF"]
cell = PREPARATION["cell"]
move_prefix = PREPARATION["move_prefix"]
verify_table = PREPARATION["verify_table"]

east_floor = ("H", 6, 1)
center_floor = ("H", 4, 1)
west_floor = ("H", 2, 1)
west_gate = ("V", 1, 3)
far_east_floor = ("H", 8, 1)
weights = {
    east_floor: 1, center_floor: 2, west_floor: 4, west_gate: 8, far_east_floor: 16,
}
table = {
    (0, "d3"): east_floor,
    **{(1, name): center_floor for name in ("c3", "d3", "e3")},
    **{(3, name): west_floor for name in ("c3", "d3", "f3")},
    **{(3, name): west_gate for name in ("b3", "c4")},
    **{(7, name): west_gate for name in ("b3", "c3", "c4", "d3", "f4")},
    **{(15, name): far_east_floor for name in ("f4", "g4")},
}


if __name__ == "__main__":
    prefix = [*ROOF["prefix"], (("H", 2, 2), ("V", 6, 2))]
    (a, b), walls, stocks = move_prefix(prefix)
    assert (a, b, stocks) == (cell("g7"), cell("d3"), [8, 6])
    print(json.dumps(verify_table(a, b, walls, weights, table), indent=2))

