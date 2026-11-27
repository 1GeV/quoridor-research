# Stage 176. A protected b5 corridor through the H(c,3) branch

Append Hc3, Ve3, Vd4, d6, g3, e6, g4, e5 to the Stage 174 prefix. At half-turn 49, A is at e5, B at g4 with the turn, and reserves are (3,2). Against every remaining legal B action, A can reach b5 by half-turn 63 using e4–e3–d3–c3–b3–b4–b5. If B spends both walls by half-turn 64, A forces a win by half-turn 77.

On the reference graph e4, e3, d3, c3 and b3 have degree two. The verifier checks every compatible attack on unused approach edges, using both players' required routes and an envelope of B's possible squares. It proves there is no legal first cut. In a second pass it checks pawn separation before each B reply through half-turn 64. Without adjacency, B's pawn moves are ordinary, so the checker tracks one ordinary step per pawn turn and a stay per wall turn separately. This gives 19, 19 and 18 projected squares for zero, one and two B walls respectively.

For the two-wall outcome, the proof starts with a route verified against every projected B pawn continuation. It lists every compatible earlier wall that could cut the route on the reference board. If an actual hidden wall cuts the route, the policy moves to the corresponding reference layout with that wall included. Goal connectivity eliminates wall placements already illegal on the larger graph. Each recursion reveals a distinct wall, and at most two can be revealed. This leaves ten verified route nodes across all legal layouts with B's stock exhausted.

The prefix to e5 includes exact B choices on turns 44, 46 and 48. The result applies to all continuations from e5/g4 with the given wall layout and stocks. The approach after H(c,3) still needs coverage before e5. Zero and one early wall remain open at b5. The bounded Stage 175 experiment found no c5 approach certificate for the four Stage 174 blockers. Its caps allow only two exact exchanges and fixed route leaves, with a restricted list of preparatory walls.

Run the replay with assertions enabled from the delivery directory.

    & 'python' -B '176-verify-d6-hc3-b5-corridor.py'

[Verifier](176-verify-d6-hc3-b5-corridor.py) · [Exact history, envelopes and sprint tree](176-d6-hc3-b5-corridor-check.json) · [Stage 175 capped probe](175-d6-seam-blocker-approaches-check.json)
