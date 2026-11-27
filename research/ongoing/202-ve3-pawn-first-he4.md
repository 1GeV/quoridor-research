# Stages 201–202. Every pawn-first H(e,4) detour wins by half-turn 79

Start with the half-turn-43 V(e,3) position at d5/g4. For any of B's four pawn replies on half-turn 44, let A play e5 and let B answer with H(e,4). The positions after half-turn 46 have A on e5, B on one of f4, g3, g5 and h4, A to move, and reserves (3,2). The common layout is the one obtained when B plays H(e,4) immediately on half-turn 44. A forces a win by half-turn 79 against all legal continuations from each of these four positions.

Stage 197 proves that A can take e5–d5–d4–e4–e3–d3–c3–b3–b4–b5 and reach b5 by 63. Stage 201 closes the b5/b3 arrival with B still holding both walls. Its exact checker covers 154 B replies across the selected policy and verifies 153 fixed-route leaves.

Stage 202 covers all wall spends during the approach. It projects B's pawn square after half-turn 64 using the reference graph and the number of wall turns. The union across the four starts contains 19 squares with zero further spends, 19 with one spend, and 18 with two spends. For every zero-spend square an exact b6 policy covers all B replies. For the one-spend layer, A b6 remains legal and B has no jump contact when replying. Every ordinary reply matches a previously checked wall-first child. Every last-wall reply enters the spent-wall route tree starting at b6. The two-spend layer uses the route tree at b5 and finishes by 77. The full deadline is 79.

The initial pawn replies with B choosing a move other than H(e,4) on half-turn 46 remain the next frontier. This includes the exact b5 arrivals with B still holding three walls.

    $quoridorPy = 'python'
    & $quoridorPy -B '201-verify-ve3-he4-detour-b3.py'
    & $quoridorPy -B '202-verify-ve3-pawn-first-he4.py'

[Stage 201 exact policy](201-ve3-he4-detour-b3-check.json) · [Stage 202 full detour policies and replay](202-ve3-pawn-first-he4-check.json)
