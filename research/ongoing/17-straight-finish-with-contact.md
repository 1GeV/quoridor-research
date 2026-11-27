# A protected straight run with pawn contact

Consider a legal nonterminal two-player position on the standard 9×9 board. A aims for row 9 and currently occupies row a. B aims for row 1 and occupies cell (x,b), with b≥2. Let δ be zero if B is to move and one if A is to move. Let R be A's remaining wall count at the start.

The straight path P in file x from row b to row 1 must be open. Require the wall guard of Stage 12 for B's goal, applied to P. For each geometrically compatible wall hitting P, take its last deleted edge in the direction of row 1. Removing just that wall from the current graph must leave no path to row 1 from any cell of P up to and including the departure cell of this last hit. This is a sufficient finite test that any legal A wall preserves the remaining suffix whenever B is on P.

Put s=b−1 and let ε be one for a<b and zero for a≥b. If

    s + δ ≤ 9 − a − ε,

then B forces a win without placing any walls. It wins or reaches the endpoint situation below by its sth turn. The overall bound is 2(s+R+1)−1+δ half-turns.

The race condition uses only the starting rows and the side to act. The wall guard uses a sequence of static reachability checks. It holds in particular if existing overlaps and crossings make every wall touching P geometrically incompatible.

## B's policy

B moves toward row 1 along the open path. If A occupies the next cell and there is room on the file beyond it, B jumps over A. A straight jump toward row 1 skips one path cell and preserves the open-suffix invariant.

Suppose B is at (x,2) and A occupies (x,1). If A has an open lateral edge, B makes a diagonal jump to the goal row. Otherwise cell (x,1) has exactly one open edge, to (x,2). Each lateral edge blocked on row 1 has its corresponding edge blocked on row 2 by the same vertical wall. Hence (x,2) has no lateral edge either. There may be only one horizontal neighbor at a board corner. A's static route to row 9 forces the edge from (x,2) to (x,3) to be open.

In that case B retreats to (x,3). While A keeps placing walls at (x,1), B alternates between (x,2) and (x,3). The route rule for A keeps both edges of this short path open, and the blocked lateral edges stay blocked. If A makes a pawn move while B is at (x,2), its only legal pawn move jumps to (x,3), and B steps to (x,1). If A makes a pawn move while B is at (x,3), its only legal pawn move steps to (x,2), and B jumps to (x,1). Thus the first A pawn action after the retreat gives B an immediate win. A can postpone that action with at most R walls.

## Race bound before the retreat

Before the endpoint situation B's row is nonincreasing. On each of these B turns, B advances by at least one row. Within s B turns, it either reaches row 1 or executes the retreat from row 2.

To bound A, call a jump from a row to the row two greater a forward jump. It must be a straight jump over B. It lands in the row immediately above B. Before A makes its first forward jump, each pawn action raises A's row by at most one. If the first forward jump is A's jth pawn action, it lands at row at most a+j+1. Every subsequent forward jump during B's monotone phase lands no higher than that first landing row. Both claims use B's nonincreasing row. Induction gives A's row after i pawn actions at most a+i+1. If a≥b, any forward jump during this phase lands at row at most b+1≤a+1, so the bound sharpens to a+i.

A therefore needs at least 9−a−ε pawn actions to win before the retreat. Before B's sth turn, A gets at most s−1+δ turns, each of which also allows a wall or a non-advancing pawn move. The hypothesis rules out an A win during this phase. If B executes the retreat, the endpoint analysis rules out an A win during the remaining play and bounds the additional B turns by R+1. This proves the claim.

## Reachable witnesses

The examples below start from the empty standard board. In the first three rounds A and B respectively place H(c,y) and H(f,y), for y=1,2,3 in that order. The respective next four pawn destinations are d1, e1, d1, e1 for A and e8, e7, e6, e5 for B. All the wall placements preserve both e-file routes and all these pawn moves are ordinary.

For the first witness, follow with the pair A e2 and B e4, and then A e3. It is B's turn, with B on e4 and A on e3. Each has seven walls. Every wall hitting the path e4–e3–e2–e1 overlaps one of the six existing horizontal walls. The race condition holds with s=3, a=3 and δ=0. B jumps to e2. On B's next turn it reaches row 1 by an ordinary move if A is away from e1, or by a diagonal jump if A has jumped back to e1. If A places a wall on the intervening turn it stays at e3 and B steps to e1. This gives a three-half-turn win, and the immediate contact prevents application of the Stage 12 distance-cone test.

For the second witness, insert the pair V(d,1) and V(e,1) just after the four pawn-move pairs and before A e2. The two additional walls close both lateral exits of e1 and e2. Each player has six reserves after the same final pawn sequence. A can jump back to e1 after B's initial jump to e2. B can then force the win using the retreat policy even if A spends every remaining wall trying to wait at the endpoint.

This certificate can be applied after a central wall has been placed above B's current cell. Its root use requires a separate argument forcing entry into the certified domain against all earlier legal A actions.

[Suffix protection proof and checker](12-protected-path.md) · [First central closure reduction](16-first-central-wall.md)

[Reachable-example checker](17-verify-straight-finish.py) · [Verification output](17-straight-finish-check.json)
