# Denying the protected e6–e9 run after the endpoint guards

Consider the first three A wall placements in the endpoint-guarded loss. They are H(c,6), H(f,6), and H(c,7). Start from the empty board. B answers the first two with V(d,1) and either V(e,1) or H(f,1), as in Stage 31. Pawn rounds may intervene and the pawns may be off file e. Consider histories in which all these actions are legal and the first three A placements receive a wall reply. A neutral wall is one that preserves the entire e-file.

**Theorem.** After A's third wall, B can choose a neutral reply such that for every next compatible neutral A wall, B can make a neutral paired reply forcing the following geometry. At least one of H(e,7) and H(e,8) remains compatible with any further sequence of compatible neutral walls. Both new B replies preserve all connected components. This retains the endpoint guard and prevents permanent geometric protection of the whole e6–e9 run against all wall slots.

## Third and fourth replies

B answers H(c,7) with V(f,7), which deletes the f–g crossings in rows 7 and 8. Both deleted edges have detours via the f and g file rails and the open f–g crossing in row 9. None of the five earlier walls deletes an edge of these detours. The reply is compatible and preserves both goal routes.

A now cannot play H(f,7). A's next neutral wall and B's paired reply are as follows.

| A's fourth wall | B's fourth wall | Attack left geometrically open |
|---|---|---|
| V(e,6) or V(e,8) | V(a,1) | H(e,7) |
| V(e,7) | H(g,8) | H(e,8) |
| H(f,8) | V(e,6) | H(e,7) |
| Any other compatible neutral wall | V(e,8) | H(e,7) |

A neutral placement excludes H(e,r) only by installing H(f,r) or V(e,r). In each row of the table both guards of the listed compatible attack are unavailable and remain unavailable. In particular, V(f,7) excludes H(f,7), and the V-wall in column e at gap 6 or 8 excludes V(e,7) whenever H(e,7) is the listed attack. For H(e,8), H(g,8) excludes H(f,8), and A's V(e,7) excludes V(e,8).

## Compatibility and route legality

In the first case V(a,1) is compatible and its two deletions bypass via row 3 and the open rails in files a and b. In the second case H(g,8) is compatible and both vertical deletions bypass via the i-file vertical edge and the horizontal paths from files g and h to i in rows 8 and 9.

In the third case V(e,6) is compatible. For its deletion in row 6 use the e–f crossing in row 5 and the e/f rails across gap 5. For its deletion in row 7 use the e–f crossing in row 8 and the e/f rails across gap 7. These detours avoid both A walls in file f at gaps 6 and 8.

In the last case V(e,8) is compatible because V(e,7) and V(e,8) have already been treated and a neutral wall cannot cross V(e,8). Use the e–f crossing at row 7 and the e/f rails across gaps 7 and 8. Cutting a required f rail would need H(f,7) or H(f,8), since neutral walls leave e intact. The former is incompatible and the latter is a separate case. Cutting the crossing at row 7 requires V(e,6) or V(e,7), also treated separately. The first two B guards have no effect on these detours. Thus all four replies preserve connectivity by replacing the deleted edges with surviving walks.

## Application to the opening branch

The witness in the parallel report uses H(f,7) as A's fourth wall, with both choices of the finishing endpoint guard. The third reply V(f,7) blocks that wall. The fourth-reply table shows that changing the fourth wall and continuing with neutral preparations still leaves at least one upper attack compatible. The late cut's full outcome after the new replies, and the feasibility of actually playing the upper attack under the static route rule, depend on the later game state.

[Endpoint-guarded loss](parallel-guarded-live-cut.md) · [Endpoint guard and race](34-endpoint-guard-race.md) · [Lean detour lemma](parallel-guard-detours.lean)
