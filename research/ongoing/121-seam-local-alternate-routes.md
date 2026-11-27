# Stage 121. Alternate routes at failed transfer tests

Under the Stage 120 hypotheses, twelve additional projected two-wall layouts admit full-rule A wins by half-turn 79. The first A move is b5. The pawn reply uses Stage 113. The immediate third-wall branches finish by half-turn 71.

The checker keeps a Stage 120 leaf whenever its tests succeed. At the other leaves it can use an alternate ordinary route, optionally preceded by an A wall. The search for alternates uses the actual wall layout, including both early walls. The verifier checks both goal routes after any optional A placement, every cut of the remaining route, and all projected B pawn moves. The stored plan for each successfully repaired branch can be replayed without repeating its search.

The generation pass makes at most 650 calls to the bounded route finder. It does not classify the layouts that still lack a certificate. Including the disjoint results of Stages 105 and 117, coverage is 2,227 of the 3,139 projected two-wall seam layouts.

```powershell
Set-Location '../ongoing'
& 'python' -B '121-verify-seam-local-alternate-routes.py'
```

[Checker](121-verify-seam-local-alternate-routes.py) · [Certificate](121-seam-local-alternate-routes-check.json)

