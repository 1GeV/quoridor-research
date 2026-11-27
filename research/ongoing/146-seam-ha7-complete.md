# Stage 146. All H(a,7) triples resolved

The three H(a,7) triples left after Stage 145 admit full-rule A wins from b5. For each triple the checker replays a standard-opening history to half-turn 56 with A at b5, B at f4, A to move and reserves (3,1). The winning policy covers all fifteen possible B squares in the Stage 122 projection for each of these three layouts.

| Three placed walls | A's guard | B observations after the guard | A wins by |
| --- | --- | ---: | ---: |
| H(a,7), H(a,8), V(b,7) | H(a,1) | 68 | 81 |
| H(a,7), V(a,8), V(b,7) | H(a,1) | 68 | 81 |
| H(a,7), V(b,8), V(d,5) | H(a,8) | 70 | 69 |

After the Stage 100 seam repair on half-turn 43, the common suffix starts with B e4, A d4, B f4, A d3, B e4, A c3, B f4, A c4. B places the first two walls of the witness before A c5 and A b5 respectively, then plays H(a,7). The accompanying record gives the full histories.

The guard verifier checks wall legality for every possible B square. It then checks every compatible and legal final B placement and every exact B pawn destination. If B places its last wall, the checked fixed-board pawn bound is available. Each surviving route obeys the current walls and the projected occupancy and wall-cut tests of Stages 143 and 145.

Together Stages 143–146 resolve all 426 previously open triples containing H(a,7). One of these triples admits no legal arrival under the goal-route test. The other 425 have full-rule A wins from the checked projection. The remaining obligations for the b5 approach are 963 triples without H(a,7). These span 487 parent pairs. Across all starts, 2,652 of 3,139 projected layouts with two early B walls are covered.

```powershell
Set-Location '../ongoing'
& 'python' -B '146-verify-seam-ha7-complete.py'
```

[Verifier](146-verify-seam-ha7-complete.py) · [Exact histories, deadlines and remaining cases](146-seam-ha7-complete-check.json)
