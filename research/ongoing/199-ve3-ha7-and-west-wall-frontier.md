# Stage 199. Early H(a,7) and the neighboring west-wall replies

Use the V(e,3) predecessor after half-turn 43. A is on d5, B is on g4 with the turn, and both have three walls. Each row specifies B's immediate reply. The strategy covers both b5 entrances of Stage 197.

| Immediate reply | Direct approach finish | H(e,4) detour finish | Full-rule result |
| --- | ---: | ---: | --- |
| H(b,7) | 75 | 79 | A wins by 79 |
| H(b,8) | 79 | 77 | A wins by 79 |
| H(c,7) | 71 | 75 | A wins by 75 |
| V(b,4) | 75 | 73 | A wins by 75 |
| V(b,7) | 83 | 73 | A wins by 83 |
| V(b,8) | 75 | 73 | A wins by 75 |
| V(b,5) | Spent-wall cases covered | 73 | Live direct branch open |
| V(b,6) | Spent-wall cases covered | 73 | Live direct branch open |

Each complete row uses the two verified continuations from the corresponding b5 projection, with the exact wall and stock accounting of Stage 198. For V(b,5) and V(b,6), the usual repair for H(a,7) after A b6 prescribes c6, whose edge these earlier vertical walls delete. It leaves the live direct approach open. The independently checked detours require only one live B wall and are complete.

For early H(a,7), a separate bounded trial retained b6 as A's first move from b5 and tried c6 or a short adaptive repair in the child states. The trial exhausted its cap and produced no replacement for the 19 projected zero-spend policies. The previously verified detour and spent-wall routes still apply. The direct branch with B retaining a wall remains open.

    $quoridorPy = 'python'
    & $quoridorPy -B '198-verify-ve3-two-entrance-finishes.py'
    & $quoridorPy -B '199-verify-ve3-early-ha7-continuation.py'

[West-wall policy and replay data](198-ve3-two-entrance-finishes-check.json) · [Early H(a,7) bounded replay](199-ve3-early-ha7-continuation-check.json)
