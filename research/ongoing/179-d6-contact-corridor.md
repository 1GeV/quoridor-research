# Stage 179. A degree-two corridor with pawn contact

In the Stage 176 history, replace B's g3 and g4 moves on half-turns 46 and 48 by f4 and f5. A reaches e5 on half-turn 49 with B at f5, B to move, and stocks (3,2). The layout is identical to Stage 176. B can jump diagonally to e4 on half-turn 50 because V(d,4) blocks the straight landing at d5. The fixed ordinary route to b5 fails at its first step on this history.

A can nevertheless force arrival at b4, b5, or c4 by half-turn 61. The conclusion allows every legal B pawn move and wall. It follows from a local corridor criterion.

Take a path v_0 through v_L in the ordinary reference graph. Each internal vertex has exactly its predecessor and successor as neighbors. For each edge v_i–v_(i+1), deleting the edge from the reference graph separates every v_j with j ≤ i from A's goal. At v_L, the only neighbors other than the predecessor are the exit squares. Removing all edges to the exits also separates v_L and the corridor from A's goal. Suppose A starts at v_0, the exits are nonterminal, and B's initial ordinary goal distance is greater than 2L. The ordinary reference graph is the starting board. Future walls can only delete edges.

At a turn where A is at v_i, i < L, every edge farther along the corridor survives. Otherwise A would have lost its route despite a legal wall history. If v_(i+1) is free, A steps there. If B occupies an internal v_(i+1), A jumps to v_(i+2). In a straight segment this is the required straight jump. At a bend the straight landing edge is absent and the diagonal through the bend is legal. If B occupies v_L, A can jump to an exit. At least one exit edge survives by A's route requirement, and the straight jump takes priority whenever available. Each A move advances at least one index or reaches an exit. At most L B turns occur before this arrival. Each B action traverses at most two edges of the reference graph. Its distance assumption rules out a B win during that period.

Here the corridor is e5–e4–e3–d3–c3–b3–b4 with exits b5 and c4. The verifier checks the degree-two condition, the six separating edges and the final exit pair. B's ordinary goal distance is 17 and the horizon is six A turns. The saved replay also exhibits the contact sequence e4, e3, d3, c3, b3, b4. The arrival states of this contact branch still require finishing certificates.

Replay from the delivery directory with assertions enabled.

    & 'python' -B '179-verify-d6-contact-corridor.py'

[Verifier](179-verify-d6-contact-corridor.py) · [Exact history and bridge checks](179-d6-contact-corridor-check.json)
