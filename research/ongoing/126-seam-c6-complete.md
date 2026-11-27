# Stage 126. Full coverage of the c6 start

Use the Stage 100 seam approach with exactly two B walls after V(d,3) through half-turn 54. Every projected layout assigned c6 in Stage 113 is a full-rule A win by half-turn 91. Stage 113 covers the first B pawn reply. Stages 124–125 and this stage cover every immediate B wall reply.

## The final two wall triples

Both triples contain V(b,4) and V(b,6). The other wall is H(b,7) or H(c,7). After the immediate third B wall, A is at c6 with the turn and reserves (3,1). In each triple the defender projection contains fifteen squares. Partition it into d4, d6 and e5, and the other twelve squares.

For the twelve farther squares, A plays H(a,8) against the H(b,7) triple and V(a,7) against the H(c,7) triple. The courses below pass the ordinary route verifier after the corresponding placement.

| Triple includes | A wall | Route |
|---|---|---|
| H(b,7) | H(a,8) | c6–c5–c4–c3–b3–b4–b5–b6–b7–a7–a8–b8–c8–c9 |
| H(c,7) | V(a,7) | c6–c5–c4–c3–b3–b4–b5–b6–b7–b8–b9 |

For each of the six closer positions, the checker replays an exact history from the standard opening. It tries a legal pawn move to one of the next two squares on the ordered approach through c5, c4, c3, b3, b4, b5, b6 and b7. At each A choice it verifies every exact B reply, including a legal placement of B's last wall. The decrease in the number of remaining approach squares makes this check recursive on a finite order. If B has no walls, a bounded pawn-only win can also close a branch immediately.

At b7 the checker uses a goal move, a checked route with an optional A wall, or up to two exchanges of exact upper pawn moves and all B replies. The remaining B reserve determines which replies are enumerated. The Python verifier evaluates 19,314 approach states and establishes the stated worst-case deadline.

All 75 layouts assigned c6 are now covered. Among the 3,139 projected two-wall layouts, 2,375 have full-rule A wins. The remaining 764 belong to the b5 family. Stage 122 reduces their unresolved wall replies to 1,389 groups. The full seam branch and standard opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '126-verify-seam-c6-complete.py'
```

[Checker](126-verify-seam-c6-complete.py) · [Exact histories and bounds](126-seam-c6-complete-check.json)

