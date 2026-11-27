# Stage 137. Full-rule win from c4 against d5

Start with the exact V(c,7) history through V(c,5) on half-turn 48. The continuation is V(d,5), c3, d5, d3, d4, d5, c4. After half-turn 55, A is at c4, B is at d5 with the turn and the stocks are (3,4). A wins by half-turn 75.

The checker covers all 80 legal first replies. After 78 of them, A can use a verified ordinary route with at most one A wall. After the pawn reply d4, A places V(a,7). After H(b,7), A moves to b4. The verifier enumerates the 78 and 76 legal replies to those respective actions and checks the recorded route plans.

At every route leaf, the check confirms legality of any A placement, vacancy of each required pawn destination and openness of each route edge. Any future B placement able to cut a required edge is tested against both goal components. The one- and two-edge defender projection accounts for the effect of new walls on diagonals.

Other west arrivals in the V(c,5) branch still require their own continuations. The V(c,7) root, V(c,8) root and fixed opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '137-verify-vc7-west-c4-d5-win.py'
```

[Verifier](137-verify-vc7-west-c4-d5-win.py) · [Exact history and policy](137-vc7-west-c4-d5-win-check.json)

