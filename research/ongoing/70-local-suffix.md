# Reusing a preparation table after a lower wall

The Stage 68 certificate separates preparation, with A fixed at g7, from a pawn-only sprint on an induced upper strip. During preparation, every checked B reply starts at least two rows below A. The model includes all ordinary B neighbors and a stay. The model sprint admits projected jumps and stays after any strip-preserving edge deletion, as proved in Stage 62.

**Reachable-suffix criterion.** Start at a preparation or sprint entry in a verified table, and fix a set of extra installed walls that preserves the model's induced sprint strip. Fix the existing candidate mask and actual B square. For each reached preparation node, verify that the prescribed candidate is legal in the exact layout consisting of the original model, the candidates currently in the mask, and the extra installed walls. Branch on all ordinary neighbors after that A wall and on a stay. Stop at the table's sprint entries. If all checks pass, the same table wins when there are no additional B placements in the remaining preparation. Arbitrary legal strip-preserving B walls are allowed once sprinting begins. If B adds another wall during preparation, rerun the criterion at the new table state with that wall included; reuse remains certified if the new check passes.

**Proof.** The initial table was checked on a supergraph. Every ordinary B reply of the new preparation layout is a model reply; the row gap still excludes jumps. The extra stay is conservative. Every transition increases the installed-candidate count, so the check is finite and all reachable preparation nodes are encountered. Legality is verified where the candidate is actually used; unused candidates at other nodes and connectivity of unused B squares do not matter. In the sprint, the A strip moves remain legal: ordinary and jump edges used within the strip are unchanged, and any edge deletion outside it cannot make a previously blocked straight jump available. The original projected B replies still contain the actual ones. Thus its original rank proof and deadline apply. The same reasoning can be restarted after each new lower placement. A failed rerun is an exit from this particular reuse certificate, not a loss for A.

## Audit

The replay first traverses the relevant saved tables and regenerates the set of legal lower walls that break their stated augmentations.

| Source | Augmentation breaks tested | Original suffix reusable | Reusable with at least one remaining preparation decision |
|---|---:|---:|---:|
| Stage 68, five west-aisle tables, first later placement | 138 | 28 | 7 |
| Stage 69, five regional tables, reply to V(a,3) after V(h,2) | 61 | 0 | 0 |

The 21 Stage 68 cases with no remaining preparation decision are sprint entries. The seven genuinely nontrivial cases are after the four vertical first upper walls (one each, H(a,5) from e3 at mask 3) and after H(b,8) (one each for H(a,5), H(a,6), and V(a,5) at that same mask and square). The mask 3 means H(f,2) and H(h,2) have been played. These walls prevent completing the entire hypothetical augmentation, but the actual remaining preparation does not need the obstructed wall. This result does not remove the obligation to handle a subsequent observer-visible augmentation or suffix break. In particular, the 61 rejected Stage 69 cases already have replacement certificates; rejection does not contradict their wins under the Stage 69 hypotheses.

[Checker](70-verify-local-suffix.py) · [Replay output](70-local-suffix-check.json)
