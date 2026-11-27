# Independent audit of the seven Stage 79 west-approach replies

This is an independent, bounded audit of the exception node in [Stage 79](79-west-approach.md). It adds no Stage number and makes no claim about the game-theoretic value of the node.

## Exact history and state

Replay the exact prefix in `79-verify-west-approach.py` from the empty standard board. By rounds, the half-turns are:

| Round | A | B |
|---|---|---|
| 1 | e2 | e8 |
| 2 | e3 | e7 |
| 3 | e4 | e6 |
| 4 | e5 | e4 |
| 5 | e6 | e3 |
| 6 | H(d,2) | d3 |
| 7 | e7 | H(d,8) |
| 8 | d7 | H(f,8) |
| 9 | c7 | H(h,8) |

Thus at half-turn 19 A, at c7, legally places H(b,2). B is at d3; the walls are H(d,2), H(d,8), H(f,8), H(h,8), H(b,2); stocks after A's move are (8,7). Each of the seven listed B replies is a legal half-turn-20 move. After any listed wall reply stocks are (8,6); after pawn reply e3 they remain (8,7).

## Checked obstruction to the prescribed policy

B's legal reply **H(b,7)** is a concrete counterexample to applying the c8/repair policy uniformly: H(b,7) deletes the edge c7–c8, so A cannot begin that policy with c8. The exact-state legality/move check gives c8 unavailable after this reply. The same immediate obstruction occurs after B's H(c,7), which also deletes c7–c8.

This is a counterexample to the *prescribed continuation*, not a B winning line, not a proof that A lacks another move, and not a result for the game.

## Seven-reply audit

The following checks use the exact wall geometry and pawn coordinates after half-turn 20. “Repair” means the specific H(a,7) response assumed by `deferred_repair` after B later plays H(b,8).

| B reply | c8 legal? | c8–c9 open? | Specific issue for c8/repair |
|---|---:|---:|---|
| e3 | yes | yes | B's ordinary goal distance is 3, so the verifier's `clock >= 4` precondition fails. This is a gap in that sufficient argument, not a counterexample to A. |
| H(b,7) | **no** | yes | c7–c8 is cut. |
| H(b,8) | yes | **no** | Direct exit is cut. The proposed detour needs a separate check; the current helper's `won_after` assertion fails on this layout, so it does not certify that detour. |
| H(c,7) | **no** | yes | c7–c8 is cut. |
| V(a,7) | yes | yes | H(a,7) is not a legal repair; additionally V(a,7) blocks b8–a8 in the proposed suffix. |
| V(a,8) | yes | yes | H(a,7) is not a legal repair, and V(a,8) blocks b8–a8. |
| V(b,7) | yes | yes | H(a,7) is not a legal repair, and V(b,7) blocks c8–b8. |

The `won_after` failure in the H(b,8) row is specifically a failure of the helper's bridge-edge assertion for its proposed suffix, not proof that the pawn route loses. In the e3 row, the failed clock precondition likewise leaves the continuation unresolved. No row here is promoted to a game-outcome claim.

## Reproduction / integration criterion

Using the specified Python 3.13 interpreter, replay the prefix with `move_prefix`; for each of the seven replies, assert the resulting stock and enumerate A's legal pawn moves. The minimum policy regression is:

1. B's H(b,7) reply is accepted as legal.
2. c8 is absent from A's legal moves in that child, and H(c,7) has the same property.
3. The c8/repair policy must therefore not label either child certified without a different A continuation.
4. Keep the e3 clock case and H(b,8) detour as **unresolved by this check** unless their continuations receive separate certificates.

These tests establish the limitation of the stated policy only; they do not resolve the opening node.

A replay checker now verifies all seven replies, including the two c7–c8 cuts and the three concrete later obstructions in the vertical-wall cases: 79-verify-exceptions.py · 79-exception-check.json. These remain policy counterexamples only.
