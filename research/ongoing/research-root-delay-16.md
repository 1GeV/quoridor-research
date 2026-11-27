# Either player can defend the standard opening through 16 turns

In the standard two-player game, either player can prevent the other from reaching their goal on any of the attacker's first 16 turns. Both have ten walls. The result applies with the attacker moving first or second. Thus any first-player forced win takes at least 33 half-turns in the worst case, and any second-player forced win takes at least 34. The eventual perfect-play outcome remains open.

## Defensive policy

Normalize the attacker's start to e1. Follow the timed back-row defense used for the 15-turn result. It closes the e-file entry to the last row using Hd8 or He8, attempts to stop the attacker after first arrival at each new rank, and may use two further stops after a lateral move at the same rank. The opening e2 receives Hd2 before the top guard.

Once the guard is installed, accept a certified switch whenever available. One switch places a legal horizontal wall that forces the shortest route to exceed the remaining number of attacker turns. The other uses up to three defensive walls and verifies every intermediate legal attacker reply before accepting the switch. At the end of either switch the defender shuttles between the guard endpoints. The guard prevents an attacker placement from cutting the shuttle edge. A terminal diagonal still requires entering the last row, so the ordinary route-length bound covers the jump.

Each switch proves safety for the remaining horizon on the observed board and stocks. The policy can choose either switch when both are available. Before it switches, its moves equal those of the timed back-row defense. An attack that survives this policy must therefore be a surviving attack against each narrower policy that uses one of the two switches.

## Coverage

| Attacker wall placements by the finish | Coverage |
| --- | --- |
| 0–3 | Exhausted compatible layouts in both move orders |
| 4 | Interior replay and a verified three-placement repair for the outer-file counterexamples |
| 5 | Horizontal counting, all 776 possible first-crossing file sequences for one to three vertical walls, and exact fixed-trace reductions for four or five vertical walls |
| 6 | One-lateral traces discharged by the 15-turn bound and the remaining 72 traces audited across all orientations |
| 7 | One lateral step, 16 possible pawn traces, and a horizontal distance repair for the surviving attacks |
| 8–10 | At least eight forward moves and one ordinary lateral move are needed, exceeding the turn budget |

The five-wall move count separates one lateral step with a retreat from three lateral steps with no retreat. The latter have 64 same-rank traces and 896 multirank traces, computed from all rank multisets and step directions. For the multirank cases, the search replays 523 surviving layout and move-order cases with four vertical walls and 1,304 with five. Lean checks move accounting, the monotonicity of certified switches, the legality of a defensive wall on every subset of the current layout envelope, and the shuttling distance bound. The finite coverage check combines the per-case enumerations and replays.

- [Aggregate checker](research-root-delay-16-complete.mjs) · [Final coverage](research-root-delay-16-complete-check.json)
- [Four-wall branch](parallel-root16-outer-four.md) · [Five-wall branch](parallel-root16-five-multirank-complete.md) · [Six- and seven-wall branches](research-root-delay-16-edge-and-interior.md)
- [Move count](RootTurnSixteen.lean) · [Certified switches](RootCertifiedSwitch.lean) · [Wall legality](WallBatchSchedule.lean) · [Distance bound](RootShuttleLowerBound.lean)

## A uniform deadline for finite wins

Lean also proves that either player's forced win from the standard opening has a deadline of at most 215,082 half-turns. Between wall placements, the game stays in one phase with fixed walls and stocks. There are at most 10,242 live pawn-and-turn states in a phase. Lean checks an explicit injection into codes for 5,121 pawn pairs and two turns. A rank-decreasing winning policy can replace each rank with the number of phase states at or below it. Each wall placement spends one of the 20 available walls, so at most 21 phases contribute to the bound. [Lean proof](PhaseHorizon.lean) · [Verification log](PhaseHorizon.log)
