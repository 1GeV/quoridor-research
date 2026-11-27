# Stage 84 — Bounded search on the six remaining roof replies

The predecessor follows A's d8 on half-turn 33 from the standard opening. B is at h4 and moves next with reserves (5,7). Stages 80 and 82 provide route certificates for 100 of B's 106 legal replies. This run examines the remaining six walls H(b,8), V(a,7), V(a,8), V(b,7), V(c,7), and V(c,8). After each, A moves next with reserves (5,6).

The later V(b,7) defense covers all 101 A starts and prevents A from reaching row 9 within 19 half-turns of that branch. [Bounded certificate and independent replay](frontier-vb7-tempo.md)

The full-rule bounded solver used 21 half-turns, at most 75,000 nodes and 50,000 distinct wall layouts per side. The independent replay checker confirmed every history reaches its recorded position and correctly reports **unknown** for all six. No candidate certificate was emitted.

| B's reply | A win excluded through | B win excluded through | Where A search capped | Where B search capped |
|---|---:|---:|---:|---:|
| H(b,8) | 7 | 18 | 75,000 nodes | 50,000 layouts |
| V(a,7) | 5 | 18 | 50,000 layouts | 50,000 layouts |
| V(a,8) | 5 | 18 | 50,000 layouts | 50,000 layouts |
| V(b,7) | 5 | 18 | 50,000 layouts | 50,000 layouts |
| V(c,7) | 13 | 18 | 50,000 layouts | 50,000 layouts |
| V(c,8) | 9 | 18 | 50,000 layouts | 50,000 layouts |

The “excluded through” columns mean only that no forced win was found within the completed horizons. Because every row hits a node or layout cap, this establishes neither a local game outcome nor any claim about the standard opening. A separate pawn-only adaptive-envelope scan found no bounded A win through 13 half-turns on V(c,7); it capped at 17. It found none through 9 on V(c,8), then capped at 11. That relaxation does not allow A to place walls, so its bounded negatives cannot rule out a wall strategy.

The result narrows the next computation choice: V(c,7) has the deepest completed A horizon, while H(b,8) exhausts the node cap first. Rather than enlarge every case indiscriminately, focus the next search on a wall-response policy for V(c,7) and a proof-producing compression of defender wall replies.

[Input cases](frontier-roof-six-cases.json) · [Search output](frontier-roof-six-21-results.json) · [Independent replay](frontier-roof-six-verification.json) · [Solver](frontier-solve.mjs) · [Verifier](frontier-verify.py)

Reproduce from this directory with node frontier-solve.mjs frontier-roof-six-cases.json frontier-roof-six-21-results.json 21 75000 50000 race finish, followed by python frontier-verify.py frontier-roof-six-21-results.json.
## A protected-suffix policy does not cover V(c,7)

The first one-action policy scan at V(c,7) enumerated every legal A action (pawn move or wall), then all legal B replies. It searched for a pawn suffix from each resulting node that survives every later single-wall cut and the race clock. No first A action had even one B reply with such a suffix; the best candidates covered 0 of 98–102 replies. This rules out only the restricted “one A action, then a single globally protected pawn suffix” template. It is not a local loss result: A may need an adaptive multi-step route/repair policy.

[One-action scan source](frontier-roof-one-action-policy.py) · [Summary](frontier-roof-one-action-policy.json)
A second one-action scan starts after the exact line d8, V(a,7); c8, H(b,8). It considered all A pawn and visible-wall actions, followed by every B reply, and searched each child for a suffix protected against any later wall. No action covered all 93–103 replies; the best, V(b,6), covered only 4 of 93. This rules out another restricted template only, not A's position.

[Va7 scan and summary](frontier-roof-va7-repair-scan.py) · [Results](frontier-roof-va7-repair-scan.json)
