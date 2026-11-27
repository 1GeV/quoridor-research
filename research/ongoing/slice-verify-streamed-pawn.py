"""Verify a streamed strategy with walls on at most one side."""
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from runpy import run_path
import argparse
import json
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "slice-verify-pawn-certificate.py"))
REF = CHECK["REF"]
ID, CELL, ACTIONS = (REF[name] for name in ("wall_index", "parse_cell", "actions"))
EDGES = REF["rules"]["EDGES"]
PAWN, CLOSED, LAYOUTS, COMPONENT = (
    REF[key] for key in ("movable", "closed", "wall_layouts", "goal_component"))
TERMINAL_A, TO_CELL, INDEX = (
    CHECK[key] for key in ("TERMINAL_A", "to_cell", "index_of"))
WALLS = {ID(wall): wall for wall in REF["SLOTS"]}
WALL_EDGES = {index: EDGES[wall] for index, wall in WALLS.items()}
CELLS = tuple(TO_CELL(i) for i in range(81))
WALL_ACTION_BASE = TERMINAL_A + 3
SPOOL_ROW = struct.Struct("<II")


def layout_key(anchors):
    packed = 0
    for wall in anchors:
        packed = packed * 128 + wall
    return packed


def partition_number(packed):
    return ((packed * 2654435761) & 0xffffffff) >> 25


class PendingSeeds:
    def __init__(self, real, directory, files):
        self.partitioned = real
        self.directory = directory
        self.files = files
        self.normal = defaultdict(set)
        self.writers = {}
        self.remaining = set()
        self.active = None
        self.states = {}
        self.final_phase = False

    def add(self, stocks, anchors, state):
        assert not self.final_phase
        if sum(stocks) or not self.partitioned:
            self.normal[stocks, anchors].add(state)
            return
        packed = layout_key(anchors)
        partition = partition_number(packed)
        if partition not in self.writers:
            self.writers[partition] = self.files.enter_context(
                (self.directory / str(partition)).open("xb"))
            self.remaining.add(partition)
        self.writers[partition].write(SPOOL_ROW.pack(packed, state))

    def begin_partition(self, partition):
        assert self.partitioned and type(partition) is int
        assert not self.normal and not self.states and partition in self.remaining
        if not self.final_phase:
            for writer in self.writers.values():
                writer.close()
            self.final_phase = True
        path = self.directory / str(partition)
        incoming = defaultdict(set)
        with path.open("rb") as src:
            while rows := src.read(SPOOL_ROW.size * 8192):
                for layout, state in SPOOL_ROW.iter_unpack(rows):
                    incoming[layout].add(state)
        path.unlink()
        self.remaining.remove(partition)
        self.active = partition
        self.states = incoming

    def pop(self, stocks, anchors):
        if sum(stocks) or not self.partitioned:
            return self.normal.pop((stocks, anchors))
        packed = layout_key(anchors)
        assert self.active == partition_number(packed)
        return self.states.pop(packed)

    def known_above(self, stock):
        return any(sum(level) > stock for level, _ in self.normal)

    def is_empty(self):
        return not (self.normal or self.remaining or self.states)


def verify(certificate, summary, *, publish=True, bit_components=False):
    with TemporaryDirectory(prefix="slice-check-", dir=certificate.resolve().parent) as temporary:
        with ExitStack() as files:
            return verify_with_spool(certificate, summary, publish, Path(temporary), files, bit_components)


def reference_family(base, root_stocks):
    assert root_stocks == (0, 4)
    generator = run_path(str(HERE / "frontier-vb7-c4-after-double-cut.py"))
    history, states, reply_pairs, _ = generator["rebuild"]()
    assert set(generator["REPLAY"](history)[4]) == set(base)
    starts = []
    for state in states:
        a, b, turn, actual, layout = state
        assert turn == 1 and a == CELL("c4") and actual[0] == 3
        assert set(base).issubset(layout)
        extra = tuple(sorted(map(ID, set(layout) - set(base))))
        assert len(extra) == 4 - actual[1]
        starts.append(((0, actual[1]), extra, INDEX(state)))
    assert len(set(starts)) == len(starts) == 3306 and reply_pairs == 6603
    return starts, history, reply_pairs


