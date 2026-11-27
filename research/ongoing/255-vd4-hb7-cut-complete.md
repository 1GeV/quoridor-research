# Stages 253–256. Closing both strip cuts after V(b,6)

Take the Stage 251 H(d,5) approach after the half-turn-42 V(d,4) reply in the V(c,8) branch. A starts the approach with three walls and B with three. Require B to place exactly one wall, V(b,6), on half-turns 44 through 56 inclusive and to play a legal pawn move on each of its other turns in that interval. A takes d4, d3, c3, c4, c5 and c6 on its six turns. Then A plays c7 on 57 and B plays H(b,7) or H(c,7) on 58.

For every history of this form, A can play V(b,3) on 59 and force a win by half-turn 83 against all legal B replies. The proof includes the full remaining stock, which is (2,1) after V(b,3). A seeks row 9 and B seeks row 1. Wall placements preserve both ordinary graph routes. The pawn rule gives straight jumps priority over diagonals.

## The cut forces a retreat below row 6

After the 41-half-turn Stage 244 prefix, one exact history is

    Vd4 Hd5 Vb6 d4 g3 d3 g4 c3 g3 c4 g4 c5 g3 c6 g4 c7 Hb7

The position after 58 has A c7, B g4, stocks (3,1), and A to move. At c6 on move 57, c7 was A's only pawn destination within rows 6–9. After the displayed wall reply, the open graph induced by rows 6–9 has component {c6,c7} at A's square. V(b,6) has closed the two west edges from this pocket. H(b,7) closes c7–c8, and the existing V(c,6) closes its two east edges. The graph route through c6–c5 remains open and the verifier reproduces both goal routes and the placement.

For a nonbacktracking grid path of length at most two with both endpoints in rows at least 6, the intermediate vertex also lies in those rows. If it were in row 5, the path would have to leave and re-enter along the same vertical edge, repeating its start. Thus any ordinary step or jump with both endpoints in those rows stays on edges of their induced graph. A further wall can only delete edges. Every winning continuation from this cut must first leave rows 6–9, even if A places more walls or B later moves next to A. [Exact obstruction and repair](253-vd4-hb7-strip-obstruction-check.json)

## Reachability and win certificates

Stage 254 walks the exact legal B pawn successors and permits V(b,6) only once at a legal turn. At each prescribed A turn it checks the move using the actual defender and jump rules. It merges identical states at equal times. At half-turn 56 it retains positions with V(b,6) placed and inventories (3,2). There are 20 such positions. All admit c7 and H(b,7) and leave the same layout. The replay records an exact witness history for each covered defender square.

For 17 positions, the policy starts with V(b,3) and enumerates all B immediate replies. Each child uses an ordinary path to row 9 with at most one extra A wall. A normal finish uses c7–c6–c5–b5–b6–b7–a7–a8–a9. After H(a,8) the route can go through a8–b8–c8–c9. The checker confirms the selected A wall and uses a conservative pawn envelope and goal-route tests for remaining B cuts. A wins by half-turn 79 in all 17.

The three remaining defenders are b3, c4 and d3. After V(b,3), the certificate chooses only legal A pawn moves. The independent replay reconstructs every B action. It covers 693 rows before the final B wall and 27,339 rows over 75 exact layouts after the final wall. Every nonterminal reply reduces a positive rank and every terminal reply wins for A. The starting rank is 24 after half-turn 59. The checker verified 65,589 transitions, including 20,935 final-wall replies.

Stage 256 checks that H(b,7) and H(c,7) are the only compatible placements that delete c7–c8, and that both leave the same two-square pocket. All 20 histories represented in the H(b,7) frontier also allow H(c,7). A plays V(b,3) and then only pawn moves. The independent H(c,7) replay checks 852 live rows, 30,753 spent rows across 75 layouts and 81,249 transitions, including 26,619 final-wall replies. A wins by the same half-turn 83. [Stage 256 replay](256-vd4-hc7-policy-check.json)

Other B replies to c7 and other histories reaching c6 with walls in reserve require further policies. The earlier V(c,8) and standard opening outcomes remain open.

## Reproduction

Run from the archive with assertions enabled. Replay uses the saved policies.

```powershell
$archive = '../ongoing'
$python = 'python'
foreach ($stage in 253, 254, 255, 256) {
    $script = Get-ChildItem -LiteralPath $archive -Filter "$stage-verify-*.py"
    if ($script.Count -ne 1) { throw "Expected one verifier for stage $stage" }
    & $python -B $script.FullName
    if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
}
```

[Exact histories and 17 route policies](254-vd4-hb7-repair-envelope-check.json) · [Near-contact ranked policies](255-vd4-hb7-near-policy.json) · [Independent replay and exact histories](255-vd4-hb7-near-policy-check.json)
