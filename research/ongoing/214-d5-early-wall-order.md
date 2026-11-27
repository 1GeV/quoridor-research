# Stage 214. Two additional complete replies at the d5 predecessor

Replay the first 41 half-turns of the Stage 192 history. A has just played d5, B is at g4 with the turn, and both have four walls. There are 89 legal B actions.

| Immediate B reply | A's continuation | Latest finish |
| --- | --- | ---: |
| H(c,3) | V(e,3), then Stage 213 | 91 |
| V(e,3) | H(c,3), then the same Stage 213 position | 91 |
| f4 | V(d,3), reaching the exact Stage 156 continuation | 91 |
| V(d,3) | Use Stage 156 after its B:g4 reply, with reserve monotonicity | 89 |

For the first two rows, A and B each spend one wall. The layout and both pawn squares are identical after these two placements, and B has the turn in both orders. The verifier checks legality and equality directly.

For the fourth row, replay the Stage 156 position after A's V(d,3) repair and B's ordinary move from f4 to g4 on half-turn 44. The board, pawns and turn match the actual branch after B's immediate V(d,3) on half-turn 42. The actual reserves (4,3) favor A relative to the reference reserves (3,4). For equal layouts, pawns and turn, increasing A's reserve and decreasing B's preserves a forced A win. Follow the reference policy while retaining the same virtual stock differences. Every reference A wall remains legal in the actual state, and every actual B action is available in the reference state. The route checks depend on the shared layout and squares. The reference deadline of 91 therefore gives 47 more half-turns and a deadline of 89 in the actual branch.

There are also 152 checked conditional wall orders. After an immediate wall W the checker tries A H(c,3), B V(e,3) and A V(e,3), B H(c,3). It checks equality with the Stage 213 history H(c,3), V(e,3), W whenever the corresponding actions are legal. Each conditional match covers that specified second B wall. The rest of B's action menu after A's placement is a separate obligation. The four rows above are the only immediate replies settled by this composition.

    & 'python' -B '214-verify-d5-early-wall-order.py'

[Exact transfer replay](214-d5-early-wall-order-check.json) · [Stage 156](156-seam-full-coverage.md) · [Stage 213](213-ve3-frontier-composition.md)
