"""Independent bounded replay checker for frontier-exact-belief.mjs."""
from collections import deque
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
cell, raw_wall = F["parse_cell"], F["parse_wall"]
SLOTS, NEIGHBORS, EDGES = (R[k] for k in ("SLOTS", "NEIGHBORS", "EDGES"))
compatible, deleted, movable = (R[k] for k in ("compatible", "deleted", "movable"))
edge = R["edge"]
GOAL = (9, 1)
FORMAT = "quoridor-exact-belief-v1"


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def wi(w):
    o, x, y = w
    return (y - 1) * 16 + (x - 1) * 2 + (o == "V")


def order(ws):
    return tuple(sorted(ws, key=wi))


def sq(p):
    return chr(p[0] + 96) + str(p[1])


def parse_sq(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-i][1-9]", s) is not None,
            "Malformed square")
    return cell(s)


def wn(w):
    return w[0] + chr(w[1] + 96) + str(w[2])


def wall(label):
    require(isinstance(label, str) and re.fullmatch(r"[HV][a-h][1-8]", label) is not None,
            "Malformed wall label")
    return raw_wall(label)


def parse_wall_list(raw):
    require(isinstance(raw, list), "Wall list must be an array")
    result = tuple(map(wall, raw))
    require(len(set(result)) == len(result), "Duplicate wall identity")
    require(result == order(result), "Wall identities are not canonical")
    return result


def cell_id(p):
    return (p[1] - 1) * 9 + p[0] - 1


