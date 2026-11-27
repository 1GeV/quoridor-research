"""Verify the c4 transfer under V(b,5), then count guarded c4 finishes."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
POLICY = run_path(str(HERE / "frontier-vb7-c6-contact-policy.py"))
CONTACT = POLICY["CONTACT"]
REF = CONTACT["G"]
LEGAL, REPLAY = POLICY["LEGAL"], POLICY["REPLAY"]
CELL, NAME, EDGE, LAYOUTS, COMPONENT, EDGES = (
    REF[name] for name in ("CELL", "NAME", "EDGE", "LAYOUTS", "COMPONENT", "EDGES"))


@lru_cache(maxsize=10000)
def pawn_step(state, target):
    a, b, side, stock, layout = state
    assert side == 0 and target in REF["RULES"]["movable"](a, b, REF["CLOSED"](layout))
    return target, b, 1, stock, layout


def rebuild():
    old = json.loads((HERE / "frontier-vb7-c6-contact-policy.json").read_text("utf-8-sig"))
    history = old["history"] + ["Vb5", "Vc5"]
    root = REPLAY(history)
    assert root[:4] == (CELL("c6"), CELL("f4"), 1, (3, 4))
    guard = []
    for source, target in (("c6", "c5"), ("c5", "c4")):
        step = EDGE(CELL(source), CELL(target))
        options = []
        for wall, after in LAYOUTS(root[4]):
            if step in EDGES[wall]:
                assert CELL(source) not in COMPONENT(after, 9)
                options.append(wall[0] + NAME(wall[1:]))
        guard.append(options)
    assert guard == [[], ["Hb4", "Hc4"]]
    roots = {}
    count = 0
    replies = LEGAL(root)
    for first, after in replies.items():
        c5 = pawn_step(after, CELL("c5"))
        for second, next_turn in LEGAL(c5).items():
            c4 = pawn_step(next_turn, CELL("c4"))
            roots.setdefault(c4, (first, second))
            count += 1
    return history, roots, count, len(replies)


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--full-scan", action="store_true")
    parser.add_argument("--verify-completed", action="store_true",
                        help="Independently replay the saved two completed c4 policies.")
    args = parser.parse_args()
    history, roots, reply_pairs, first_replies = rebuild()
    complete_file = HERE / "frontier-vb7-c4-completed-arrivals.json"
    if args.verify_completed:
        saved = json.loads(complete_file.read_text("utf-8"))
        assert saved["history"] == history
        for task in saved["arrivals"]:
            first, second = task["approach"]
            state = REPLAY([*history, first, "c5", second, "c4"])
            assert state in roots
            successors = LEGAL(state)
            assert successors.keys() == task["replies"].keys()
            bounds = [POLICY["verify"](after, task["replies"][defense])[0]
                      for defense, after in successors.items()]
            assert [len(bounds), 1 + max(bounds)] == [task["reply_count"], task["bound"]]
            print(task["approach"], len(bounds), 1 + max(bounds))
        return
    cases = Counter((state[3][1], NAME(state[1])) for state in roots)
    pawn_contact_corner = {NAME(state[1]) for state in roots
                           if EDGE(state[0], state[1]) not in REF["CLOSED"](state[4])
                           and state[1] in REF["ADJ"][state[0]]}
    result = {"history": history, "first_replies": first_replies, "reply_pairs": reply_pairs,
              "unique_c4_arrivals": len(roots), "by_B_stock_and_square": [
                  {"stock": s, "square": q, "count": n} for (s, q), n in sorted(cases.items())],
              "possible_B_contacts": sorted(pawn_contact_corner)}
    if args.full_scan:
        complete = {"history": history, "arrivals": []}
        for first, second in (("Ha1", "Hf6"), ("He4", "Hf6")):
            state = REPLAY([*history, first, "c5", second, "c4"])
            assert state in roots
            holds = {}
            bounds = []
            for defense, after in LEGAL(state).items():
                witness = POLICY["leaf"](after)
                assert witness is not None, defense
                bounds.append(POLICY["verify"](after, witness)[0])
                holds[defense] = witness
            complete["arrivals"].append({"approach": [first, second], "replies": holds,
                                         "reply_count": len(bounds), "bound": 1 + max(bounds)})
        complete_file.write_text(json.dumps(complete, indent=2) + "\n", encoding="utf-8")
        routes = Counter()
        misses = Counter()
        for state in roots:
            path = REF["route"](state)
            mode = "ordinary cone"
            verify = REF["verify_route"]
            if path is None:
                path = CONTACT["route_search"](state)
                mode = "with contact"
                verify = CONTACT["verify_route"]
            if path:
                verify(state, path)
                routes[mode] += 1
            else:
                misses[NAME(state[1])] += 1
        result.update({"wins_verified": dict(routes), "remaining_by_B_square": dict(misses)})
    name = "frontier-vb7-c4-after-double-cut-scan.json" if args.full_scan else "frontier-vb7-c4-after-double-cut.json"
    (HERE / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("history", "by_B_stock_and_square")},
                     indent=2))


if __name__ == "__main__":
    main()
