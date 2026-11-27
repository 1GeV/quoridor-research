"""Replay one existing Vc8 policy on alternate legal c7 wall replies."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "255-verify-vd4-hb7-near-policy.py"))
FAMILY = CHECK["FAMILY"]
ACTIONS = FAMILY["ACTIONS"]
REPLAY = FAMILY["REPLAY"]
ENCODE = CHECK["encode"]
LOAD = FAMILY["load"]


def transporter(source, share_tails=False):
    live = {(pos, rank): action for pos, rank, action in source["live"]}
    spent = {wall: {pos: (rank, action) for pos, rank, action in rows}
             for wall, rows in source["spent"].items()}

    candidate_tails = defaultdict(list)
    for wall, rows in spent.items():
        for pos, (rank, _) in rows.items():
            candidate_tails[pos].append((rank, wall))
    for tails in candidate_tails.values():
        tails.sort()

    def passing_tails(child, horizon):
        pos = ENCODE(*child[:3])
        for rank, template in candidate_tails[pos]:
            if rank > horizon:
                break
            if check(template, child, horizon) is None:
                yield template

    @lru_cache(maxsize=60000)
    def check(last_wall, state, horizon):
        if horizon <= 0:
            return "horizon"
        a, b, side, stock, layout = state
        assert stock == (2, int(last_wall is None))
        pos = ENCODE(a, b, side)
        if last_wall is None:
            key = pos, horizon
            if key not in live:
                return "missing live pawn position"
            rank, choice = horizon, live[key]
        else:
            row = spent.get(last_wall, {}).get(pos)
            if row is None:
                return "missing pawn position after last wall"
            rank, choice = row
            if not 0 < rank <= horizon:
                return "last-wall rank exceeds deadline"

        pawn_only = (a, b, side, (0, stock[1]), layout)
        actions = ACTIONS(state if side else pawn_only)
        if not side:
            if choice not in actions or choice.startswith(("H", "V")):
                return "policy move illegal"
            actions = {choice: actions[choice]}
        elif not actions:
            return "empty defending action set"
        else:
            assert choice is None
        for label, child in actions.items():
            if isinstance(child, str):
                if child != "A-wins":
                    return "defender reaches goal"
                continue
            if not side:
                child = (*child[:3], stock, child[4])
            adds_wall = label.startswith(("H", "V"))
            if adds_wall:
                assert side and last_wall is None and child[3] == (2, 0)
            failure = check(label if adds_wall else last_wall, child, rank - 1)
            if failure and adds_wall and share_tails:
                template = next(passing_tails(child, rank - 1), None)
                if template is not None:
                    continue
            if failure:
                return failure
        return None

    return check, passing_tails


def cover_last_wall_replies(replies, shared, source, check):
    remaining = set(replies)
    coverage = {template: set(entries) for template, entries in shared.items()}
    selected = {}
    while remaining:
        template = min(coverage, key=lambda name: (-len(coverage[name] & remaining), name))
        entries = coverage[template] & remaining
        assert entries, "An immediate last-wall reply has no checked template."
        selected[template] = sorted(entries)
        remaining.difference_update(entries)
    for template, entries in selected.items():
        for entry in entries:
            assert check(template, replies[entry], 23) is None
    original = {wall for _, wall in replies}
    templates = source["spent"]
    return {
        "immediate_replies": len(replies),
        "original_templates": len(original),
        "shared_templates": len(selected),
        "original_template_rows": sum(len(templates[wall]) for wall in original),
        "shared_template_rows": sum(len(templates[wall]) for wall in selected),
        "assignments": selected,
    }


def audit(share_tails):
    source = LOAD("256-vd4-hc7-policy.json")
    target_prefix = LOAD("254-vd4-hb7-repair-envelope-check.json")["prefix"]
    _, fixtures = FAMILY["fixtures"](target_prefix, "Hc7")
    check, passing_tails = transporter(source, share_tails)
    nominees = {}
    results = {}
    control = 0

    # The three locations required the independent near-contact proof
    # after Hb7, so they are a fixed test cohort across both cuts.
    for square in ("b3", "c4", "d3"):
        _, history = fixtures[square]
        before_cut = REPLAY(history[:-1])
        assert len(history) == 58 and before_cut[3] == (3, 2)
        verified = []
        rejected = {}
        root_pos, horizon = source["roots"][square]
        assert horizon == 24
        for wall, changed in sorted(ACTIONS(before_cut).items()):
            if not wall.startswith(("H", "V")):
                continue
            next_history = [*history[:-1], wall, "Vb3"]
            after_prep = ACTIONS(changed).get("Vb3")
            if after_prep is None:
                rejected[wall] = "preparation wall illegal"
                continue
            assert after_prep[:4] == (*before_cut[:2], 1, (2, 1))
            assert ENCODE(*after_prep[:3]) == root_pos
            reason = check(None, after_prep, horizon)
            if reason is not None:
                rejected[wall] = reason
                continue
            assert len(next_history) == 59 and REPLAY(next_history) == after_prep
            if wall == "Hc7":
                control += 1
            else:
                nominees[wall] = after_prep[4]
            verified.append(wall)
        results[square] = {"legal_wall_replies": len(verified) + len(rejected),
                           "verified": verified, "rejected": rejected}
    assert control == 3
    counts = Counter(reason for item in results.values() for reason in item["rejected"].values())
    shared = defaultdict(list)
    replies = {}
    if share_tails:
        for square in ("b3", "c4", "d3"):
            state, _ = fixtures[square]
            prepared = ACTIONS(state)["Vb3"]
            for wall, child in ACTIONS(prepared).items():
                if not wall.startswith(("H", "V")):
                    continue
                replies[square, wall] = child
                for template in passing_tails(child, 23):
                    shared[template].append((square, wall))
    largest = sorted(shared, key=lambda template: (-len({w for _, w in shared[template]}),
                                                   -len(shared[template]), template))
    best = None
    if largest:
        template = largest[0]
        entries = shared[template]
        distinct_layouts = sorted({wall for _, wall in entries})
        best = {"template": template, "distinct_last_wall_layouts": len(distinct_layouts),
                "distinct_alternate_layouts": sum(wall != template for wall in distinct_layouts),
                "starting_positions": len(entries), "accepted_last_walls": distinct_layouts,
                "accepted_entries": entries}
    return {"source": "Hc7 ranked policy, after Vb3 on half-turn 59",
            "win_deadline": 83, "same_layout_controls": control,
            "alternate_layouts_verified": len(set(nominees.values())),
            "alternate_walls_verified": sorted(nominees),
            "alternate_starts_verified": sum(len(item["verified"]) - 1 for item in results.values()),
            "failure_counts": dict(counts), "largest_shared_tail": best,
            "last_wall_cover": cover_last_wall_replies(replies, shared, source, check) if share_tails else None,
            "results": results}


if __name__ == "__main__":
    print(json.dumps({"fixed_policy": audit(False), "shared_tails": audit(True)}, indent=2))

