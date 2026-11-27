# H(a,8) against arbitrary later lower walls

Use the Stage 56 history to half-turn 18. A places H(b,2) and B places H(a,8) on the next two half-turns. A is on g7 to move and B is on d3.

**Theorem.** A wins by half-turn 39 if every subsequent B placement preserves the induced graph on rows 7–9. A uses at most four more walls. This puts no compatibility or augmented-route condition on B's lower placements beyond actual game legality.

## Preparation with immediate sprint on a B wall

A places H(f,2) on half-turn 21. B has three legal pawn moves and 78 legal strip-preserving walls. The certificate branches on all 81 actual replies, using the exact wall layout each reply produces.

Each subsequent preparation decision prescribes a legal A wall and verifies a winning sprint in the resulting layout with the current B square unchanged. If B replies with any further strip-preserving wall, A starts that sprint. The certificate for the sprint takes the layout before B's wall as its model. The Stage 62 projection proof then applies. A's selected moves survive the deletion, and the projected set includes every B reply after any further strip-preserving deletions. Neither route compatibility with an unused A wall nor any further A wall is needed.

If B replies to a preparation wall with a pawn move, the actual layout still equals the model. The certificate recurses on each ordinary B neighbor and checks the row gap before each such reply to exclude jumps. The preparation budget decreases by one. The policy may also start a sprint immediately at a preparation decision when the certificate has one. Thus the only B wall requiring enumeration is the reply to H(f,2). Every later B wall either occurs after A has started the sprint or triggers a certified sprint.

## Replay

The replay checks the complete initial reply set. It then regenerates each prescribed A wall's actual legality, all B pawn continuations, and the sprint entered on a B wall at every later preparation decision. The 210 later preparation decisions lead to 69,961 verified sprint nodes counted with multiplicity across certificates. Every sprint certificate checks A's strip move and an overapproximation of B's ordinary moves, jumps, and wall stays. It checks positive counters and decrements them along every nonwinning reply. The largest total of preparation moves and sprint budget is ten A actions after half-turn 20. The worst preparation uses four of the eight available A walls.

Run the checker without options to replay the saved certificate. The option --generate regenerates it. The method requires no premise about later lower walls and may apply to other first upper replies. The standard-rule branch still has exits at later upper walls.

[Stage 62](62-occupancy-sprints.md) · [Stage 63](63-first-preparation-wall.md) · [Checker](64-verify-all-lower-walls.py) · [Certificate](64-all-lower-walls-certificate.json) · [Replay totals](64-all-lower-walls-check.json)
