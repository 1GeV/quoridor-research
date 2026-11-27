# Progress against a back-row shuttle

If B stays on A's goal row and always has an open horizontal edge to another square on that row, A can follow the first step of a shortest static route. If B occupies the next square, a diagonal via the open horizontal edge reaches the goal. A straight jump past the goal row is impossible. Lean verifies both cases using the standard pawn action predicate.

Let d be the current static distance to A's goal. A shortest route visits at most 72 cells before its goal endpoint. If A has not arrived and B moves without placing a wall, the distance drops. If B places a legal wall and the new distance grows, at least one reserve wall was spent and the new distance is still at most 72. The Lean proof checks that 72 times B's remaining stock plus d decreases per round. As long as B continues the shuttle and route legality is preserved, A reaches the goal within the initial value of that potential, counted in A turns. This gives a termination bound for that restricted defending policy. The policy need not be followed under optimal play.

[Lean proof](BackRowShuttle.lean) · [Build log](BackRowShuttle.log)
