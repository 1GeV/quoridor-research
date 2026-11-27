# Occupancy-dependent sprints after the six exceptional upper replies

Start after the exact Stage 56 history and A's H(b,2) on half-turn 19. Let B put one of the six walls outside the Stage 61 six-action certificate on half-turn 20.

**Theorem.** A wins from each of these six positions under the two conditions below. The published certificate gives the strategy and the bounds.

1. Every subsequent B wall preserves the induced graph of the indicated sprint strip, including during preparation.
2. During preparation, all actual walls and unused candidates are geometrically compatible and their augmented graph gives g7 a route to row 9 and every square in rows 1 through 6 a route to row 1.

| Half-turn 20 B wall | Sprint strip | Further A walls at most | Sprint actions at most | Finishing half-turn at most |
|---|---|---:|---:|---:|
| H(a,8) | Rows 7–9 | 4 | 6 | 39 |
| H(b,8) | Rows 7–9 | 6 | 8 | 47 |
| V(c,7), V(d,7), V(e,7), V(f,7) | Rows 6–9 | 6 | 8 | 47 |

For H(a,8), the candidates in mask order are H(f,2), H(h,2), V(a,3), and H(c,6). The last wall removes the c6–c7 and d6–d7 approaches to the only remaining file for entering row 9. Its slower approach can change which defender occupancies are reachable during the sprint. For the other five replies, the candidates are H(f,2), H(h,2), H(a,1), H(c,1), H(e,1), and H(g,1). The horizontal barriers at gaps two and one leave opposite ends open when complete.

## Proof

The policy has a preparation phase with A fixed at g7. Its model stores the actual walls through half-turn 20 and the subset of candidates already placed. At a preparation decision the row gap is at least two. The verifier checks this at every reached decision. Ordinary B moves in the actual layout form a subset of ordinary moves on the model, and a new B wall projects to a stay. Each candidate is legal in the actual game by the augmentation hypothesis and edge inclusion. The model table covers all of these replies and sends play to a recorded sprint start. There are eight available A walls after half-turn 19, so the certified preparations fit the stock.

In the sprint, retain that model wall subset and use the current pawn pair and a positive remaining-turn counter. Each action in the certificate is a model-legal A move in the strip. Its availability survives actual wall deletions preserving the strip by the Stage 61 move argument, now at the indicated lower boundary. Every actual B reply projects into the following explicit set. Include the unchanged B position, every ordinary open model neighbor except the A pawn, and, if B has an open model edge to A, every other open model neighbor of A. This last set allows all two-edge nonbacktracking jumps through A, even diagonals suppressed by straight-jump priority. It contains every actual jump after lower deletions. Including the B stay covers wall placement. It also lets the model use an extra option when B has no legal pass in the actual game.

The replay checks that each B reply before the finish leaves B outside row 1 and has a successor entry at counter one smaller. Counter one therefore prescribes an immediate A goal. The bounds follow by adding the number of placed candidates to the assigned sprint counter at each recorded entry. Later B walls need only preserve the strip once sprinting begins.

## Certificate audit

The generator uses an optimistic movement graph to limit the sprint ranks it looks for. Its path estimates are unnecessary for the proof. The separate replay script reads the saved tables and checks every outgoing reply from the prescribed preparation and sprint nodes. It regenerates move legality and uses the displayed rule for the larger B reply set. Run the replay with the specified Python executable and assertions enabled. It reported the following counts.

| B wall | Preparation decisions | Sprint entries | Sprint nodes |
|---|---:|---:|---:|
| H(a,8) | 14 | 30 | 816 |
| H(b,8) | 30 | 34 | 1,822 |
| V(c,7) | 30 | 34 | 2,271 |
| V(d,7) | 30 | 34 | 2,311 |
| V(e,7) | 30 | 34 | 2,323 |
| V(f,7) | 30 | 34 | 2,372 |

With Stages 60 and 61, this assigns a conditional policy to each of the 112 legal B wall placements at half-turn 20. The 112 cases include several distinct strip and augmentation conditions. Uncovered replies still include subsequent walls changing the required strip or breaking the chosen preparation. The immediate B pawn replies to H(b,2) already belong to the Stage 57 table under its conditions. The full-stock third-roof position and standard opening remain open.

[Stage 61](61-upper-rank-preparation.md) · [Generator](62-verify-occupancy-sprints.py) · [Certificate](62-occupancy-sprints-check.json) · [Replay script](62-replay-occupancy-sprints.py)
