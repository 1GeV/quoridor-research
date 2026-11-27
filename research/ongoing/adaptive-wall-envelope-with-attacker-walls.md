# Proposed exact belief abstraction for attacker wall moves

**Status: design only; not implemented or verified.** This is a possible extension of the pawn-only adaptive wall envelope for a finite horizon N. It is not a new game result.

## Entry footprint

At a legal entry state with exact wall layout W0, compute one immutable edge set E* from all relaxed pawn traces of length at most N. At each turn allow a stay as well as ordinary pawn steps; when adjacent to the other pawn, allow every nonbacktracking two-edge jump through that pawn, regardless of straight-jump priority. Stop at goal arrival. Record every inspected edge, not only traversed edges: this includes the straight-landing edge used to decide whether a diagonal is legal.

A wall slot is **visible** if either of its deleted edges lies in E*. It is **hidden** otherwise. Walls only delete edges, so a later legal pawn history is contained in this relaxed trace. A hidden wall cannot change any ordinary move, jump edge, or straight-priority test represented by the trace.

## Abstract state

Track pawn positions, side to move, ply horizon, both stocks, the exact visible-wall set V added after W0, and a belief set Ω of hidden-wall layouts. Initially V is empty and Ω={∅}. Each H∈Ω is an exact set of previously placed hidden walls compatible with the entry layout. Ω is updated transition by transition; it must not be reconstructed only from the final visible board unless an independent equivalence proof justifies that.

The proof policy for the attacker is deliberately uniform across every H in Ω. This ignores the fact that wall locations are public and may make the search weaker, but cannot create a false win.

## Projected transitions

- **Pawn moves:** Both sides use the exact jump rules on W0∪V. These choices agree across H because hidden walls avoid E*. A real pawn reply lifts to the same projected reply.
- **Attacker visible wall:** Allow only slots that hit E*. Require the slot to be compatible and preserve both goal routes in W0∪V∪H∪{w} for **every** H∈Ω. Then add w to V and decrement the attacker's stock. This is conservative: hidden attacker walls are omitted entirely, and the one chosen visible wall must be legal under every represented history.
- **Defender visible wall:** For each visible slot w that is a legal route-preserving wall in at least one represented H, create a branch with V∪{w} and Ω_w={H∈Ω : w is legal in W0∪V∪H}. Decrement defender stock. Universal coverage over these branches includes every real visible-wall reply.
- **Defender hidden wall:** One abstract hidden-wall action represents the union Ω' of every H∪{h}, where h is hidden and the actual placement is compatible and route-preserving at the current pawn squares. Decrement defender stock and consume one ply. The attacker must use one continuation that works for all H'∈Ω'. If Ω' is empty, omit the abstract action.

A real defender action always maps to a projected branch. Some projected policies may be rejected because the attacker is forced to use the same continuation across different publicly observed hidden placements; that is lost strength, not unsoundness.

## Soundness claim to prove

If a ranked policy reaches the attacker's goal within N plies in this belief game, then the attacker wins within N plies in the concrete game from the entry state.

Induction invariant: every concrete history represented by the current abstract node has the same pawn squares, turn, stocks, exact visible walls, and a hidden layout H∈Ω. On E*, concrete and projected pawn legality agree. Each attacker pawn action therefore lifts; each attacker wall action passes compatibility and both route tests for every represented H. Every concrete defender pawn move, visible wall, and hidden wall is included in a successor branch, with its exact hidden layout retained in Ω. The decreasing certificate rank then proves finite termination at the attacker's goal.

The key soundness guard is universal wall legality for attacker placements. Testing an attacker wall only on W0∪V is unsound: an omitted hidden wall may conflict with it or combine with it to remove a pawn's only static route.

## Compression question and validation plan

The explicit Ω can be large: if there are m hidden slots and the defender has spent q hidden turns, as many as binomial(m,q) sets may arise before route and compatibility filtering. First implement the exact set-valued version on small horizons and independently replay every emitted certificate. Then investigate exact quotienting of hidden layouts by their finite-horizon transition signatures: compatibility with each visible wall action, both route tests after it, and the resulting hidden-extension classes. A quotient is exact only if it preserves all observable defender actions and successor classes; a scalar count of hidden walls or a stale “some hidden slot remains” flag is insufficient.

A first regression should reproduce the existing pawn-only certificates when the attacker-wall action is disabled. Add tests that tamper with hidden identities, create wall intersections, cut either pawn's route, omit a jump-priority edge, and create an empty belief branch. No search-negative, cap, or local certificate should be promoted to an opening result.