def reference_vb5_h4_family(base, root_stocks, scope):
    assert root_stocks == (0, 4)
    generator = run_path(str(HERE / "slice-c7-vb5-h4-queries.py"))
    history, reference, queries = generator["rebuild"]()
    assert history == scope["history"]
    assert set(generator["wall_label"](slot) for slot in base) == set(reference)
    available = {query["added"][0]: query for query in queries}
    chosen = scope["seedWalls"]
    assert chosen and chosen == sorted(set(chosen)) and set(chosen) <= available.keys()
    base_prefix = history[:-4]
    starts, pairs = [], 0
    for label in chosen:
        query = available[label]
        states = []
        for order in query["reply_orders"]:
            first, second = order
            state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
            for action in (*base_prefix, first, "c7", second, "Vc5"):
                state = dict(ACTIONS(state, CHECK["identity"]))[action]
            states.append(state)
        assert len(states) == 2 and states[0] == states[1]
        a, b, turn, stock, layout = states[0]
        assert (a, b, turn, stock) == (CELL("c7"), CELL("h4"), 1, (3, 3))
        added = set(layout) - set(base)
        assert set(base) <= set(layout) and len(added) == 1
        assert generator["wall_label"](next(iter(added))) == label
        starts.append(((0, stock[1]), tuple(map(ID, added)), INDEX(states[0])))
        pairs += len(states)
    assert len(starts) == len(set(starts)) == scope["seedCount"]
    return starts, history, pairs


