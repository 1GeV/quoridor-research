"""Compose the independently checked early V(b,5) repair at c7."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text("utf-8"))


def main():
    assert not sys.flags.optimize
    source = "slice-c4-early-vb5-root-certificate.json.proof-summary"
    summary, = load(source + ".json")
    native = HERE / (source + "-native-verification.json")
    python = HERE / (source + "-verification.json")
    if native.exists() and python.exists():
        assert load(native.name) == load(python.name)
    checked = load(python.name if python.exists() else native.name)
    assert checked["winner"] == "A" and checked["root_position"] == ["c7", "g4", "B"]
    assert checked["certified_stock"] == [0, 4] and checked["real_stock"] == [3, 4]
    assert summary["certificate"]["rows"] == checked["full_rule_states"]
    assert summary["certificate"]["groups"] == checked["layout_groups"]
    assert summary["certificate"]["terminalEdges"] == checked["terminal_edges"]
    scope = load("frontier-vb7-c7-g4-parent-check.json")
    assert (scope["covered"], scope["all_replies"]) == (91, 92)
    remaining, = scope["open"]
    assert remaining["reply"] == "Vb5"
    assert summary["history"] == [*scope["parent"], "Vb5", "Vc5"]
    answer = {"history": [*scope["parent"], "Vb5"], "position": ["c7", "g4", "A"],
              "stock": [4, 4], "winner": "A", "action": "Vc5",
              "repair_replay": checked,
              "half_turn_bound_from_A_turn": 1 + checked["half_turn_bound"],
              "proved_parent_replies": 92,
              "half_turn_bound_from_parent": max(scope["max_half_turns_over_covered"],
                                                 2 + checked["half_turn_bound"])}
    payload = json.dumps(answer, indent=2) + "\n"
    output = HERE / "frontier-vb7-c7-early-vb5-complete-check.json"
    temporary = output.with_suffix(".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(output)
    print(payload, end="")


if __name__ == "__main__":
    main()
