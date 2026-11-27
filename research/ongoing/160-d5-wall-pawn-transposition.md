# Stage 160. Moving the first wall past a pawn reply

Start at d5/f4 after half-turn 41 of the recorded V(c,8) history. Suppose B plays any legal first wall W other than V(c,4). A plays c5. If B now moves its pawn to q, A wins by half-turn 61 against every continuation.

For each such line the checker replays the alternative order in which B first plays q, A plays c5, and B then places W. Both orders give the same pawn squares, layout, stocks (4,4), and A to move. Stage 98 covers the e4 order and Stage 159 covers the f3, f5 and g4 orders. The checker compares exact states for all 352 wall–pawn sequences over the 90 first walls. It does not assume pawn and wall actions commute in general.

There are 7,865 legal wall–wall sequences after the same A move. Their continuations are the next obligation at d5.

```powershell
Set-Location '../ongoing'
& 'python' -B '160-verify-d5-wall-pawn-transposition.py'
```

[Verifier](160-verify-d5-wall-pawn-transposition.py) · [Exact histories and counts](160-d5-wall-pawn-transposition-check.json)
