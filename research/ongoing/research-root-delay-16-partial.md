# Testing the fifteen-turn defense at turn sixteen

The same ten-wall defense survived sixteen attacker turns in both move orders for all geometrically compatible final attacker wall sets of size at most three. The counts by wall stock were 1, 128, 7,952 and 319,520. Attackers may choose the timing and order of their placements during the replay. [Results for zero, one, two and three walls](research-root-delay-16-small-stock-3.json).

Seven attacker walls leave room for only one lateral pawn move before the guarded goal row. Six walls permit at most two. The net file change must be nonzero, so both laterals, if present, have the same direction. The six-wall probes now sample the one- and two-lateral traces separately. Full coverage for four through seven walls is open.

The corridor samples found no winning attack after 18,000 candidate-trace combinations at six walls and 8,000 at seven walls. Candidate wall sets can recur across traces. Guiding the replay by a fixed pawn trace reduced the sample search visits from 15,702,738 to 8,146,416 for six walls and from 7,265,515 to 4,201,080 for seven. The fifteen-turn lower bound still applies. [Six-wall probe](research-root-delay-16-corridors-6-250-fixed.json) · [Seven-wall probe](research-root-delay-16-corridors-7-500-fixed.json).

The shared strip-mask routine agreed with a separate coordinate-graph implementation on 21,777 comparisons across 3,111 compatible layouts. The sample includes every single-wall layout. [Parity results](research-root-strip-parity.json).

For a proposed straight crossing on file x, no attacker placement that closes the x rung can be present before the crossing. Remove those placements from the final attacker set before testing compatibility and both detours for the first defensive placement. At gap 8, test each guard realizable alongside the final wall set. The defender has no earlier horizontal stop at a lower gap before the attacker's first arrival there. A route around each deleted edge in the resulting two-row strip establishes legality for both pawns. Lean checks the two inclusion and route arguments. [Timed stop filter](research-root-timed-stops.mjs) · [Lean proof](RootTimedStop.lean)

```powershell
foreach ($count in 0..3) { node research-root-delay-16-small-stocks.mjs $count --all-crossings }
node research-root-delay-16-corridors.mjs 6 250 --all-crossings --fixed-trace
node research-root-delay-16-corridors.mjs 7 500 --all-crossings --fixed-trace
node research-root-delay-16-corridors.mjs 6 200 --all-crossings --fixed-trace --timed-stops --one-lateral
node research-root-delay-16-corridors.mjs 7 200 --all-crossings --fixed-trace --timed-stops
& 'python' -B research-root-strip-parity.py
```
