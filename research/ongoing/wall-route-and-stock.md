# Unique exits and wall-stock monotonicity

Lean verifies a unique-exit rule. If the board with some walls omitted has only one exit from a region containing the pawn and disjoint from its goal row, every legal actual board must retain that edge. All actual edges belong to the reference board, so any path to the goal crosses the same exit. Different regions can certify several required edges at once.

The Python checker independently reconstructs exact legal wall layouts from the standard opening and verifies eight cut witnesses. Two protect the original c8–c7–c6 retreat. Two more protect c6–c5–c4 after V(b,5), V(c,5). The remaining witnesses show that a8–a9 and a3–a2 are mandatory crossings for the two players from their side of the upper and lower roof respectively.

Lean also verifies monotonicity of a bounded win as each side's remaining walls change on identical boards with identical pawns and turn. Giving the winning side more walls and its opponent fewer preserves the winning deadline. A winning side's moves remain legal. A legal reply on the improved board has a matching reply in the original game, and the stock relation remains true after a pawn move or wall placement. The proof applies to either player and unbounded finite wins.

The exact solver has an optional negative-cache experiment. A proved bounded failure transfers from the stronger stock assignment to the weaker assignment. The two V(b,5) exits hit the same search limits and obtained zero such cache hits. The option remains off by default. This experiment leaves the outcomes of both positions open.

[Unique-exit theorem](WallRouteGate.lean) · [Cut witness checker](frontier-vb7-cut-witnesses.py) · [Stock theorem](WallStockDominance.lean) · [Solver experiment](frontier-vb7-c6-two-exits-25-stock.json)
