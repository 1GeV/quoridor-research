"""Join checked roof policies at the exact position after A plays d8."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text("utf-8-sig"))


def rerun(name):
    output = StringIO()
    with redirect_stdout(output):
        run_path(str(HERE / name), run_name="__main__")
    return json.loads(output.getvalue())


def main():
    assert not sys.flags.optimize
    fixture = run_path(str(HERE / "frontier-roof-predecessor-cases.py"))
    census = run_path(str(HERE / "frontier-vb7-c8-first-reply-census.py"))
    legal, replay = census["LEGAL"], census["REPLAY"]
    history, parent = fixture["history"], fixture["state"]
    assert len(history) == 33 and history[-1] == "d8"
    assert replay(history) == parent
    assert parent[:4] == ((4, 8), (8, 4), 1, (5, 7))
    replies = legal(parent)
    assert len(replies) == 106

    stage80 = rerun("80-verify-roof-wall-repair.py")
    stage82 = rerun("82-verify-alternate-repair.py")
    assert stage80 == read("80-roof-wall-repair-check.json")
    assert stage82 == read("82-alternate-repair-check.json")
    assert stage80["totalReplies"] == len(replies)
    assert stage80["certified"] == len(stage80["witnesses"]) == 99
    assert set(replies) - stage80["witnesses"].keys() == set(stage80["unresolved"])
    assert stage82["entry"] == "Hb7" and "Hb7" in stage80["unresolved"]

    proof = read("frontier-vb7-c8-first-reply-census-check.json")
    assert proof["history"] == [*history, "Vb7", "c8", "Hb8", "Vc7"]
    assert "Vb7" in stage80["unresolved"]
    after_vb7 = replies["Vb7"]
    assert after_vb7 == replay(proof["history"][:34])
    assert after_vb7[:4] == ((4, 8), (8, 4), 0, (5, 6))
    after_c8 = legal(after_vb7)["c8"]
    after_hb8 = legal(after_c8)["Hb8"]
    leaf = legal(after_hb8)["Vc7"]
    assert leaf == replay(proof["history"])
    assert all("A-wins" in legal(child) for move, child in legal(after_c8).items()
               if move != "Hb8")
    assert len(legal(leaf)) == proof["first_replies"] == proof["fully_verified"] == 92
    assert legal(leaf).keys() == proof["certainty"].keys() and not proof["unresolved"]
    vb7_bound = 4 + max(row["bound_after_B_reply"] for row in proof["certainty"].values())
    assert vb7_bound == proof["win_bound_from_after_Vb7"] == 95

    bounds = {move: row["bound"] for move, row in stage80["witnesses"].items()}
    bounds["Hb7"] = stage82["bound"]
    bounds["Vb7"] = vb7_bound
    unresolved = sorted(replies.keys() - bounds.keys())
    assert len(bounds) == 101 and unresolved == ["Hb8", "Va7", "Va8", "Vc7", "Vc8"]
    report = {
        "history": history,
        "position": ["d8", "h4", "B"],
        "reserves": [5, 7],
        "legal_replies": len(replies),
        "certified_A_wins": len(bounds),
        "unresolved": unresolved,
        "bound_after_reply_half_turns": dict(sorted(bounds.items())),
    }
    target = HERE / "frontier-roof-predecessor-composed-check.json"
    staging = target.with_suffix(".tmp")
    staging.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    staging.replace(target)
    print(json.dumps({k: v for k, v in report.items() if k != "bound_after_reply_half_turns"}))


if __name__ == "__main__":
    main()
