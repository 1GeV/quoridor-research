# Stage 140. Coverage of 81 replies after the c6 jump

Use the Stage 139 standard history up to half-turn 57. A has just jumped from c4 to c6, B is at c5, B has the turn, and the stocks are (3,4). For 81 of B’s 85 legal actions, A forces a win by half-turn 73 against every subsequent legal action. The remaining four actions are H(b,7), H(b,8), V(b,6) and V(b,7).

All three pawn replies are covered. After c4 or b5, A places V(a,7) and uses c6–c7–c8–c9. After c7 the exact state is the Stage 139 c8-jump win. For each of the 78 other covered first replies, A plays c7. Depending on B’s exact reply, A continues with an immediate goal move, a checked fixed route with an optional placement, or one further pawn move with all its replies checked. Thus the certificate covers the mixed wall and pawn continuations starting after each of those 81 first replies using the actual inventories.

The replay reconstructs the exact history, enumerates all 85 legal actions, and checks the policy for each covered first reply. At each exact exchange the set of stored reply labels must equal the generated legal reply set. Any terminal B win rejects that branch. At a route leaf the Stage 127 verifier checks remaining A stock, route legality for A’s optional wall, and route preservation and occupancy for every later legal continuation. The Stage 139 contact leaf is rechecked separately. The bounds count half-turns to first goal arrival.

The replay checks 18,218 A-side certificate nodes and 18,137 exact B replies in the subtree representation. These counts omit the separately rechecked exchanges inside the Stage 139 leaf. The four open walls are omitted from the claim. The generation pass fixed A’s c7 continuation for most walls, skipped three local placements, and allowed up to one further explicit A pawn move after the reply to c7 before a route leaf. Its discovery cap was 35,000 state visits and the run used 10,080.

```powershell
Set-Location '../ongoing'
& 'python' -B '140-verify-vc7-c6-c5-frontier.py'
```

[Verifier](140-verify-vc7-c6-c5-frontier.py) · [History, policy and per-reply bounds](140-vc7-c6-c5-frontier-check.json)
