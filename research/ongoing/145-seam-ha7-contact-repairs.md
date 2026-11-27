# Stage 145. Adaptive routes for the H(a,7) triples

Of the 285 H(a,7) triples still open after Stage 144, A wins 282 against all legal continuations by half-turn 81. The proof covers every B square in the Stage 122 projection with the required goal route. This closes 146 additional parent pairs. The tally for two early B walls is now 2,652 of 3,139 layouts, with 966 unresolved triples across the remaining 487 pairs.

Use V(b,8) where Stage 144 reached the pawn-reply test. After B's exact pawn move, choose the c-file route or place H(c,5) and take b5–b6–b7–c7–c8–c9. The verifier can distinguish B's actual square when the two plans have different legality or contact behavior. For triples where V(b,8) failed the placement test, H(a,8) protects the c8 exit. If B cuts c5–c6, the alternative route b5–b6–c6–c7–c8–c9 is included. After B uses its final wall the verifier can use the bounded fixed-board pawn check from Stage 143.

The replay checks the guard's compatibility and legality for every projected B square, exhausts B's actual wall and pawn actions, and rechecks the selected route or pawn bound. Of the 282 wins, 214 use V(b,8) and 68 use H(a,8). The remaining three H(a,7) triples are H(a,7)/H(a,8)/V(b,7), H(a,7)/V(a,8)/V(b,7), and H(a,7)/V(b,8)/V(d,5).

```powershell
Set-Location '../ongoing'
& 'python' -B '145-verify-seam-ha7-contact-repairs.py'
```

[Verifier](145-verify-seam-ha7-contact-repairs.py) · [Per-triple bounds and remaining pairs](145-seam-ha7-contact-repairs-check.json)
