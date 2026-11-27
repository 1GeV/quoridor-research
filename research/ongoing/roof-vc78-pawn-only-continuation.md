# Pawn-only continuation audit after the V(c,7)/V(c,8) counterwalls

**Date:** 2026-11-27. **Scope:** the exact histories through A's V(a,5) repair and B's pawn reply g4; A is at d7, B at g4, stocks (4,5). This isolates pawn replies only. B walls are excluded, so a positive case is not a full-rule win.

## V(c,8) branch: exact fixed-route certificate against pawn replies

After the prefix `... V(c,8), d7, V(c,6), V(a,5), g4`, A's deterministic shortest static route is

`d7 – d6 – d5 – c5 – c6 – c7 – c8 – c9` (7 A moves).

A follows that route. At every B turn, the checker expands every legal pawn action under exact Quoridor movement rules, including contact/jump effects; it finds no branch that blocks the next prescribed A move or reaches B's goal. Memoized universal recursion covers 144 states, including all 218 outgoing B pawn edges. Thus this *fixed route* wins if B never places another wall. It is not a certificate against B's five remaining walls.

## V(c,7) branch: exact counterexample to its shortest route

After `... V(c,7), d7, H(d,6), V(a,5), g4`, the selected shortest route is

`d7 – e7 – f7 – f6 – e6 – d6 – c6 – c7 – c8 – c9` (9 A moves).

The legal B pawn-only line `f4, e4, d4, c4, c5, c7` (interleaved with A following the listed route) leaves B on c7 when A's prescribed next step is c7. This is a route refutation only: A can choose another route, and no position-loss claim follows.

## Verifier and quantifiers

`roof-vc78-pawn-only-route-audit.py` replays each entire opening history, computes the shortest static path by BFS, and checks the fixed route recursively. In the positive case its universal quantifier is over every B pawn move at every reached B node; it intentionally omits every B wall. In the negative case the output is an explicit legal B pawn counterline. The full histories, paths, counts, and counterline are in the JSON output.

Combining this with the separate three-half-turn c-file finish lemma gives two distinct pieces of evidence: the V(c,8) repaired branch is safe against all pawn-only continuations on a short fixed route, and a particular later B attempt to cut a b-file route loses to A's c-file finish. The missing quantifier remains all legal B wall replies at the earlier states, with adaptive A continuation. The bounded full-rule search from the V(c,8) repaired/g4 state remains unknown after its cap.

Artifacts: [audit note](roof-vc78-pawn-only-continuation.md) · [checker](roof-vc78-pawn-only-route-audit.py) · [checked data](roof-vc78-pawn-only-route-audit.json) · [full-rule bounded diagnostic](roof-vc78-va5-g4-17.json).

## First wall frontier for the V(c,8) route

After A starts with d6 on the positive pawn-only branch, there are 91 legal B wall replies. Exactly six delete an edge of the prescribed remaining shortest route: H(c,5), H(d,5), V(c,4), H(b,7), H(c,7), H(b,8). Their post-wall static distance pairs (A,B) are respectively (9,15), (10,15), (10,17), (8,15), (7,15), and (8,15). These are route-attack diagnostics, not losses: A may abandon or repair the route. The saved checker reconstructs the exact prefix, enumerates all 91 legal walls, and marks the six cut edges. This gives the next finite obligation for the adaptive branch. [First-wall cut table](roof-vc8-first-wall-cuts.json) · [Checker](roof-vc8-first-wall-cuts.py).

## After each first wall cut: pawn-only continuation status

For each of the six first wall attacks, the exact post-wall position is A=d6, B=g4, A to move, stocks (4,4). A replayed universal search over B's pawn replies only found a fixed shortest A route that wins in five cases if B places no further wall. The routes and exhaustive node/edge counts are in the JSON audit. The exception is H(d,5): it has a unique shortest route of length 10. The checked interleaved line is A:e6, B:f4, A:f6, B:e4, A:f5, B:d4, A:e5, B:c4, A:d5, B:c5; A's prescribed next c5 is then illegal because B occupies it. This only refutes that fixed route; it does not show the state is lost.

| First B wall | A shortest distance | Fixed shortest route survives all later B pawn actions? | Scope |
|---|---:|---|---|
| H(c,5) | 9 | Yes | B places no further walls |
| H(d,5) | 10 | No; unique shortest route has a concrete pawn counterline | Fixed route only |
| V(c,4) | 10 | Yes | B places no further walls |
| H(b,7) | 8 | Yes | B places no further walls |
| H(c,7) | 7 | Yes | B places no further walls |
| H(b,8) | 8 | Yes | B places no further walls |

This separates the unresolved work: full-stock defense still includes B's four remaining walls in every row. A capped full-rule search through the named states produced no outcome certificate; it completed A-win exclusions through 13 plies for H(c,5), H(d,5), V(c,4), H(c,7), and through 15 for H(b,7), H(b,8), then hit node/layout caps. B-win exclusions completed through 16 plies in all six. These are bounded solver diagnostics, not independently replayed negative certificates. [Full-rule search result](roof-vc8-first-wall-cut-search-17.json).


## Adaptive pawn-only certificates after each first wall cut

A separate fixed-layout retrograde analysis now closes the *entire pawn-only subgame* at each of the six exact states after A:d6 and the listed B wall. Unlike the fixed-route test above, this permits A to adapt its pawn choice after every observed B pawn move. For each case, the generator emits the complete reachable rank-decreasing policy tree; an independent Python verifier replays the full opening prefix with the actual stocks (4,4), then verifies every legal pawn action in the restricted zero-wall continuation.

| First B wall | A policy's first move | Certified A win bound | Policy positions | Checked transitions |
|---|---|---:|---:|---:|
| H(c,5) | e6 | 17 half-turns | 231 | 484 |
| H(d,5) | e6 | 21 half-turns | 619 | 1,254 |
| V(c,4) | d5 | 19 half-turns | 265 | 555 |
| H(b,7) | d5 | 15 half-turns | 189 | 398 |
| H(c,7) | d5 | 13 half-turns | 144 | 301 |
| H(b,8) | d5 | 15 half-turns | 189 | 398 |

In particular, the H(d,5) pawn-jump counterline defeats only its unique *fixed shortest route*: the adaptive pawn-only certificate still proves an A win within 21 half-turns. The remaining full-stock obligation is to handle B's four unused walls after any of these first cuts. No certificate here quantifies over those wall actions, and no standard-root claim follows.

Artifacts: [ranked certificates](roof-vc8-first-wall-pawn-tablebase-certificates.json) · [generator using the fixed-board retrograde table](roof-vc8-first-wall-pawn-tablebase-certificates.mjs) · [independent verifier](roof-vc8-first-wall-pawn-tablebase-verify.py) · [verification output](roof-vc8-first-wall-pawn-tablebase-verification.json).

### Additional full-stock projection diagnostic

For the H(c,7) branch, the pawn-only adaptive wall-envelope projection completes at horizon 13 with no projected win after 116 nodes; at horizon 15 it reaches the 6,000-node cap with no proof. This is not an outcome result: the projection only transfers a positive winning certificate, while its completed negative and cap do not establish a loss. [Probe data](roof-vc8-hc7-wall-envelope-probe.json) · [Reproduction script](roof-vc8-hc7-wall-envelope-probe.mjs).
