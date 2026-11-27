"""Extend the three-spend guard and Va7 proofs to the i8 retreat target."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
load_stage = lambda name: run_path(str(HERE / name))
PAIR = load_stage("222-verify-d5-far-two-guard-completion.py")
VA7 = load_stage("225-verify-d5-far-va7-route-tree.py")
REPAIR = load_stage("226-verify-d5-far-va7-vb5-repairs.py")
SINGLE = load_stage("227-verify-d5-far-one-guard.py")
OUT = HERE / "235-d5-i8-three-spend-guard-check.json"


def verify(saved=None):
    def old(name):
        return None if saved is None else saved[name]
    starts = ("i8",)
    pair = PAIR["verify"](old("paired"), starts)
    stem = VA7["verify"](old("Va7"), starts)
    repairs = REPAIR["verify"](old("Va7_Vb5"), starts)
    single = SINGLE["verify"](old("single"), pair)
    assert pair["complete_deadline"] and stem["open_cores"] == ["Vb5"] and not repairs["open"]
    return {"history": pair["history"], "paired": pair, "Va7": stem, "Va7_Vb5": repairs, "single": single}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else PAIR["load"](OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("i8 paired guard deadline", result["paired"]["complete_deadline"])
    print("Va7 route gap repairs", result["Va7_Vb5"]["fixture_count"])
    print("Available one-guard templates", sorted(result["single"]["templates"]))


if __name__ == "__main__":
    main()
