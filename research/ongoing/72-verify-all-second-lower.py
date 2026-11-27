"""Stage 72: exact wall legality during preparation; shared projected sprints."""
import argparse
from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
from runpy import run_path

here = Path(__file__).resolve().parent
s = run_path(str(here / "71-verify-east-approach.py"))
H, V = s["H"], s["V"]
legal, deleted, near = s["can_place"], s["deleted"], s["neighbors"]
name, cell = s["name"], s["cell"]
slots = s["RULES"]["SLOTS"]
palette = (H(8, 1), V(7, 1), H(6, 1), V(1, 5), H(7, 1), V(6, 1),
           H(5, 1), H(4, 1), V(8, 4), V(7, 3), H(3, 1), H(2, 1), H(1, 1))


def pawns(a, b, layout):
    assert a[1] - b[1] >= 2
    return sorted(near(b, deleted(layout)))


def replies(a, b, layout, floor):
    opts = {name(q): (layout, q) for q in pawns(a, b, layout)}
    for wall in slots:
        if s["stays_below"](wall, floor) and legal(wall, layout, (a, b)):
            opts[repr(wall)] = ((*layout, wall), b)
    return opts


def prepare(a, b, layout, floor, *, candidates=palette):
    Sprint = run_path(str(here / "62-verify-occupancy-sprints.py"))["Sprint"]

    @cache
    def model(layout):
        return Sprint(deleted(layout), floor)

    @cache
    def last(layout, b):
        if model(layout).rank(a, b, 8) is not None:
            return ()
        for w in candidates:
            if not legal(w, layout, (a, b)):
                continue
            nxt = (*layout, w)
            if all(model(nxt).rank(a, q, 8) is not None
                   for q in [b, *pawns(a, b, nxt)]):
                return w
        return None

    plans = {}
    for key, (l, q) in replies(a, b, layout, floor).items():
        w = last(l, q)
        if w is not None:
            plans[key] = {"last": w}
            continue
        for v in candidates[:7]:
            if not legal(v, l, (a, q)):
                continue
            nxt = (*l, v)
            # An action chosen in the layout before B's wall is reused
            # whenever legal on the exact resulting layout.
            shared = last(nxt, q)
            if shared is None:
                continue
            from_pawn = {name(t): last(nxt, t) for t in pawns(a, q, nxt)}
            if any(x is None for x in from_pawn.values()):
                continue
            out = {}
            for k, (actual, t) in replies(a, q, nxt, floor).items():
                if k in from_pawn:
                    out[k] = {"last": from_pawn[k]}
                elif not shared or legal(shared, actual, (a, t)):
                    out[k] = {"last": shared, "share": True}
                else:
                    fallback = last(actual, t)
                    if fallback is None:
                        break
                    out[k] = {"last": fallback}
            else:
                plans[key] = {"first": v, "replies": out}
                break
        else:
            raise AssertionError((floor, key))
    return plans


def collect(a, b, layout, floor, plans, count):
    """Recompute exact branching and all projections into the frozen models."""
    starts = defaultdict(set)

    def last(node, exact, reference, b, spent):
        assert b[1] > 1
        assert deleted(reference) <= deleted(exact)
        assert all(min(p[1], q[1]) < floor
                   for p, q in deleted(exact) - deleted(reference))
        w = tuple(node["last"])
        if w:
            assert legal(w, exact, (a, b))
            assert legal(w, reference, (a, b))
            reference = (*reference, w)
            exact = (*exact, w)
            # Any subsequent strip-preserving wall is represented by a stay.
            assert set(pawns(a, b, exact)) <= set(pawns(a, b, reference))
            starts[reference].update([b, *pawns(a, b, reference)])
            spent += 1
        else:
            starts[reference].add(b)
        assert spent <= 2
        count["max_preparation"] = max(count["max_preparation"], spent)

    first_replies = replies(a, b, layout, floor)
    assert first_replies.keys() == plans.keys()
    for k, (exact, q) in first_replies.items():
        count["first_pawn" if len(k) == 2 else "first_wall"] += 1
        plan = plans[k]
        if "last" in plan:
            count["direct" if not plan["last"] else "one_wall"] += 1
            last(plan, exact, exact, q, 0)
            continue
        count["two_wall_branches"] += 1
        first = tuple(plan["first"])
        assert legal(first, exact, (a, q))
        nxt = (*exact, first)
        followups = replies(a, q, nxt, floor)
        assert plan["replies"].keys() == followups.keys()
        for i, (board, t) in followups.items():
            count["intermediate_replies"] += 1
            node = plan["replies"][i]
            last(node, board, nxt if node.get("share") else board, t, 1)
    return starts


def run(make):
    path = here / "72-all-second-lower-certificate.json"
    certificate = [] if make else json.loads(path.read_text(encoding="utf-8-sig"))
    count = Counter()
    a, b, root = s["S61"]["entry"]()
    entries = s["upper_entries"]
    if not make:
        assert tuple(tuple(item["entry"]) for item in certificate) == entries
    for index, entry in enumerate(entries):
        floor = 7 if entry[0] == "H" else 6
        layout = root
        for w in (entry, H(6, 2), V(8, 2), V(1, 3)):
            assert legal(w, layout, (a, b))
            layout = (*layout, w)
        if make:
            row = {"entry": entry, "plans": prepare(a, b, layout, floor)}
            certificate.append(row)
        else:
            row = certificate[index]
        starts = collect(a, b, layout, floor, row["plans"], count)
        if make:
            row["sprints"] = [s["generate"](a, floor, l, bs)
                              for l, bs in sorted(starts.items())]
        assert len(starts) == len(row["sprints"])
        for (l, bs), sprint in zip(sorted(starts.items()), row["sprints"], strict=True):
            count["sprint_nodes"] += s["replay"](a, floor, l, bs, sprint)
        count["sprint_models"] += len(starts)
        count["entries"] += 1
    if make:
        path.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return dict(count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    print(json.dumps(run(parser.parse_args().generate), indent=2))
