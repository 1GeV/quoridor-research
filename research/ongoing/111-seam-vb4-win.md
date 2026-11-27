# Stage 111 — V(b,4) and the crossing at row 6

Use the Stage 100 approach. Suppose V(b,4) was B's only wall through half-turn 54. It closes c5–b5 while leaving c6–b6 open. A plays c6 and wins by half-turn 71 against every legal continuation.

If B replies H(a,7), A plays c7. If B replies V(b,6), A places H(c,5). Against any other reply A crosses to b6. The verifier checks each prescribed move, including the effect of a possible earlier wall on the pawn edge and the goal routes after H(c,5). After B's next reply, use the route in the certificate. A may place one additional wall before following that route.

The proof uses the seventeen projected B squares after exactly five ordinary pawn moves from f4. On a wall reply it retains the B squares that have a route after that placement. One observation covers all pawn replies by allowing a stay, every ordinary move, and every two-edge path via A in the current graph. Both goal components and the defender projection verify each stored route and any optional A wall. The checker covers all 80 first observations and all 6,122 second observations. The longest continuation lasts seventeen half-turns from c5. The certificate includes a legal standard-opening history through H(c,5) in the V(b,6) reply.

The sole unresolved one-wall seam layout is now V(b,6). The V(c,4) seam still has uncovered multiwall layouts. The standard opening remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '111-verify-seam-vb4-win.py'
```

The command replays the saved certificate. The optional `--generate` flag searches the bounded route family to regenerate it.

[Checker](111-verify-seam-vb4-win.py) · [Certificate](111-seam-vb4-win-check.json)

