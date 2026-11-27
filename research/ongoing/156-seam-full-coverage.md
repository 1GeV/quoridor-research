# Stage 156. Full-rule win after the V(c,4) seam cut

At half-turn 42 of the recorded standard-opening history, B has just placed V(c,4), A is at d5 and has the turn, B is at f4, and the stocks are (4,4). **A forces a win by half-turn 91 against every legal continuation.**

A places V(d,3) and follows the Stage 100 route d4–d3–c3–c4–c5. This forces arrival at c5 on half-turn 53 without either pawn having reached a goal. The Stage 103 separation check makes each earlier B pawn move ordinary. At A's next turn after B's half-turn 54 action, count the new B walls since the V(d,3) repair and select the matching certificate.

| Early B walls | Universal deadline | Certificate |
| ---: | ---: | --- |
| 0 | 71 | Stage 106 |
| 1 | 79 | Stage 112 and its antecedents |
| 2 | 91 | Stage 148 and its antecedents |
| 3 | 91 | Stages 152, 154 and 155 |
| 4 | 77 | Stage 150 |

For three early walls, the Stage 152 policy applies if neither V(b,4) nor V(b,5) is present, or if V(b,4) is present without H(c,5). The only other layouts contain V(b,4) with H(c,5) or contain V(b,5). Stages 154–155 cover these two cases respectively. The five wall counts exhaust B's legal histories. At every covered arrival the cited continuation includes every legal future B move under the actual stocks.

The composition checker matches the standard history and the prefixes and confirms that V(c,4) is one of 95 legal B replies at the preceding d5 position. The stage checkers below supply the route and strategy checks. The other replies at that position need a separate classification. The standard root remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '156-verify-seam-full-coverage.py'
```

[Exact opening prefix](100-d5-seam-transfer-check.json) · [Composition checker](156-verify-seam-full-coverage.py) · [At most one wall](112-seam-vb6-final-one-wall.md) · [Two walls](148-seam-two-wall-complete.md) · [Three-wall transfer](152-seam-three-wall-transposition.md) · [Joint cut](154-seam-joint-cut-transfer.md) · [V(b,5) layouts](155-seam-vb5-illegal-ha8.md) · [Four walls](150-seam-four-early-walls.md)
