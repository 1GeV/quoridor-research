# Reusing the Vc8 last-wall win policy across different layouts

This experiment uses the Stage 256 Hc7 policy after A plays Vb3 at half-turn 59,
with A at c7, B at b3, c4 or d3, and stocks (2,1). It compares reuse on a
different initial B wall at half-turn 58 with reuse after B spends its last
wall at half-turn 60.

- At half-turn 58 the three legal prefixes have 228 B wall alternatives,
  including the three Hc7 controls. The full Hc7 policy passes all controls and
  none of the 225 other starts. Allowing it to choose a different stored tail
  after B's last wall also passes none of these alternate starts.
- In the Hc7 branch at half-turn 60, there are 208 legal (B square, last wall)
  cases across 70 layouts. The stored Ha1 policy tail passes in 202 cases
  across 68 layouts, counting the original Ha1. The Ha8 and Hb8 templates
  cover three cases each. Together these three templates cover every immediate
  last-wall reply and preserve the half-turn-83 deadline. For the immediate
  reply cohort, the 70 original per-layout templates store 30,511 rows and the
  three selected templates store 1,471. The verifier checks every assigned
  reply against its actual layout. The greedy cover provides a verified upper
  bound on the number of templates needed. Stage 256 already solves this
  branch. The standard opening and the earlier wall alternatives remain open.

The replay uses the actual target layout for each state. At an A turn it
checks the source pawn action in the target's legal move set. At a B turn it
enumerates all target legal actions, including the diagonals enabled by a
blocked straight jump. While B still has a wall, that placement must be a
legal move and consumes one ply and one wall. After it is spent, A's stored
tail uses only pawn moves. Each reachable child must admit a strictly smaller
rank, and each terminal must be an A win. A rejected entry gives no game
value. This is a replay of reusable policies. Runtime and proof-size savings
on the broader search frontier remain to be measured.

Run the Python verifier with assertions enabled from this directory.

    python -B vc8-ranked-policy-transport.py

Compare the JSON to vc8-ranked-policy-transport.json. The source certificate
and exact histories come from Stages 254–256. The abstract rank-transfer
argument is in frontier-rank-transfer.lean. Pawns and walls in the replay
follow the rules in the imported independent Python verifier.
