# Stage 83 — The `Va7` reply defeats the repaired west detour

This is a concrete failure of the proposed fixed continuation after B's `Va7` reply to A's half-turn-33 `d8` move. It does not settle the position after `Va7`.

The exact line is:

```text
... d8, Va7; c8, Hb8
```

Both `c8` and `Hb8` are legal. At the resulting position A cannot use the Stage 80 repair `Ha7`: `Va7` and `Ha7` cross at the same wall intersection, so the wall placement is illegal. If A instead continues along the proposed suffix with `b8`, the next suffix move `a8` is illegal because `Va7` blocks the `b8–a8` edge. Thus neither the preemptive repair nor the certified `c8–b8–a8–a9` detour transfers to this reply.

This is a local counterexample to that attractive extension, not a B safety strategy and not a result for the full game. Other A continuations from the position after `...Va7 c8 Hb8` remain open.

The checker replays the saved legal history with the Python rule implementation, checks the two displayed moves, and asks the legal-action generator to verify that `Ha7` and then `a8` are absent at the stated nodes. Run it with:

```powershell
& 'python' 83-verify-va7-c8-counterexample.py
```
