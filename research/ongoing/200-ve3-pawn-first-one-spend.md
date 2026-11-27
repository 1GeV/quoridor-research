# Stage 200. The row-1 wall replies and the first delayed spend

At the V(e,3) predecessor after half-turn 43, all 16 immediate wall replies anchored on row 1 are full-rule A wins by half-turn 75. For H(a,1) through H(h,1) and V(a,1) through V(h,1), the Stage 198 replay covers the direct b5 arrival by 75 and the H(e,4) detour arrival by 73. This brings the total to 30 of the 80 immediate replies.

The four initial pawn replies f4, g3, g5 and h4 each leave three B walls. Stage 197 sends A from d5 to e5 and then to b5 by the direct or detour route. Stage 200 fixes this approach and computes an exact endpoint family when B spends exactly one wall before or on the B turn immediately following A's arrival at b5. A has three walls and B has two at each such endpoint.

| First pawn reply | Direct b5 endpoints with matching policies | Total direct b5 endpoints | Matching detour endpoints | Total detour endpoints |
| --- | ---: | ---: | ---: | ---: |
| f4 | 549 | 1,451 | 18 | 18 |
| g3 | 522 | 1,371 | 18 | 18 |
| g5 | 549 | 1,451 | 18 | 19 |
| h4 | 522 | 1,371 | 18 | 18 |

An endpoint consists of B's square and the wall layout at b5 with A to move. The direct counts distinguish layouts. For each compatible candidate wall, the verifier starts two layers. One permits the placement on a B turn only when both static routes survive and switches to the layer on the new layout. The other updates the exact pawn moves on the current layout. The direct route excludes H(e,4) only on the B turn immediately after A e5. The detour places it there, checks the remaining pawn moves on the resulting fixed layout, and finishes the projection at half-turn 64. Those finishes with a matching policy add four to the half-turn-60 deadline. The projection checks each A step's edge and occupancy and rejects any B move reaching the goal during the approach.

The transfer compares the full state with one already replayed at b5 after an immediate wall reply and zero later B placements. The comparison uses A's square, B's square, turn, stocks and layout. The remaining unmatched detour endpoint is b5/b3 after B initially plays g5. The direct endpoints without matching policies, the zero-spend direct arrivals, and the arrivals with two or three B walls spent remain separate obligations.

    $quoridorPy = 'python'
    & $quoridorPy -B '198-verify-ve3-two-entrance-finishes.py'
    & $quoridorPy -B '200-verify-ve3-pawn-first-one-spend.py'

[Wall-reply policy data](198-ve3-two-entrance-finishes-check.json) · [Exact delayed-spend arrival audit](200-ve3-pawn-first-one-spend-check.json) · [Endpoint verifier](200-verify-ve3-pawn-first-one-spend.py)
