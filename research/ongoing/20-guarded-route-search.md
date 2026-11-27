# Finding guarded routes by graph search

Consider the conditions of Stage 12 on the current wall graph G, with runner goal T and opponent cell q. A wall slot w is available for this test when geometrically compatible with the current layout. Write R_w for all vertices from which T is reachable in G−w. For each open edge xy of G, include the directed arc x→y if no available w cutting xy has x in R_w.

## Equivalence of the arc test and the suffix test

For every sequence of open edges p₀,…,p_L, the following two properties are equivalent.

- Each oriented edge pⱼ→pⱼ₊₁ appears in the directed graph.
- For every available wall w and every pair i≤j<L, if w cuts the edge pⱼpⱼ₊₁, then pᵢ lies outside R_w.

The second condition includes i=j, which gives the arc test. To prove the converse, suppose pᵢ is in R_w while w cuts an edge after pᵢ. Take the first such cut on the suffix from pᵢ. The intervening prefix to that cut is open in G−w. Reachability to T therefore holds at the departure cell of the first cut. This violates the arc test at that step.

Lean 4.32.0 with Mathlib checks this equivalence as stepGuard_iff_suffixGuard in the Stage 12 source. The form using indices also works for walks with repeated vertices.

## Searching the finite directed graph

Let δ=0 when the runner moves first and δ=1 otherwise. Let D be the initial static distance from q to the opposing goal row. The Stage 12 no-contact and race tests require a route of length at most D−δ, with the following condition at every nongoal vertex pᵢ:

    dist_G(q,pᵢ) > i+δ+1.

Construct the directed graph using one flood from the runner goal row in G−w for every available slot w. Compute the opponent distances in G once. Run breadth-first search from the runner's cell, only expanding a nongoal vertex when its arrival index satisfies the displayed inequality. Accept a goal reached in at most D−δ steps. Earlier arrival dominates later arrival at a given vertex because all distance and duration constraints are upper bounds on the index, and outgoing arcs are independent of index.

This algorithm finds a certificate whenever a route satisfies the Stage 12 conditions. It builds at most 128 flood sets on a graph of 81 vertices. Its graph-search output is a path that can be checked independently.

## First-step exemption

When the runner is to move, its first step uses an edge of the current graph before the opponent has any opportunity to place a wall. The guard need only hold on the subsequent suffix. The timing and no-contact checks are unchanged. The search permits every currently open first arc and uses the guarded graph on subsequent steps. The same vertex dominance proof applies because the initial vertex at time zero has all the arcs it has later.

From the standard opening, let A place H(c,8) and B place H(f,8). The two pawns then use the destinations in the travel sequence of the checker, reaching A at e7 and B at i7, with A to move and each retaining nine walls. The first edge e7–e8 is immediately playable. The following edge e8–e9 cannot be cut by any wall compatible with the existing pair. The earliest-arrival search finds e7–e8–e9 using the exemption. The search with all departing edges guarded reports no certificate. A wins this local position in three half-turns.

The method supplies candidate winning labels without exploring opposing branches at every move. Certifying an opening strategy still requires its opposing branches to reach covered labels and satisfy the rank or safety conditions.

[Lean equivalence proof](12-protected-path.lean) · [Lean verification output](12-protected-path.log) · [Route search](20-find-guarded-route.py) · [Example output](20-guarded-route-check.json)
