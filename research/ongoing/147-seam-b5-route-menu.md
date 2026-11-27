# Stage 147. Short routes for 961 more wall triples

At the Stage 122 b5 arrival after B's third wall, with A to move and stocks (3,1), A forces a win by half-turn 71 for 961 of the 963 triples left after Stage 146. This holds for every B square in the Stage 122 projection with a static route to row 1 and against all legal future actions. Full-rule coverage rises to 3,134 of 3,139 projected two-wall layouts.

Each certificate prescribes an ordinary route, optionally preceded by one A wall. The verifier checks both routes before A places a wall and accounts for B's reply to that placement. It then checks all remaining route edges for cuts and checks occupancy with an overestimate that includes all two-edge paths through A. The check allows B to retain its last wall until any legal reply. The same plan applies to every eligible B square in a given layout.

The route menu has sixteen entries. The replay finds 358 wins with no A wall. The other 603 use H(b,7), H(b,8), or H(c,5). It establishes deadlines of 65, 67, 69, and 71 for 357, 473, 1, and 130 triples respectively.

The two remaining triples are H(a,8)/V(b,7)/V(d,5) and H(a,8)/V(b,8)/V(d,5). They occur across five parent pairs. Both require a policy beyond the tested menu.

```powershell
Set-Location '../ongoing'
& 'python' -B '147-verify-seam-b5-route-menu.py'
```

[Verifier](147-verify-seam-b5-route-menu.py) · [Routes, deadlines and remaining cases](147-seam-b5-route-menu-check.json)
