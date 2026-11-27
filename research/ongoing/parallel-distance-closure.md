# Lean verification of the distance race

This file verifies the arithmetic and horizontal-jump arguments in Stage 28. The race takes place on a fixed board while A has no remaining walls. B uses the static distance to its goal and its row as a potential.

- An A step along one edge can reduce A's static distance by at most one, leaving B at least tied. An A jump preserves B's strict lead when the landing meets the neighbor guard.
- A free B step restores a strict lead. When the preferred neighbor is occupied, the static distance of a B jump landing is at most B's current distance, so the guard preserves the strict lead.
- A two-edge jump between distinct cells in the same row is horizontal and straight. Two consecutive such jumps go in the same direction when the intervening pawn must change cells.
- Five consecutive straight jumps in one direction are impossible across nine files. Lean combines this with a positive, nonincreasing potential to show that an ordinary active prefix of length n satisfies n < 5 times its initial potential.

The file uses abstract distance and legal-move hypotheses. The fixed-wall closure test and the boundary retreat are separate parts of Stage 28. This result covers conditional races and leaves the full standard opening unresolved.

[Stage 28](28-distance-closure.md) · [Lean proof](parallel-distance-closure.lean) · [Lean check](parallel-distance-closure.log)
