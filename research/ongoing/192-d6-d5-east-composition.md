# Stage 192. The d5/g4 position after H(c,3), V(e,3), V(d,4) is an A win

Under standard two-player 9×9 rules, replay this prefix from e1/e9 with ten walls per player. Each row lists consecutive half-turns, with A on odd numbers.

| Half-turns | Actions |
| --- | --- |
| 1–10 | e2, e8, e3, e7, e4, e6, e5, e4, e6, e3 |
| 11–20 | Hd2, d3, e7, Hd8, f7, Hf8, g7, Hh8, Hb2, d4 |
| 21–30 | Hf2, d3, Va3, e3, Hh2, f3, g8, g3, f8, h3 |
| 31–40 | e8, h4, d8, Vc8, d7, Vc6, Va5, g4, d6, Vc4 |
| 41–44 | d5, Hc3, Ve3, Vd4 |

At this position A is on d5, B is on g4, and A to move has three walls against two. A can play d6 on half-turn 45 and force arrival on row 9 by half-turn 91 against every legal continuation by B. The bound is 47 more half-turns from the stated position. All wall placements must preserve both static routes. Pawn moves use the ordinary, straight-jump and diagonal-jump rules, with straight jumps taking precedence. The game ends on first goal arrival.

## Exhaustive partition

| Branch | Histories after the specified A moves | Continuation |
| --- | ---: | --- |
| B immediately plays Vd6 after d6 | 1 | Stage 191 policy from d6/g4 at half-turn 46 |
| A plays e6 and can then take the ordinary step to e5 | 5,294 | Stage 185 uniform entry or Stage 184 exact f5 entry |
| A plays e6, e5 is blocked, and B has one wall left | 16 | Eight full-state representatives from Stage 191 |
| A plays e6, e5 is blocked, and B has zero walls left | 274 | 138 wall layouts from Stage 190 |

Stage 186 enumerates all 77 legal B replies after A:d6 and every legal B reply after A:e6 whenever that step is available. Vd6 is the only first reply that blocks e6. Of the 5,294 successful e5 entries, 5,292 satisfy the east-region predicate and two reach the exact f5 entry. For each of the sixteen one-wall interruptions, the wall is Hd5 or He5 and B's pawn moved to f4, g3, g5 or h4. The two orders give exactly the same wall set, pawns, turn and reserves. With two walls spent, 136 wall sets occur in both orders and two occur in one order. Intermediate Stages 187–189 give partial entry repairs. The final composition uses the ranked continuations below for all 138 spent layouts.

## Ranked policy and validation

For each fixed-layout phase the certificate contains a positive rank for each reachable continuation. At an A turn the verifier checks the selected pawn move. At a B turn it recomputes and checks every legal pawn reply. Every checked edge stays inside the phase with smaller rank or goes to the A goal. After B exhausts its reserve, the policy may disregard A's unused walls. Stage 190 uses this argument directly for 134 layouts. In each of the four layouts He5/Hg5, He5/Ve6, He5/Vf5 and He5/Vf6 the two-player pawn-only subgame is a B win within 38 half-turns. A instead places Va7 legally and a fixed-layout pawn policy then wins within 42 half-turns. Stage 190 checks 113,891 states and 220,414 transitions for the A policies, with a separate replay for the four restricted B wins.

Stage 191 applies the same rank decrease to every pawn edge while B still has one wall. At each reached B turn the verifier separately enumerates every legal wall placement by checking compatibility and both required routes. It matches each resulting position to a fixed-layout pawn win or, in 24 instances, checks that A may place Va7 before entering the fixed-layout pawn win. This changes the phase strictly because B has no wall left. The verifier computes the longest branch of the resulting policy by taking a maximum over the actual legal reply menu and counting each wall turn. The replay covers 208,660 states, 398,213 pawn edges, and 93,421 B wall edges. The resulting deadlines are 83–87 for Hd5, 91 for He5, and 91 for Vd6. These are upper bounds for the supplied policies.

Stage 192 re-enumerates Stage 186 and checks the case split against the saved summaries of the rank replays and the e5 entry predicate. Run the rank replays separately before relying on their summaries. Each phase ends by a strict decrease of a finite rank or exits to an already verified finite win, which establishes the full-rule quantifier.

    $quoridorPy = 'python'
    & $quoridorPy -B '185-verify-d6-e5-entry-region.py'
    & $quoridorPy -B '190-verify-d6-two-wall-ranked-policies.py'
    & $quoridorPy -B '191-verify-d6-one-wall-ranked-policies.py'
    & $quoridorPy -B '192-verify-d6-d5-east-composition.py'

[Stage 186 frontier](186-d6-e5-direct-frontier-check.json) · [Stage 190 policies](190-d6-two-wall-ranked-policies.json) · [Stage 190 replay](190-d6-two-wall-ranked-check.json) · [Stage 191 policies](191-d6-one-wall-ranked-policies.json) · [Stage 191 replay](191-d6-one-wall-ranked-check.json) · [Stage 192 replay](192-d6-d5-east-composition-check.json)

The immediate predecessor after Ve3 still requires coverage of B's alternatives to Vd4 on half-turn 44. Earlier Hc3 alternatives and the standard-opening outcome remain open.
