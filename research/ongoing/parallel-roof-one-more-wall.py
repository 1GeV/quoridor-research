"""Verify a sprint with one more attack after the preemptive delaying wall."""
from functools import cache
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SETUP = run_path(str(HERE / "parallel-roof-preemptive-wall.py"))
SOLVER, ROOF = (SETUP[key] for key in ("SOLVER", "ROOF"))
SLOTS, EDGES = (SETUP[key] for key in ("SLOTS", "EDGES"))
compatible = SOLVER["RULES"]["compatible"]
FLOOR = 6
NORTHWEST_ATTACK = ("H", 1, 8)


class StripSprint(SOLVER["Sprint"]):
    def replies(self, b, a):
        result = {b, *(self.ordinary[b] - {a})}
        if a not in self.ordinary[b]:
            return result
        straight = (2 * a[0] - b[0], 2 * a[1] - b[1])
        if straight in self.ordinary[a]:
            result.add(straight)
            if straight in self.upper:
                # An unseen wall cannot delete this straight landing.
                return result
        result.update(self.ordinary[a] - {b, straight})
        return result


class RaceWithOneAttack:
    def __init__(self, layout, all_repairs=False, floor=FLOOR):
        self.layout = layout
        self.all_repairs = all_repairs
        self.floor = floor
        self.base = StripSprint(ROOF["deleted"](layout), floor)
        self.recovery = cache(self.recovery)
        self.repair_models = cache(self.repair_models)
        self.attacks = {}
        for wall in SLOTS:
            if compatible(wall, layout) and any(min(p[1], q[1]) >= floor for p, q in EDGES[wall]):
                model = StripSprint(ROOF["deleted"]((*layout, wall)), floor)
                self.attacks[wall] = (
                    model,
                    SOLVER["from_goal"](model.ordinary, 9),
                    SOLVER["from_goal"](model.ordinary, 1),
                )

    def repair_models(self, attack):
        actual = (*self.layout, attack)
        model = self.attacks[attack][0]
        lower = [
            wall for wall in SLOTS if compatible(wall, actual)
            and all(min(p[1], q[1]) < self.floor for p, q in EDGES[wall])
        ]
        prior_components = self.components(model)
        repairs = {}
        for wall in SLOTS:
            if (not all(p in model.upper and q in model.upper for p, q in EDGES[wall])
                    or not compatible(wall, actual)
                    or any(not compatible(wall, (other,)) for other in lower)):
                continue
            recovery = StripSprint(ROOF["deleted"]((*actual, wall)), self.floor)
            if self.components(recovery) == prior_components:
                repairs[wall] = recovery
        return repairs

    @staticmethod
    def components(model):
        unvisited = set(model.upper)
        components = set()
        while unvisited:
            start = min(unvisited)
            reached, pending = {start}, [start]
            for p in pending:
                for q in (model.ordinary[p] & model.upper) - reached:
                    reached.add(q)
                    pending.append(q)
            unvisited -= reached
            components.add(frozenset(reached))
        return components

    def recovery(self, attack, a, b, turns):
        model = self.attacks[attack][0]
        if model.rank(a, b, turns) is not None:
            return "pawn", model.rank(a, b, turns)
        if turns > 1 and (self.all_repairs or attack == NORTHWEST_ATTACK):
            for wall, repair in self.repair_models(attack).items():
                if all(repair.rank(a, q, turns - 1) is not None for q in repair.replies(b, a)):
                    return "wall", wall
        return None

    def policy(self, root, walls, deadline):
        base = self.base

        @cache
        def choose(a, b, turns):
            if not turns or b[1] == 1 or base.optimistic_a.get(a, 82) > turns:
                return None
            for move in base.a_moves(a, b):
                if move[1] == 9:
                    return move
                if turns == 1:
                    continue
                if not all(choose(move, nxt, turns - 1) is not None for nxt in base.replies(b, move)):
                    continue
                # One attacking wall spends B's reply, so the next A
                # position has one more action than on a pawn reply.
                for w in walls:
                    _, north, south = self.attacks[w]
                    if move in north and b in south and self.recovery(w, move, b, turns) is None:
                        break
                else:
                    return move
            return None

        rank = choose(*root, deadline)
        return choose, rank

    def verify(self, root, walls, deadline, choose):
        todo = [(None, None, *root, deadline)]
        checked = set()
        used_repairs = set()
        actual_moves = ROOF["movable"]
        upper = self.base.upper
        while todo:
            attack, repair, a, b, turns = todo.pop()
            state = attack, repair, a, b, turns
            if state in checked:
                continue
            assert turns > 0 and b[1] > 1
            next_repair = repair
            if repair is not None:
                model = self.repair_models(attack)[repair]
                move = model.rank(a, b, turns)
            elif attack is None:
                model = self.base
                move = choose(a, b, turns)
            else:
                model = self.attacks[attack][0]
                outcome = self.recovery(attack, a, b, turns)
                assert outcome is not None
                if outcome[0] == "wall":
                    next_repair = outcome[1]
                    used_repairs.add(next_repair)
                    model = self.repair_models(attack)[next_repair]
                    move = a
                else:
                    move = outcome[1]
            if repair == next_repair:
                assert move in set(actual_moves(a, b, model.closed)) & upper
            checked.add(state)
            if move[1] == 9:
                continue
            # Regenerate replies with the rule helpers rather than using
            # the search's reply table.
            # Replay with the full pawn generator on both possible boundary
            # states. Deletions of other edges can only remove these moves.
            replies = {b, *actual_moves(b, move, model.closed)}
            if move in SETUP["REPLAY"]["open_neighbors"](b, model.closed):
                straight = (2 * move[0] - b[0], 2 * move[1] - b[1])
                if straight not in upper:
                    boundary_edge = SOLVER["edge"](move, straight)
                    replies.update(actual_moves(b, move, model.closed | {boundary_edge}))
            for nxt in replies:
                todo.append((attack, next_repair, move, nxt, turns - 1))
            if attack is None:
                for wall in walls:
                    after = self.attacks[wall][0].closed
                    if (ROOF["goal_distance"](move, 9, after) is not None
                            and ROOF["goal_distance"](b, 1, after) is not None):
                        todo.append((wall, None, move, b, turns))
        return len(checked), sorted(used_repairs)


