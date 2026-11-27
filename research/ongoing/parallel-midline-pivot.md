# When to stop reflecting and take row 5

Suppose both pawns face an open middle square and deleting it from the current board leaves each pawn in a component with no goal squares. If A has just spent its last wall, B should take the middle square whenever B's static distance from it to row 1 is at most A's static distance to row 9 plus one. Under the reflection hypotheses of Stage 25, mirroring that same wall gives A a forced win. This extends the switch in Stage 27 to a class of positions that can be recognized by graph searches. [Stage 25](25-middle-row-reflection.md), [Stage 26](26-trapped-mirror-counterexample.md), [Stage 27](27-pocket-preemption.md)

## A sufficient condition for taking the middle

Let $G$ be the ordinary square graph with the already walled edges deleted. Graph distances ignore the pawns and count ordinary edges. Let $M$ be the player to move and $O$ the opponent. Their goal rows are $T_M$ and $T_O$.

1. The pawns are at $(c,4)$ and $(c,6)$, with both approach edges to $m=(c,5)$ open.
2. Let $P$ be the union of the components of $G-\{m\}$ containing the two pawns. Require $P\cap(T_M\cup T_O)=\varnothing$.
3. With $L=d_G(m,T_M)$ and $U=d_G(m,T_O)$ finite, require $L\le U+1$.

On the **fixed layout**, where only pawn moves are allowed, $M$ wins by stepping to $m$ and then following any shortest ordinary path to $T_M$. The win takes at most $2L+1$ half-turns from the decision, counting the step to $m$.

Under the **full rules**, the same strategy wins if $O$ has no walls left. $M$ may have walls in reserve and leaves them unused. With walls available to $O$, the following extra test on a chosen shortest path $m=q_0,q_1,\ldots,q_L$ also suffices. For every $i<L$ and every slot $w$ geometrically compatible with the current walls that deletes an edge of $q_i,\ldots,q_L$, delete the edges of $w$ from $G$ and check that $q_i$ then has no path to $T_M$. A slot can fail this test even if it would cut off the opponent's own route and thus be illegal. There are 128 slots to consider and each path check uses at most 81 squares.

### Proof

After $M$ steps to $m$, an ordinary reply by $O$ stays in $P$. If $O$ moves through $m$, the straight jump lands in the other pawn's starting square, which belongs to $P$. The open landing edge makes a diagonal jump through $m$ unavailable. If $O$ places a wall as its first reply, its pawn stays in $P$.

A shortest path from $m$ to $T_M$ stays outside $P$ because entering $P$ would force it to return through $m$ to reach the goal. For each $i\ge1$, every path from $P$ to $q_i$ passes through $m$. The shortest path has $d_G(m,q_i)=i$, so $d_G(P,q_i)\ge i+1$.

Immediately before $O$ replies to $M$ at $q_i$ for $i\ge1$, $O$ has made at most $i-1$ ordinary steps since its first reply. Thus its distance in $G$ from $q_i$ is at least two. This proves inductively that all subsequent $O$ pawn moves are ordinary, since jumping requires adjacency across an open edge. After $O$'s reply, at most $i$ ordinary steps have elapsed since its first reply, so $q_{i+1}$ is also at distance at least two from $O$. The same bound for $q_1$ follows directly from $O$'s first reply staying in $P$. Every prescribed destination is therefore unoccupied. Before $M$ reaches its goal, $O$ has at most $L-1\le U$ ordinary steps after its first reply. Its distance from $P$ to $T_O$ is at least $U+1$.

Walls can only delete edges, so the separation bounds in $G$ remain valid. At a reply with $M$ on $q_i$, any newly placed wall that hits the unused suffix would have to be geometrically compatible with the original walls. If the extra test passes, placing that wall would leave no static goal path for $M$ even on the board with only the original walls and this one added. Further walls cannot restore such a path, so the placement is illegal. The prescribed edges therefore remain open throughout.

## The decision after A's last wall

In a Stage 25 mirror prefix, suppose A's tenth wall is noncentral and leaves the two pawns in the geometry of conditions 1–2. B has one wall and must choose between claiming $m$ and completing the reflected pair. If $d_G(m,\text{row 1})\le d_G(m,\text{row 9})+1$, B wins by claiming $m$ under the full rules, since A has spent its reserve.

If B mirrors, the placement is legal by Stage 25. Both approach edges survive, since A's last wall leaves both open and its reflection interchanges them. Removing edges can only shrink the components of $G-\{m\}$. On the completed symmetric board the two distances from $m$ are equal, and both reserves are empty. Applying the same theorem with A to move gives A the win. These conclusions concern this decision within the mirror prefix.

## Checked positions

- **Stage 27.** At half-turn 29, with A at e4 and B at e6, removing e5 gives $P=\{\mathrm{e3,e4,e6,e7}\}$. The distances to rows 1 and 9 are both five. B takes e5 and follows d5, d4, d3, d2, d1, winning within 11 half-turns.
- **A different last wall.** Keep the first 14 rounds of Stage 26 and replace A's final H(h,4) by H(c,4). This closes the d-file descent from row 5 and leaves the same pockets. The distances to rows 1 and 9 are six and five, respectively. B can win within 13 half-turns by taking e5 and following f5, f4, f3, g3, g2, g1. If B instead legally mirrors H(c,5), the distances are both six and A wins by taking e5 and following the reflected route.
- **An earlier switch with live reserves.** Stop the Stage 26 history just after A's fourth wall H(a,1), at half-turn 17. The reserves are $(6,7)$ and the same pockets and two distances of five give B a fixed-layout win along the d-file route. Under the full rules, after B enters e5, A can legally place H(c,1). It deletes d2–d1 and increases B's static distance to six, invalidating every original shortest route. Both players retain a goal path. This defeats the extension of the prescribed shortest-path strategy to live opposing reserves. The outcome of that earlier pivot with adaptive full-rule play remains open here.

The checker replays the prefixes with legal wall placement and jump rules, checks the distances and pockets, and enumerates the pawn replies along the listed routes. It also checks the legality and distance effect of the early wall. [Python checker](parallel-midline-pivot-verify.py) and [certificate](parallel-midline-pivot-check.json)
