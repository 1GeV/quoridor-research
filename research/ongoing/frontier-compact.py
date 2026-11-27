"""Replace a certified explicit win with a shorter route certificate when possible."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
checker = run_path(str(HERE / "frontier-verify.py"))
route_check = run_path(str(HERE / "frontier-route-check.py"))


def try_route(result):
    proof = result["answer"]
    if not proof or proof.get("winner") != "A" or "rows" not in proof:
        return False
    (column, row), defender, turn, reserves, layout = checker["replay"](result)
    route = [(column, current) for current in range(row, 10)]
    try:
        report = route_check["check"](layout, route, defender, reserves[1], bool(turn))
    except ValueError:
        return False
    if report["status"] != "A wins" or report["half_turn_bound"] > proof["rows"][0][3]:
        return False
    compact = {"winner": "A", "route": [route_check["square"](p) for p in route]}
    checked = checker["verify"]({**result, "answer": compact})
    assert checked["outcome"] == "A"
    if len(json.dumps(compact)) >= len(json.dumps(proof)):
        return False
    result["answer"] = compact
    return True


def main():
    if sys.flags.optimize:
        raise RuntimeError("Run certificate compaction without Python optimization.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.destination.resolve():
        parser.error("Use a separate destination for compact certificates.")
    data = json.loads(args.source.read_text(encoding="utf-8-sig"))
    compressed = [result["name"] for result in data["results"] if try_route(result)]
    args.destination.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"compressed": compressed, "cases": len(data["results"])}))


if __name__ == "__main__":
    main()
