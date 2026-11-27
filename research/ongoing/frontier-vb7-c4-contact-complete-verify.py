"""Compose the guarded-route certificates with the checked b4 continuation."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "frontier-vb7-c4-contact-certificate.py"))
STREAM = run_path(str(HERE / "slice-verify-streamed-pawn.py"))


def main():
    assert not sys.flags.optimize
    routes = json.loads((HERE / "frontier-vb7-c4-contact-certificate.json").read_text("utf-8"))
    history = routes["history"]
    entry = CONTACT["REPLAY"](history)
    assert entry[:4] == ((3, 4), (4, 4), 1, (3, 4))
    exact = CONTACT["LEGAL"](entry)
    assert len(exact) == 84 and set(exact) == {*routes["replies"], "b4"}
    assert "b4" not in routes["replies"]
    assert exact["b4"] == CONTACT["REPLAY"]([*history, "b4"])

    prefix = "slice-c4-bottom-up-4-certificate.json.proof"
    summary_path = HERE / (prefix + "-summary.json")
    summary, = json.loads(summary_path.read_text("utf-8"))
    assert summary["history"] == [*history, "b4"]
    after_jump = STREAM["verify"](HERE / (prefix + ".jsonl"), summary_path)
    assert after_jump["root_position"] == ["c4", "b4", "A"]
    assert after_jump["winner"] == "A"
    assert after_jump["real_stock"] == [3, 4]
    assert after_jump["certified_stock"] == [0, 4]

    # The b4 strategy uses no A walls. Adding unused reserves changes no
    # prescribed action, no B move, and no goal or wall legality test.
    route_bounds = [
        CONTACT["POLICY"]["verify"](exact[action], route)
        for action, route in routes["replies"].items()
    ]
    result = {
        "history": history,
        "root": ["c4", "d4", "B"],
        "stock": [3, 4],
        "winner": "A",
        "covered_replies": len(exact),
        "guarded_route_replies": len(route_bounds),
        "guarded_route_leaves": sum(leaves for _, leaves in route_bounds),
        "b4": after_jump,
        "half_turn_bound": 1 + max(after_jump["half_turn_bound"], *(bound for bound, _ in route_bounds)),
    }
    text = json.dumps(result, indent=2) + "\n"
    (HERE / "frontier-vb7-c4-contact-complete-check.json").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
