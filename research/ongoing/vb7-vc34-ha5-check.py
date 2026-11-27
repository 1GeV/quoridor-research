"""Shared Ha5 policy for the uncensused Vc3/Vc4 two-wall c7 states. Print JSON."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
V = run_path(str(HERE / "vb7-hb5-family-check.py"))
F = V["F"]
cell, wall, layout, edge = V["cell"], V["wall"], V["layout"], V["edge"]
A, B = cell("c7"), cell("h4")
ANCHORS = ("Vc3", "Vc4")
CENSUS = HERE / "frontier-vb7-c7-pair-census.json"
WEST = ("Va6", "Va7", "Va8")
ROUTES = {key: tuple(map(cell, V["INNER" if key == "Va6" else "OUTER"].split()))
          for key in (*WEST, "guard")}


def select(data):
    scope = {}
    for anchor in ANCHORS:
        partners = sorted(w for w in data["by_first"][anchor]["unresolved"]
                          if len(w) == 3 and w[0] in "HV")
        for w in partners:
            assert anchor in data["by_first"][w]["unresolved"]
            assert all(k not in data["proofs"] for k in (f"{anchor}/{w}", f"{w}/{anchor}"))
        scope[anchor] = partners
    return scope


def reference(prep):
    board = layout(prep)
    starts = set(F["movable"](B, A, V["closed"](board))) | {B}
    assert starts == set(map(cell, ("h4", "g4", "h3", "h5", "i4")))
    for key, trail in ROUTES.items():
        model = layout(prep | {"Va7" if key == "guard" else key})
        for start in starts:
            assert V["certify_route"](model, trail, start, key == "guard") == 6


def certify(base, anchor, partner):
    pair = {anchor, partner}
    for first, second in ((anchor, partner), (partner, anchor)):
        before = layout(base)
        assert V["compatible"](wall(first), before)
        middle = base | {first}
        assert V["placements"](middle, cell("c8"), B)
        assert A in F["movable"](cell("c8"), B, V["closed"](layout(middle)))
        assert V["compatible"](wall(second), layout(middle))
    entry = base | pair
    assert V["placements"](entry, A, B)
    prep = entry | {"Ha5"}
    if not V["compatible"](wall("Ha5"), layout(entry)):
        return {"failure": "Ha5 conflicts with earlier wall"}
    for pawn, row, player in ((A, 9, "A"), (B, 1, "B")):
        if pawn not in V["component"](layout(prep), row):
            return {"failure": f"Ha5 disconnects {player} from row {row}"}
    # Generate just the single immediate B reply layer. All later plies use
    # the common route proof, including arbitrary future legal B walls.
    board = layout(prep)
    rank = 0
    for reply, state in F["actions"]((A, B, 1, (3, 3), board), lambda *fields: fields):
        assert isinstance(state, tuple)
        a, b, side, stocks, actual = state
        assert a == A and side == 0 and stocks[0] == 3
        key = next((w for w in WEST if wall(w) in actual), "guard")
        trail = ROUTES[key]
        if key == "guard":
            if not V["compatible"](wall("Va7"), actual):
                return {"failure": "Va7 placement conflict", "reply": reply}
            actual = tuple(sorted((*actual, wall("Va7")), key=F["wall_index"]))
            if b not in V["component"](actual, 1):
                return {"failure": "Va7 disconnects B", "reply": reply}
        cuts = V["closed"](actual)
        for u, v in zip(trail, trail[1:]):
            if edge(u, v) in cuts:
                name = lambda p: chr(96 + p[0]) + str(p[1])
                return {"failure": "closed route edge", "edge": [name(u), name(v)], "reply": reply}
        # The six open edges also witness A's route after guard placement.
        rank = max(rank, 13 + 2 * (key == "guard"))
    assert rank in (13, 15)
    return {"bound": rank}


def main():
    if sys.flags.optimize:
        raise SystemExit("Run without -O to enable all proof checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, help="recheck the original selection after census updates")
    args = parser.parse_args()
    raw = CENSUS.read_bytes()
    data = json.loads(raw)
    digest = hashlib.sha256(raw).hexdigest()
    scope = select(data) if not args.replay else None
    if args.replay:
        saved = json.loads(args.replay.read_text("utf-8-sig"))
        assert saved["history"] == data["history"]
        scope = saved["scope"]
        if saved["census_sha256"] == digest:
            assert scope == select(data)
        digest = saved["census_sha256"]
    assert set(scope) == set(ANCHORS)
    assert data["history"][-4:] == ["Vb7", "c8", "Hb8", "Vc7"]
    V["check_entry"](data["history"], ())
    base = {action for action in data["history"] if len(action) == 3}
    reference(base | {"Ha5"})
    groups = {}
    for anchor, partners in scope.items():
        assert partners == sorted(set(partners)) and not set(partners).intersection(ANCHORS)
        ranks, gaps = {"13": [], "15": []}, {}
        for w in partners:
            verdict = certify(base, anchor, w)
            if "bound" in verdict:
                ranks[str(verdict["bound"])].append(w)
            else:
                gaps[w] = verdict
        groups[anchor] = {"certified_partners_by_bound": ranks, "gaps": gaps}
    output = {"census_sha256": digest, "history": data["history"], "scope": scope,
              "reference_checks": len(ROUTES) * 5, "groups": groups}
    if args.replay:
        assert saved == output
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