def summarize_policy(race, a, b, multiplicity):
    deadline = 9
    admitted = tuple(sorted(race.attacks))
    choose, chosen = race.policy((a, b), admitted, deadline)
    try:
        if chosen is None:
            return None
        total, repairs = race.verify((a, b), admitted, deadline, choose)
    finally:
        choose.cache_clear()
    return {
        "sprint_floor": race.floor,
        "checked_policy_nodes": total,
        "candidate_attacks": len(admitted),
        "A_turns_with_attack": deadline + 1,
        "safe_repair_walls_used": repairs,
        "B_immediate_wall_replies_in_this_entry": multiplicity,
    }


def check(all_repairs=False):
    first_replies = {"b5", "c4", "c6", "d5", "strip-preserving wall"}
    grouped = [
        (name, a, b, layout)
        for name, a, b, layout, *_ in SETUP["successors"]()
        if name in first_replies
    ]
    assert len(grouped) == len(first_replies) and len({x[3] for x in grouped}) == 1
    race = RaceWithOneAttack(grouped[0][3], all_repairs)
    base_a, base_b, layout = grouped[-1][1:]
    assert grouped[-1][0] == "strip-preserving wall"
    first_walls_preserving_the_wider_strip = sum(
        all(min(p[1], q[1]) < FLOOR for p, q in EDGES[w])
        and ROOF["can_place"](w, layout, (base_a, base_b))
        for w in SLOTS
    )
    output = {}
    for name, a, b, _ in grouped:
        multiplicity = first_walls_preserving_the_wider_strip if name == "strip-preserving wall" else 0
        output[name] = summarize_policy(race, a, b, multiplicity)
        assert output[name] is not None
    exact_replies, wider_strip = {}, {}
    for wall in SLOTS:
        if (any(min(p[1], q[1]) >= FLOOR for p, q in EDGES[wall])
                and ROOF["can_place"](wall, layout, (base_a, base_b))):
            first_wall = f"{wall[0]}({chr(96 + wall[1])},{wall[2]})"
            after = (*layout, wall)
            race_with_first_wall = RaceWithOneAttack(after, all_repairs)
            exact_replies[first_wall] = summarize_policy(race_with_first_wall, base_a, base_b, 1)
            race_with_first_wall.recovery.cache_clear()
            race_with_first_wall.repair_models.cache_clear()
            if exact_replies[first_wall] is None:
                wider = RaceWithOneAttack(after, all_repairs, floor=5)
                recovery = summarize_policy(wider, base_a, base_b, 1)
                if recovery is not None:
                    wider_strip[first_wall] = recovery
                wider.recovery.cache_clear()
                wider.repair_models.cache_clear()
    return {
        "projected_first_replies": output,
        "explicit_first_wall_replies": exact_replies,
        "explicit_first_walls_with_wider_strip": wider_strip,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-repairs", action="store_true")
    print(json.dumps(check(parser.parse_args().all_repairs), indent=2))