def verify_with_spool(certificate, summary, publish, temporary, files, bit_components=False):
    data, = json.loads(summary.read_text("utf-8-sig"))
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in data["history"]:
        state = dict(ACTIONS(state, CHECK["identity"]))[action]
    a, b, turn, stock, base = state
    assert data.get("actualStock", list(stock)) == list(stock)
    pawn_names = [chr(96 + cell[0]) + str(cell[1]) for cell in (a, b)]
    assert data["position"] == [*pawn_names, "AB"[turn]]
    base_closed = CLOSED(base)
    components = None
    if bit_components:
        helper = run_path(str(HERE / "slice-bit-route-components.py"))
        components = helper["make_components"](base_closed, WALL_EDGES)
    proof = data["certificate"]
    winner = ("A", "B").index(proof.get("winner", "A"))
    defender = 1 - winner
    wall_owner = ("A", "B").index(proof["wallOwner"]) if "wallOwner" in proof else defender
    goal_rows = (9, 1)
    winner_terminal = TERMINAL_A + winner
    initial_stock = proof["rootStock"]
    assert type(initial_stock) is int and initial_stock > 0
    mixed = "stocks" in proof
    if mixed:
        assert "wallOwner" not in proof
        root_stocks = tuple(proof["stocks"])
        assert len(root_stocks) == 2 and sum(root_stocks) == initial_stock
    else:
        root_stocks = tuple(initial_stock if side == wall_owner else 0 for side in (0, 1))
    assert all(type(n) is int and 0 <= n <= real for n, real in zip(root_stocks, stock))
    pending = PendingSeeds(proof.get("partitioned", False), temporary, files)
    family = data.get("family")
    if family is None:
        pending.add(root_stocks, (), INDEX(state))
    else:
        assert winner == 0
        if family == "V(b,5)-c4-reference":
            starts, family_history, reply_pairs = reference_family(base, root_stocks)
        else:
            assert family == "V(b,5)-c7-h4"
            starts, family_history, reply_pairs = reference_vb5_h4_family(base, root_stocks, data)
        assert data["seedCount"] == len(starts)
        for allocation, anchors, index in starts:
            pending.add(allocation, anchors, index)
    previous_stock = initial_stock
    reached_rows = total_groups = terminal_count = total_edges = 0
    maximum_rank = [0] * (initial_stock + 1)
    starting_rank = None
    with certificate.open(encoding="utf-8") as records:
        for line in records:
            row = json.loads(line)
            if isinstance(row, dict):
                assert row.keys() == {"partition"}
                pending.begin_partition(row["partition"])
                previous_stock = 0
                continue
            if mixed:
                wall_stock, extra, encoded, a_stock = row
                assert type(a_stock) is int
                allocation = (a_stock, wall_stock - a_stock)
            else:
                wall_stock, extra, encoded = row
                allocation = tuple(wall_stock if side == wall_owner else 0 for side in (0, 1))
            assert type(wall_stock) is int
            assert all(0 <= n <= maximum for n, maximum in zip(allocation, root_stocks))
            anchors = tuple(extra)
            assert len(anchors) == initial_stock - wall_stock and tuple(sorted(set(anchors))) == anchors
            assert 0 <= wall_stock <= previous_stock
            if wall_stock != previous_stock:
                assert not pending.known_above(wall_stock)
                previous_stock = wall_stock
            seeds = pending.pop(allocation, anchors)
            assert seeds and len(encoded) % 3 == 0
            rows = {index: (rank, action) for index, rank, action in
                    zip(encoded[::3], encoded[1::3], encoded[2::3], strict=True)}
            assert len(rows) * 3 == len(encoded)
            if family is None and wall_stock == initial_stock:
                assert starting_rank is None and not anchors
                starting_rank = rows[INDEX(state)][0]
            exits = []
            if wall_stock:
                layout = tuple(sorted((*base, *(WALLS[w] for w in anchors)), key=ID))
                graph = CLOSED(layout)
                anchor_set = set(anchors)
                for trial_wall, trial in LAYOUTS(layout):
                    wall_index = ID(trial_wall)
                    next_anchors = tuple(sorted((*anchor_set, wall_index)))
                    upper, lower = (components(next_anchors) if bit_components else
                                    (COMPONENT(trial, 9), COMPONENT(trial, 1)))
                    exits.append((wall_index, next_anchors, upper, lower))
            else:
                graph = base_closed.union(*(WALL_EDGES[w] for w in anchors))
            for index, (rank, action) in rows.items():
                assert 0 <= index < TERMINAL_A and rank >= 1
                maximum_rank[wall_stock] = max(maximum_rank[wall_stock], rank)
                side = index % 2
                if side == defender:
                    assert action == -1
                else:
                    assert (
                        0 <= action < TERMINAL_A
                        or action == winner_terminal
                        or (allocation[winner]
                            and action - WALL_ACTION_BASE in WALLS)
                    )
            visited = set(seeds)
            todo = list(seeds)

            for index in todo:
                rank, action = rows[index]
                side = index % 2
                a_index, b_index = index // 162, index // 2 % 81
                ap, bp = CELLS[a_index], CELLS[b_index]
                own, other = (bp, ap) if side else (ap, bp)
                matched = False
                for target in PAWN(own, other, graph):
                    if target[1] == goal_rows[side]:
                        assert side == winner, (anchors, ap, bp, target)
                        if action == winner_terminal and not matched:
                            terminal_count += 1
                            total_edges += 1
                            matched = True
                        continue
                    child = INDEX((ap if side else target, target if side else bp,
                                   side ^ 1, (), ()))
                    if side == winner and child != action:
                        continue
                    matched = True
                    total_edges += 1
                    assert rows[child][0] < rank
                    if child not in visited:
                        visited.add(child)
                        todo.append(child)
                if allocation[side]:
                    spent = list(allocation)
                    spent[side] -= 1
                    successor_stocks = tuple(spent)
                    if bit_components:
                        a_square, b_square = 1 << a_index, 1 << b_index
                    for wall_index, next_anchors, a_route, b_route in exits:
                        if side == winner and action != WALL_ACTION_BASE + wall_index:
                            continue
                        preserves_routes = (
                            a_square & a_route and b_square & b_route if bit_components
                            else ap in a_route and bp in b_route
                        )
                        if preserves_routes:
                            pending.add(successor_stocks, next_anchors, index ^ 1)
                            total_edges += 1
                            matched = True
                assert matched
            assert rows.keys() == visited
            reached_rows += len(rows)
            total_groups += 1
            if publish and total_groups % 100_000 == 0:
                print(json.dumps({"verified_layout_groups": total_groups,
                                  "verified_positions": reached_rows}),
                      file=sys.stderr, flush=True)
    assert pending.is_empty()
    assert (reached_rows, total_groups, terminal_count) == (
        proof["rows"], proof["groups"], proof["terminalEdges"])
    if family is None:
        assert starting_rank is not None
        scope = {"root_position": data["position"], "real_stock": list(stock)}
        bound = starting_rank + sum(maximum_rank[:-1])
    else:
        scope = {"family_entry_history": family_history,
                 "starting_positions": len(starts), "reply_pairs": reply_pairs}
        if family == "V(b,5)-c7-h4":
            scope["seed_walls"] = data["seedWalls"]
        bound = sum(maximum_rank)
    result = {**scope, "winner": "AB"[winner], "certified_stock": list(root_stocks), "full_rule_states": reached_rows,
              "layout_groups": total_groups, "replayed_edges": total_edges,
              "terminal_edges": terminal_count,
              "half_turn_bound": bound}
    if publish:
        print(json.dumps(result, indent=2))
        summary.with_name(summary.stem + "-verification.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--certificate", type=Path, default=HERE / "slice-c4-three-wall-proof.jsonl")
    parser.add_argument("--summary", type=Path, default=HERE / "slice-c4-three-wall-proof-summary.json")
    parser.add_argument("--bit-components", action="store_true")
    args = parser.parse_args()
    verify(args.certificate, args.summary, bit_components=args.bit_components)


if __name__ == "__main__":
    main()
