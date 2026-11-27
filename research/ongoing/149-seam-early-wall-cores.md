# Stage 149. Five wall pairs that guarantee a pawn-only win

Start from the exact Stage 100 seam at half-turn 43 and follow the prescribed approach to c5. Suppose B spends three or four walls through half-turn 54 and the early walls contain any of the following pairs.

| Required pair | A wins by with three early walls | A wins by with four early walls |
| --- | ---: | ---: |
| H(b,7), V(a,8) | 73 | 73 |
| H(a,8), V(b,7) | 65 | 73 |
| H(a,8), V(b,8) | 65 | 73 |
| H(a,8), H(c,7) | 73 | 73 |
| H(b,7), V(b,8) | 73 | 73 |

A wins using only ordinary pawn moves from c5. The certificate covers arbitrary compatible additional early walls and every legal continuation. B has one remaining wall in the three-wall case and zero in the four-wall case.

## Proof

Let (E) be the actual early wall set and (S\subseteq E) the walls tracked so far, starting with a pair in the table. The reference graph has the walls through half-turn 43 and the walls in (S). Stage 100’s approach projection and the separation check in Stage 103 exclude jumps for B during the six early turns. Thus B’s actual arrival square lies among the endpoints of reference walks of length (6-|E|) from f4. The checker uses eleven squares for three early walls and seven for four. It filters this set by B’s static goal component after installing (S).

At each node the verifier checks a prescribed ordinary route on the reference graph. It considers compatible future walls when B still has a wall. To account for the untracked early walls it enumerates every compatible placement that deletes a route edge and preserves A’s goal route and B’s goal route for at least one projected B square. Whenever such a placement is already in (E), descend to the corresponding child and add it to (S). If several are present, any such child suffices. At that step the set (S) increases strictly and is still contained in (E).

If the node has no listed cutter in (E), no untracked early placement can cut the route. Otherwise the cutter would be compatible with (S), and removing other early walls would preserve both goal paths, so the cutter would have been listed. When (S=E), the checked route edges are open on the actual board. In either case the fixed-route proof transfers. Every actual future B move belongs to the overestimate allowing ordinary moves and all two-edge paths through A on the reference graph. Every legal future cutter on the actual board would also preserve both routes for the actual projected B square on the reference graph with that cutter. The verifier rules out those cutters at each step. This gives legal A progress until the goal and excludes an earlier B win.

The replay uses thirteen reference graphs for the three-wall case and fifteen for the four-wall case. It checks stored routes and recomputes their lists of possible early cutters. The maximum route length is ten A actions, with no A wall placement, giving half-turn 73.

```powershell
Set-Location '../ongoing'
& 'python' -B '149-verify-seam-early-wall-cores.py'
```

[Verifier](149-verify-seam-early-wall-cores.py) · [Routes, cutter lists and deadlines](149-seam-early-wall-cores-check.json)
