"""Finish the i8 retreat target with one B wall across every three-wall layout."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SPENT = run_path(str(HERE / "231-verify-d5-far-three-spend-last-wall.py"))
RESIDUAL = run_path(str(HERE / "232-verify-d5-far-three-spend-residual.py"))
OUT = HERE / "237-d5-i8-three-spend-complete-check.json"


def verify(saved=None):
    guard = RESIDUAL["load"]("235-d5-i8-three-spend-guard-check.json")
    prior = RESIDUAL["load"]("236-d5-i8-three-spend-coverage-check.json")
    assert guard["history"] == prior["history"]
    early = {"history": prior["history"], "open": [triple + "/" + q
              for triple, squares in prior["pairs"]["open"].items() for q in squares]}
    spent = SPENT["verify"](None if saved is None else saved["spent"], guard["paired"])
    result = RESIDUAL["verify"](None if saved is None else saved["residual"], early, guard["paired"], spent)
    return {"history": guard["history"], "spent": spent, "residual": result,
            "all_covered": not result["open"]}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else RESIDUAL["load"](OUT.name)
    data = verify(saved)
    if record:
        OUT.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert data == saved
    result = data["residual"]
    print("Covered", len(result["policies"]), "remaining", len(result["open"]), result["open"][:12],
          "with final deadline", max(result["bounds"].values(), default=None))


if __name__ == "__main__":
    main()
