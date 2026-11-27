# Stage 135. Rerouting after V(c,2)

Use the Stage 132 approach. Consider the A turn after half-turn 54 when A reached d3, V(c,2) is present, and A has no legal pawn move into files a–c. The verifier finds 80 distinct exact positions. From 78 of them A can enter files a–c within four A actions, against every intervening legal B reply.

The calculation uses a common geometric fact. On the reference layout with V(c,2), the eastern region of files d–i and rows 3–8 has one boundary edge, d4–c4. Any legal layout with A in this region preserves that edge. If A is at d4 and B occupies c4, a path from d4 to row 9 must continue from c4 to one of b4, c3 or c5. The first open option is a straight jump when b4 is available and a diagonal otherwise. If c4 is vacant, A steps to it. This also certifies a legal move to d4 followed by the west crossing when B is in rows 3–9. The intermediate defender move cannot reach row 1 by an ordinary step from those rows or by a jump through d4.

Four initial positions use d4 immediately. One uses H(d,4). In 71 positions A places V(d,3) and then uses the available crossing, d4, or a legal H(d,4) or H(c,4) placement. The certificate checks every B reply at each of those choices. The H(e,4) and V(b,3) layouts each use a backward jump to d5 before a bounded crossing policy. At each recursive A choice the checker tests every legal B reply and decreases the remaining horizon.

The two positions outside this certificate have A at d3 and B at d4 with reserves (3,2). Their extra wall in addition to V(c,2) is H(c,3) or H(d,3). Both block d3–d4. The replay records reachable histories for the 80 positions. The western arrivals and the remainder of the V(c,5) frontier still require win policies.

```powershell
Set-Location '../ongoing'
& 'python' -B '135-verify-vc7-vc2-reroute.py'
```

[Verifier](135-verify-vc7-vc2-reroute.py) · [Exact histories and bounds](135-vc7-vc2-reroute-check.json)