def edge_label(e):
    a, b = sorted((cell_id(e[0]), cell_id(e[1])))
    def from_id(n):
        return chr(97 + n % 9) + str(n // 9 + 1)
    return from_id(a) + "-" + from_id(b)


def goal(p, side):
    return p[1] == GOAL[side]


def reached(start, row, layout):
    blocked = deleted(layout)
    queue = deque((x, row) for x in range(1, 10))
    seen = set(queue)
    while queue:
        p = queue.popleft()
        for q in NEIGHBORS[p]:
            if q not in seen and edge(p, q) not in blocked:
                seen.add(q)
                queue.append(q)
    return start in seen


def footprint(layout, a, b, turn, horizon):
    """Relaxed traces include stays, all nonbacktracking jumps and inspected edges."""
    blocked = deleted(layout)
    opened = {p: tuple(q for q in NEIGHBORS[p] if edge(p, q) not in blocked)
              for p in NEIGHBORS}
    pairs = {(a, b)}
    observed = set()
    side = turn
    for _ in range(horizon):
        nxt = set()
        for pa, pb in pairs:
            own, other = ((pb, pa) if side else (pa, pb))
            # Staying is a relaxed edge-free action and lets wall turns consume plies.
            nxt.add((pa, pb))
            for q in opened[own]:
                observed.add(edge(own, q))
                destinations = (q,) if q != other else tuple(
                    z for z in opened[other] if z != own)
                if q == other:
                    # Includes the straight-priority inspection edge and every
                    # possible perpendicular edge, even when straight is open.
                    observed.update(edge(other, z) for z in opened[other])
                for dest in destinations:
                    if goal(dest, side):
                        continue
                    nxt.add((pa, dest) if side else (dest, pb))
        pairs = nxt
        side ^= 1
    return observed


def read_case(case):
    require(isinstance(case, dict) and case.get("attacker") in ("A", "B"),
            "Invalid case/attacker")
    require(type(case.get("attackerWalls", True)) is bool, "Invalid attacker wall option")
    entry = case.get("entry", {})
    raw_pos = entry.get("position")
    require(isinstance(raw_pos, list) and len(raw_pos) == 3, "Malformed entry position")
    a, b = map(parse_sq, raw_pos[:2])
    require(a != b and raw_pos[2] in ("A", "B"), "Invalid entry pawn/turn")
    turn = "AB".index(raw_pos[2])
    require(not goal(a, 0) and not goal(b, 1), "Entry is already terminal")
    stocks = entry.get("stocks")
    require(isinstance(stocks, list) and len(stocks) == 2
            and all(type(x) is int and 0 <= x <= 10 for x in stocks),
            "Invalid stocks")
    base = parse_wall_list(entry.get("walls"))
    require(len(base) + sum(stocks) <= 20, "Impossible inventory")
    for i, w in enumerate(base):
        require(compatible(w, base[:i]), "Conflicting entry walls")
    require(type(case.get("horizon")) is int and 1 <= case["horizon"] <= 40,
            "Invalid horizon")
    require(all(reached(p, GOAL[s], base) for s, p in enumerate((a, b))),
            "Entry pawn has no route")
    return (a, b, turn, tuple(stocks), base)


def classify(case, root):
    a, b, turn, _, base = root
    seen = footprint(base, a, b, turn, case["horizon"])
    available = [w for w in SLOTS if compatible(w, base)]
    vis = tuple(w for w in available if EDGES[w] & seen)
    hid = tuple(w for w in available if not EDGES[w] & seen)
    return seen, vis, hid


def board_ids(base, visible, hidden):
    return order((*base, *visible, *hidden))


def wall_status(base, visible, hidden, w, pawns):
    layout = board_ids(base, visible, hidden)
    if not compatible(w, layout):
        return "conflict"
    after = (*layout, w)
    cut = "".join("AB"[i] for i in range(2) if not reached(pawns[i], GOAL[i], after))
    return "route-" + cut if cut else "legal"


def decode_state(raw):
    require(isinstance(raw, list) and len(raw) == 6, "Malformed certificate row")
    pos, stock, left, rv, ro, choice = raw
    require(isinstance(pos, list) and len(pos) == 3 and pos[2] in ("A", "B"),
            "Malformed certificate position")
    a, b = map(parse_sq, pos[:2])
    require(a != b, "Overlapping pawns")
    require(isinstance(stock, list) and len(stock) == 2
            and all(type(x) is int and 0 <= x <= 10 for x in stock),
            "Malformed certificate stock")
    require(type(left) is int and left > 0, "Malformed rank/horizon")
    v = parse_wall_list(rv)
    require(isinstance(ro, list) and len(ro) > 0, "Empty belief set")
    omega = tuple(map(parse_wall_list, ro))
    require(omega == tuple(sorted(set(omega), key=lambda h: tuple(map(wi, h)))),
            "Belief histories are duplicated or unsorted")
    require(choice is None or isinstance(choice, str), "Malformed policy action")
    return (a, b, "AB".index(pos[2]), stock[0], stock[1], left, v, omega), choice


def projected_moves(s, layout):
    a, b, turn = s[:3]
    pawns = (a, b)
    raw = movable(pawns[turn], pawns[1-turn], deleted(layout))
    return set(raw)


def verify_projection(s, base, seen):
    a, b, turn, _, _, _, v, omega = s
    projected = projected_moves(s, board_ids(base, v, ()))
    for h in omega:
        exact = projected_moves(s, board_ids(base, v, h))
        require(exact == projected, "Hidden layout changes projected pawn legality")
        # Every adjacent edge and every edge inspected beyond an occupied adjacent
        # pawn lies in the immutable finite-horizon footprint.
        blocked = deleted(board_ids(base, v, h))
        opened = lambda p: [q for q in NEIGHBORS[p] if edge(p, q) not in blocked]
        own, other = ((b, a) if turn else (a, b))
        inspected = {edge(own, q) for q in opened(own)}
        if other in opened(own):
            inspected.update(edge(other, q) for q in opened(other))
        require(inspected <= seen, "Omitted pawn/jump-priority inspection edge")
    return projected


def legal_actions(s, base, vis, hid, attacker, seen, allow_attacker_walls, only=None):
    a, b, turn, sa, sb, left, v, omega = s
    require(left > 0, "No action at zero horizon")
    pawns = (a, b)
    projected = verify_projection(s, base, seen)
    actions = []
    for dest in sorted(projected):
        label = sq(dest)
        if only is not None and label not in only:
            continue
        nxt = None if goal(dest, turn) else (
            (a, dest, 0, sa, sb, left - 1, v, omega) if turn
            else (dest, b, 1, sa, sb, left - 1, v, omega))
        actions.append((label, nxt, turn if nxt is None else None))

    stock = (sa, sb)[turn]
    own = turn == attacker
    if stock == 0 or (own and not allow_attacker_walls):
        return actions
    new_stock = (sa - (turn == 0), sb - (turn == 1))
    for w in vis:
        if only is not None and wn(w) not in only:
            continue
        statuses = [wall_status(base, v, h, w, pawns) == "legal" for h in omega]
        if own:
            if all(statuses):
                child = (a, b, turn ^ 1, new_stock[0], new_stock[1],
                         left - 1, order((*v, w)), omega)
                actions.append((wn(w), child, None))
        elif any(statuses):
            selected = tuple(h for h, ok in zip(omega, statuses) if ok)
            child = (a, b, turn ^ 1, new_stock[0], new_stock[1],
                     left - 1, order((*v, w)), selected)
            actions.append((wn(w), child, None))
    if not own and (only is None or "hidden" in only):
        extensions = set()
        for h in omega:
            for w in hid:
                if wall_status(base, v, h, w, pawns) == "legal":
                    extensions.add(order((*h, w)))
        if extensions:
            child = (a, b, turn ^ 1, new_stock[0], new_stock[1],
                     left - 1, v,
                     tuple(sorted(extensions, key=lambda h: tuple(map(wi, h)))))
            actions.append(("hidden", child, None))
    return actions


def verify_certificate(case, result):
    require(result.get("status") == "certified-candidate", "Not a positive certificate")
    root0 = read_case(case)
    a, b, turn, stocks, base = root0
    seen_edges, vis, hid = classify(case, root0)
    cert = result.get("certificate")
    require(isinstance(cert, dict), "Missing certificate")
    verify_footprint(result, seen_edges, vis, hid)
    attacker = "AB".index(case["attacker"])
    rows = {}
    for raw in cert.get("rows", []):
        s, choice = decode_state(raw)
        require(s not in rows, "Duplicate certificate state")
        sa, sb = s[3], s[4]
        require(sa <= stocks[0] and sb <= stocks[1], "Stock exceeds entry")
        require(s[5] <= case["horizon"], "State exceeds horizon")
        for w in s[6]:
            require(w in vis, "Visible set contains a nonvisible wall")
        for h in s[7]:
            require(all(w in hid for w in h), "Hidden identity in wrong category")
            require(all(compatible(w, board_ids(base, s[6], ())) for w in h),
                    "Hidden layout conflicts with visible/base walls")
            for i, w in enumerate(h):
                require(compatible(w, h[:i]), "Hidden walls overlap")
        rows[s] = choice

    root = (a, b, turn, stocks[0], stocks[1], case["horizon"], (), ((),))
    require(root in rows, "Missing root row")
    todo, reached_rows = deque([root]), {root}
    transitions = {"pawn": 0, "attackerVisibleWall": 0,
                   "defenderVisibleWall": 0, "defenderHidden": 0}
    belief_observations = 0
    while todo:
        s = todo.popleft()
        require(s in rows, "Missing policy state")
        a, b, turn, _, _, left, _, omega = s
        choice = rows[s]
        actions = legal_actions(s, base, vis, hid, attacker, seen_edges,
                                case.get("attackerWalls", True),
                                {choice} if turn == attacker else None)
        if turn == attacker:
            options = {name: (child, winner) for name, child, winner in actions}
            require(choice in options, "Attacker policy selects an illegal action")
            selected = [options[choice]]
            if choice.startswith("H") or choice.startswith("V"):
                transitions["attackerVisibleWall"] += 1
            else:
                transitions["pawn"] += 1
        else:
            require(choice is None, "Defender row must cover every legal action")
            require(actions, "Defender has no represented action")
            selected = []
            for name, child, winner in actions:
                if name.startswith(("H", "V")):
                    transitions["defenderVisibleWall"] += 1
                elif name == "hidden":
                    transitions["defenderHidden"] += 1
                    belief_observations += len(child[7])
                else:
                    transitions["pawn"] += 1
                selected.append((child, winner))
        for child, winner in selected:
            if child is None:
                require(winner == attacker, "Policy permits defender to reach its goal")
                continue
            require(child[5] == left - 1, "Certificate rank did not decrease")
            require(child in rows, "Missing successor response")
            if child not in reached_rows:
                reached_rows.add(child)
                todo.append(child)
    require(reached_rows == set(rows), "Certificate contains unreachable rows")
    return {"name": case["name"], "winner": case["attacker"],
            "horizon": case["horizon"], "rows": len(rows),
            "transitions": transitions, "beliefSuccessorObservations": belief_observations,
            "footprintEdges": len(seen_edges)}


def verify_footprint(result, seen, vis, hid):
    expected_edges = [edge_label(e) for e in sorted(
        seen, key=lambda e: tuple(sorted((cell_id(e[0]), cell_id(e[1])))))]
    require(result.get("footprint") == expected_edges, "Probe footprint mismatch")
    require(result.get("footprintEdges") == len(seen), "Probe footprint count mismatch")
    require(result.get("visibleSlots") == len(vis) and result.get("hiddenSlots") == len(hid),
            "Probe wall classification count mismatch")


def verify_probe(case, result):
    root0 = read_case(case)
    seen, vis, hid = classify(case, root0)
    verify_footprint(result, seen, vis, hid)
    base_a, base_b, base_t, base_stocks, base = root0
    attacker = "AB".index(case["attacker"])
    allow = case.get("attackerWalls", True)
    report = []
    for probe_spec, probe_result in zip(case.get("probes", []), result.get("probes", []), strict=True):
        s = (base_a, base_b, base_t, base_stocks[0], base_stocks[1],
             case["horizon"], (), ((),))
        steps = []
        for name in probe_spec["path"]:
            acts = legal_actions(s, base, vis, hid, attacker, seen, allow, {name})
            matches = [(child, winner) for n, child, winner in acts if n == name]
            require(len(matches) == 1 and matches[0][0] is not None,
                    "Probe path is illegal or ambiguous")
            child = matches[0][0]
            step = {"move": name, "belief": len(child[7])}
            if name == "hidden":
                step["legalExtensions"] = sum(
                    wall_status(base, s[6], h, w, s[:2]) == "legal"
                    for h in s[7] for w in hid)
            steps.append(step)
            s = child
        require(probe_result["steps"] == steps, "Probe step or hidden-extension count mismatch")
        require(probe_result["position"] == [sq(s[0]), sq(s[1]), "AB"[s[2]]],
                "Probe position mismatch")
        require(probe_result["stocks"] == [s[3], s[4]] and probe_result["left"] == s[5],
                "Probe turn/resources mismatch")
        require(probe_result["visible"] == [wn(w) for w in s[6]], "Probe visible set mismatch")
        omega_names = [[wn(w) for w in h] for h in s[7]]
        require(probe_result["beliefLayouts"] == omega_names, "Exact belief set mismatch")
        require(probe_result["belief"] == len(s[7]) and
                probe_result["hiddenPerLayout"] == len(s[7][0]), "Belief size mismatch")
        require(probe_result["layouts"] ==
                [parse_wall_list(raw) in s[7] for raw in probe_spec.get("layouts", [])],
                "Probe layout membership mismatch")
        queries = {w["wall"] for w in probe_spec.get("walls", [])}
        emitted_names = {
            n for n, _, _ in legal_actions(s, base, vis, hid, attacker, seen, allow, queries)
        } if s[5] else set()
        for wall_spec, observed in zip(probe_spec.get("walls", []), probe_result.get("walls", []), strict=True):
            w = wall(wall_spec["wall"])
            statuses = [wall_status(base, s[6], h, w, s[:2]) for h in s[7]]
            kind = "visible" if w in vis else "hidden" if w in hid else "unavailable"
            require(observed["wall"] == wn(w)
                    and observed["kind"] == kind
                    and observed["legalHistories"] == statuses.count("legal")
                    and observed["emitted"] is (wn(w) in emitted_names),
                    "Candidate wall legality/emission mismatch")
            samples = []
            for raw in wall_spec.get("layoutSamples", []):
                h = parse_wall_list(raw)
                samples.append(statuses[s[7].index(h)] if h in s[7] else "not-in-belief")
            require(observed["samples"] == samples, "Per-history sample mismatch")
        report.append({"steps": steps, "belief": len(s[7]), "walls": probe_result["walls"]})
        for key, expected in probe_spec.get("expected", {}).items():
            require(probe_result[key] == expected, "Fixture expectation failed: " + key)
    return report


def expect_rejected(fn, label):
    try:
        fn()
    except (AssertionError, KeyError, TypeError, ValueError, IndexError):
        return
    raise AssertionError("Tampering accepted: " + label)


def verify_all(source, payload):
    require(payload.get("format") == FORMAT, "Wrong result format")
    cases = source.get("cases")
    results = payload.get("results")
    require(isinstance(cases, list) and isinstance(results, list)
            and len(cases) == len(results), "Case/result count mismatch")
    reports = []
    positives = probe_count = 0
    for case, result in zip(cases, results):
        require(result.get("case") == case and result.get("name") == case.get("name"),
                "Embedded case differs from trusted input")
        if case.get("search") is False:
            require(result.get("status") == "probe-only" and "certificate" not in result,
                    "Unexpected proof in probe-only case")
            report = {"name": case["name"], "outcome": "transition-regression"}
        elif result.get("status") == "certified-candidate":
            report = verify_certificate(case, result)
            positives += 1
        else:
            # Capped and bounded nonwins are not theorem results. This runner
            # accepts them for future experiments but verifies no claim about them.
            require(result.get("status") in
                    ("capped", "no-uniform-win-within-horizon") and
                    "certificate" not in result, "Unknown status or unexpected proof")
            report = {"name": case["name"], "outcome": result["status"]}
        if case.get("probes") or "probes" in result:
            probes = verify_probe(case, result)
            probe_count += len(probes)
            report["probes"] = probes
        for key, expected in case.get("expected", {}).items():
            actual = report[key] if key in report else result[key]
            require(actual == expected, "Case expectation failed: " + key)
        reports.append(report)
    return {"reports": reports, "positiveCertificates": positives,
            "transitionProbes": probe_count}


def tamper_regressions(source, payload):
    cases = {case["name"]: (case, result)
             for case, result in zip(source["cases"], payload["results"], strict=True)}
    case, result = cases["Two-ply proof covers actual defender hidden and visible branches"]
    checked = []

    def corrupt_certificate(label, mutation):
        broken = deepcopy(result)
        rows = broken["certificate"]["rows"]
        hidden = next(row for row in rows if row[4][0])
        mutation(rows, hidden)
        expect_rejected(lambda: verify_certificate(case, broken), label)
        checked.append(label)

    corrupt_certificate("missing defender successor", lambda rows, hidden: rows.remove(hidden))
    corrupt_certificate("illegal attacker choice", lambda rows, hidden: hidden.__setitem__(5, "a1"))
    corrupt_certificate("empty belief set", lambda rows, hidden: hidden[4].clear())
    corrupt_certificate("missing hidden history", lambda rows, hidden: hidden[4].pop())
    corrupt_certificate("reused slot", lambda rows, hidden: hidden[4][0].append(hidden[4][0][0]))
    corrupt_certificate("malformed wall label",
                        lambda rows, hidden: hidden[4][0].__setitem__(0, hidden[4][0][0] + "x"))
    corrupt_certificate("rank tampering", lambda rows, hidden: hidden.__setitem__(2, 2))

    case, result = cases["Adjacent-pawn jump-priority footprint and hidden projection"]
    broken = deepcopy(result)
    # B starts at d4 next to A at c4 and inspects c4-b4 for a straight jump.
    broken["footprint"].remove("b4-c4")
    broken["footprintEdges"] -= 1
    expect_rejected(lambda: verify_probe(case, broken), "omitted straight-jump inspection edge")
    checked.append("omitted straight-jump inspection edge")

    case, result = cases["Hidden extension then universal attacker wall legality"]
    broken = deepcopy(result)
    broken["probes"][0]["walls"][0]["emitted"] = True
    expect_rejected(lambda: verify_probe(case, broken), "existential attacker wall legality")
    checked.append("existential attacker wall legality")
    return checked


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run the checker without Python optimization.")
    require(len(sys.argv) == 3 or (len(sys.argv) == 4 and sys.argv[3] == "--regression"),
            "Usage: python frontier-exact-belief-verify.py CASES.json RESULT.json [--regression]")
    source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    payload = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))
    report = verify_all(source, payload)
    if len(sys.argv) == 4:
        report["tamperRejections"] = tamper_regressions(source, payload)
    print(json.dumps(report, indent=2))

