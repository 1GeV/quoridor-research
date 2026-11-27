# Stage 169. The final sixteen d5 wall pairs

A is at c5 with the turn at half-turn 44. B is at f4 and stocks are (4,3). The wall layout consists of the eleven fixed walls in the opening prefix and the two recorded B walls. Stage 169 proves all sixteen cases left by Stage 168. The deadlines are absolute half-turns from the standard opening.

| Earlier B walls | A action on 45 | Deadline |
| --- | --- | ---: |
| H(b,7), V(b,4) | H(b,3) | 63 |
| H(c,7), V(b,4) | H(b,3) | 59 |
| H(c,3), V(c,2) | V(a,7) | 63 |
| H(d,3) with V(c,2), V(e,2) or V(e,3) | V(a,7) | 57 |
| H(e,3) with V(e,2) or V(f,3) | V(a,7) | 65 |
| H(d,4) or H(e,4) with V(d,5) or V(e,3) | V(a,7) | 67 |
| H(e,5) with V(e,2) or V(e,4) | V(a,7) | 67 |
| V(d,5), V(e,3) | V(a,7) | 67 |
| V(e,2), V(e,4) | V(a,7) | 67 |

The only responses to V(a,7) that require an additional explicit branching step in these policies are V(b,4) and V(b,5). A's answer on the H(d,3) boards is c6. On the other boards that need such a step, A places V(d,3). The certificate treats each remaining reply with the Stage 168 route proof. The separate replay checks 2,793 exact replies and 2,773 leaves.

Run the verifier from the delivery directory with assertions enabled.

    & 'python' -B '169-verify-d5-adaptive-residual.py'

[Verifier](169-verify-d5-adaptive-residual.py) · [Exact histories and policies](169-d5-adaptive-residual-check.json)
