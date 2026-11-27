# Stage 155. Complete coverage of V(b,5) with three early walls

After the Stage 100 approach, every legal arrival with three early B walls containing V(b,5) is an A win by half-turn 87. The checker covers 2,829 compatible projected layouts. It filters each layout’s eleven possible defender squares by goal connectivity and chooses a policy using the actual square.

Use Stage 153 when H(a,8) is legal, Stages 103–104 when the roof pair is present or can be completed, and Stage 149 when one of its required pairs is present. Three further transfers use the Stage 117 exceptional two-wall policies. If B moves its pawn after the listed A action, the destination lies in the four-step projection. The resulting layout, squares, turn and reserves agree with Stage 117 after the third wall reply to the same action. Stage 117 supplies a win by half-turn 87.

| Earlier pair within the three walls | A action, when legal | Deadline if B spends its final wall |
| --- | --- | ---: |
| H(a,8), V(b,5) | V(b,7) | 75 |
| V(a,7), V(b,5) | c4 | 67 |
| V(a,8), V(b,5) | H(a,7) | 71 |

If B spends its last wall after V(b,7), the resulting board satisfies the five-wall route test from Stage 153. The other two families use three and two reference boards respectively for the same test. Every route uses the three-step projection after B’s wall, and the exact four-step projection is used for the transposed pawn reply.

The remaining thirteen layouts have direct routes with at most one A wall, verified for all 143 eligible layout-and-square pairs. The accompanying file gives the route, deadline and one exact reachable history for each. All checks use the stocks (3,1) at the c5 arrival.

```powershell
Set-Location '../ongoing'
& 'python' -B '155-verify-seam-vb5-illegal-ha8.py'
```

[Verifier](155-verify-seam-vb5-illegal-ha8.py) · [Partition, direct policies and exact histories](155-seam-vb5-illegal-ha8-check.json)
