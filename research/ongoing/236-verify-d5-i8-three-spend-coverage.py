"""Count the new i8 layer with one B wall and recheck shared pair routes."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
COUNT = run_path(str(HERE / "228-verify-d5-far-one-guard-coverage.py"))
PAIRS = run_path(str(HERE / "229-verify-d5-far-shared-pair-routes.py"))
OUT = HERE / "236-d5-i8-three-spend-coverage-check.json"


def verify(saved=None):
    extension = COUNT["load"]("235-d5-i8-three-spend-guard-check.json")
    result = COUNT["compose"](extension)
    guess = None if saved is None else saved["pairs"]
    pairs = PAIRS["verify"](guess, result, extension["paired"])
    return {"history": extension["history"], "coverage": result, "pairs": pairs}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else COUNT["load"](OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print(result["coverage"]["counts"])
    print("Pair templates", sum(result["pairs"]["covered"].values()),
          "open", sum(map(len, result["pairs"]["open"].values())))


if __name__ == "__main__":
    main()
