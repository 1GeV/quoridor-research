# Transferring the seven-half-turn H(a,5) repair

**Proposition.** Let A be on b7, B anywhere on row 5, and A to move. Suppose V(b,5), V(b,7), V(a,6), and H(b,8) are present and A can legally play H(a,5). Then A wins on half-turn seven by playing H(a,5), b8, a8, a9 on successive A turns. The other placed walls and B's remaining inventory are arbitrary. A needs only the one wall.

**Geometry.** Consider the six squares on files a and b in rows 6–8. With just the four specified walls and H(a,5), their induced graph is the path b6–b7–b8–a8–a7–a6. Its only edge to the rest of the board is a8–a9. Additional walls can delete edges. Consequently every static goal route from b7 must traverse b7–b8–a8–a9, and the same assertion about the remaining suffix holds once A moves to b8 or a8. Any B placement removing a still-needed edge would violate the rule preserving A's route. For an initial legality test, it suffices to check A's stock, geometric compatibility, those three open edges, and a surviving route for B to row 1 after placement. In the presence of the four specified walls these conditions are also necessary.

**Timing and contact.** B has just three turns after the repair and before A finishes. From row 5, both row 1 and a9 require at least four ordinary steps. Until reaching a9, B cannot contact an A pawn inside the six squares, since a8–a9 is their only connection to the exterior. In particular B cannot take a first jump to shorten either distance, enter the region, or occupy A's final square in time. This proves the same three pawn moves work against every legal reply.

**Certificate and nearby layouts.** In the earlier (3,2) certificate, the A rows prescribe H(a,5) once, b8 in 77 rows, a8 in 2,911 rows and a goal move in 5,901 rows. The proposition explains these moves and also covers the later b7/a5 repair. [Trap and certificates](frontier-vb7-fourth-wall-trap.md)

Change just B's half-turn 50 in the earlier 54-half-turn prefix. With H(h,1) in place of H(a,1), the full prefix is legal, inventories are still (3,2), and the repair wins by the proposition. With V(a,8) substituted instead, the full prefix is again legal with the same inventories and pawn squares. H(a,5) is geometrically compatible there, but placing it would leave A in the component {b6,b7,b8}. B still has a route to row 1. Here the repair fails at its first move. The value of this modified position is open in this audit.

The checker verifies the six-square graph, reads the earlier certificate's A moves, and independently replays the original prefix and both substitutions from the empty board with jump priority, stock tracking and both route tests. Run from this directory with assertions enabled. [Checker](parallel-ha5-check.py)

```powershell
& 'python' -B parallel-ha5-check.py
```
