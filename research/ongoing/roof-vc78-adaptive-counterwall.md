# Local roof frontier: V(c,7) and V(c,8)

**Date:** 2026-11-27. **Scope:** only the two exact reachable states after B's half-turn-34 reply V(c,7) or V(c,8); A is at d8, B at h4, and stocks are (5,6). This is not a root result and does not determine either local state's eventual value. Files for Stages 80–84 were not changed.

## Exact checked counterwall lemma

At either root, the legal A pawn moves are exactly d7 and e8. For every such move, the table gives a concrete legal B wall that preserves both players' static goal routes and cuts the selected shortest A route. Thus the tempting policy “choose one of these shortest-looking pawn steps and then follow its current shortest path” is refuted for all four named cases.

| B's root reply | A pawn | B counterwall | A route before wall (length) | A distance after wall | B distance after wall |
|---|---|---|---|---:|---:|
| V(c,7) | d7 | H(d,6) | d7–d6–c6–c7–c8–c9 (5) | 9 | 12 |
| V(c,7) | e8 | V(c,5) | e8–d8–d7–d6–c6–c7–c8–c9 (7) | 11 | 12 |
| V(c,8) | d7 | V(c,6) | d7–c7–c8–c9 (3) | 7 | 12 |
| V(c,8) | e8 | V(c,6) | e8–d8–d7–c7–c8–c9 (5) | 9 | 12 |

The local lemma has quantifiers: for each r in {V(c,7),V(c,8)} and each legal pawn move m in {d7,e8}, there exists the listed legal wall w such that w deletes an edge of the displayed shortest route, both static routes remain nonempty, and A's new static distance is the old distance plus four. Histories and post-wall shortest-path witnesses are in the JSON. The replay/check script validates the prefix and actions through the shared frontier rule generator, then independently runs BFS on the surviving cell-edge graph.

This is only a route counterexample, not a winning continuation for B. A can place walls, change routes, or use jumps; shortest-path length is not a race theorem.

## Repair search and limits

The existing `roof-vc7-vc8-counterwall-check.py` exhausts 92, 93, 97, and 97 one-wall A repairs (379 total) in the four branches. For each repair it records a legal B pawn reply g4 or i4 and fails to find a suffix in its restricted “fixed pawn route, at most eight moves” test. Audit limitation: that helper treats every geometrically compatible wall as a possible future edge attack, even if it would be illegal because it disconnects B's then-current route. Its negative is therefore only a failure of that conservative certificate filter, **not** an exhaustive refutation of all route-repair certificates against legal play, and certainly not of adaptive play.

A full-rule bounded solve from the two post-counterwall states completed A-win horizons through 15 plies before caps; no outcome certificate was produced. A second bounded run from the particular A repair V(a,5), before B replies, completed A-win horizons through 14 and B-win horizons through 15 in both lines. Prefix replay passed; these are solver diagnostics, not independently replayed negative certificates. The machine-readable files preserve caps and exact histories. No universal local win policy or B strategy has been established.

## Immediate next obligation

Replace the conservative one-edge filter with an exact quantifier over future **legal** B walls and pawn positions, or test a stronger adaptive policy from the V(c,8)–d7–V(c,6) line. Any negative search must remain “unknown” unless its full tree is checked; any route refutation must give a legal concrete history.

Artifacts: [route counterexample JSON](roof-vc78-route-counterexample-check.json) · [replay/BFS checker](roof-vc78-route-counterexample-check.py) · [exact post-counterwall cases](roof-vc78-adaptive-after-counterwall-cases.json) · [bounded-search output](roof-vc78-adaptive-after-counterwall-21.json) · [A=V(a,5) repair roots](roof-vc78-va5-repair-root-15.json) · [counterwall/repair audit](roof-vc7-vc8-counterwall-result.md).
