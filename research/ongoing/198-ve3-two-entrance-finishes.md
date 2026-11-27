# Stage 198. Both adaptive entrances close three more V(e,3) replies

The starting history ends with A's V(e,3) on half-turn 43 at d5/g4 with B to move and stocks (3,3). The cases below are immediate placements by B on half-turn 44. They use the Stage 197 policy beginning with A e5. If B plays H(e,4) on half-turn 46, A takes the detour through d5 and d4. If B plays a different reply, A takes e4 directly.

| Immediate B reply | Direct branch finishes by | H(e,4) detour finishes by | Full continuation |
| --- | ---: | ---: | --- |
| H(a,1) | 75 | 73 | A wins by 75 |
| H(a,7) | Spent-wall cases only | 77 | Direct branch with live stock remains open |
| H(a,8) | 83 | 79 | A wins by 83 |
| V(a,7) | 67 | 71 | A wins by 71 |

Both branches arrive at b5 with A's three walls intact. On the direct branch the verifier projects B's pawn by the number of wall turns spent during the approach. From the b5 arrivals it checks exact all-reply policies for zero spent walls, exact wall–pawn transpositions and a separate last-wall route tree for one spent wall, and a route tree for two spent walls. It uses the detour layout with H(e,4) already placed on the other branch. The detour starts with one remaining B wall. The verifier checks the exact b5 policies when this wall is still available and the route tree when it has been spent. This composes the covered arrival families through all legal replies. The Stage 198 projection on the direct branch includes some histories in which H(e,4) would have been used earlier. This enlarges the input to the finishing proofs.

At H(a,7), the single-route continuation search behind the prescribed b6 opener leaves all 19 live projected starts open on the direct branch. The table records no full-rule outcome for this reply. Nine of the 80 immediate replies to V(e,3) now have full-rule A win proofs.

    $quoridorPy = 'python'
    & $quoridorPy -B '198-verify-ve3-two-entrance-finishes.py'

[Policy and replay data](198-ve3-two-entrance-finishes-check.json) · [Verifier](198-verify-ve3-two-entrance-finishes.py)
