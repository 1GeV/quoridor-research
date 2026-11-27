# Stage 158. b5 closes another 84 observations after c5

Use the three Stage 157 histories through B f3, f5 or g4 on half-turn 42 and A c5 on half-turn 43. After each of the 84 additional wall observations specified in the certificate, A plays b5 and forces a win by half-turn 61 against every further legal B action. Stages 157–158 jointly cover 90 of the 92 observations. The remaining first walls are V(b,4) and V(b,5), which both close c5–b5.

After b5, A can use a route from the checked menu, possibly after one wall. If the second B observation is H(a,7) and the current route menu fails, A places V(b,8), waits for B's exact reply, and chooses a route. The verifier checks compatibility, goal connectivity and legal pawn destinations for each of the 7,424 second observations and 6,434 repair replies. Each route uses the Stage 157 checks for all later wall cuts and projected jumps.

```powershell
Set-Location '../ongoing'
& 'python' -B '158-verify-d5-b5-common-routes.py'
```

[Verifier](158-verify-d5-b5-common-routes.py) · [Exact histories, policies and deadlines](158-d5-b5-common-routes-check.json)
