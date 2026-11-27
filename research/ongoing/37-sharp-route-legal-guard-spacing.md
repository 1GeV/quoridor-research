# Sharp spacing for route-legal paired guards

Fix a set S of gaps in file e on the standard 9×9 board. A neutral wall leaves all file-e vertical edges unchanged. A gap is protected once both horizontal walls cutting it are geometrically incompatible. Start with an empty wall layout. A places only neutral walls and B pairs them with neutral walls, with arbitrary pawn moves between the pairs.

**Theorem.** If the gaps in S have pairwise distance at least three, B can protect all of them in at most 2|S| paired wall turns, when that many turns occur before a terminal move and there is enough stock. Each B guard preserves every connected component of the graph, so it is legal regardless of either pawn's location. If S contains two gaps at distance one or two, A can make protection of both impossible in this class of paired wall policies.

The negative direction is the opening construction in Stage 33. Stage 36 proves the positive direction for pairs at distance at least four and interior pairs at distance three. Stage 35 gives a single-gap solution, and its neutral-only restriction also follows from the Stage 36 detours. This note covers the pair {1,4}, its row reflection {5,8}, and all three-gap sets. Four gaps of the prescribed spacing cannot fit within the eight gap indices. Up to row reflection, the only three-gap sets are {1,4,7} and {1,4,8}.

## Half-board game

Neutral walls partition into left slots on files a through e and right slots on files e through i. Both induced halves share file e, whose vertical edges remain open. Left placements do not delete right-half edges or create geometric conflicts with right slots. In detail, left horizontal slots have anchors a through c and left vertical slots have anchors a through d. Their right counterparts have anchors f through h and e through h, respectively. The partition follows by reflection in file e.

In the left half, each attack H(d,r) is geometrically excluded exactly when H(c,r) or V(d,r) has been installed. Consider a local turn in which A adds any compatible slot in the left half, or leaves this half unchanged. If a target remains, B adds a compatible guard for a remaining target. Require that the guard preserves the connected components of the left half. The table chooses a guard for every A action and every incomplete reached state, starting with no walls. Each local turn eliminates at least one target, either by A's placement or by B's reply, so no more than |S| replies on this half are needed.

The half-board component check suffices for the whole board. A path that used an edge deleted by the guard can replace that edge by a walk in the same half after the deletion. This works for each of the two deleted edges and retains arbitrary paths in the full board, including both static goal routes. No pawn location occurs in the check.

## Combining the two halves

Retain a table state for each half and apply the reflected left table on the right. If A acts in an incomplete half and that half still has a target, B makes the corresponding local reply there. If A's placement completes its current half or falls in a complete half, use the no-change local action on the other half if it remains incomplete. If both halves are complete, every chosen gap is already protected. Each full pair eliminates at least one of the original 2|S| attacks while protection is incomplete. No subsequent placement makes an incompatible slot compatible again.

## Independent verification

The generator searches only the local half-board game with at most three replies. The independent verifier reads the response tables, regenerates all compatible A actions including no change, and checks every prescribed reply and its compatibility. For each guard, it deletes its two edges and uses ordinary graph traversal to confirm that their endpoints remain connected. It verifies coverage of all incomplete reached states and checks that each reply eliminates a pending target.

| Left target gaps | Checked A actions | Prescribed replies |
|---|---:|---:|
| 1, 4 | 2,785 | 2,679 |
| 1, 4, 7 | 61,075 | 58,495 |
| 1, 4, 8 | 61,594 | 58,999 |

In the standard opening, this policy can replace the harmless-wall replies of Stage 16 on the neutral prefix. It removes protected gaps from later live-cut cases. A can cut before a guard arrives or choose a gap outside S. A nonneutral placement also ends the local table's applicability, including a cut above B. The installed guards remain effective on these branches.

[Generator](37-half-board-guard-check.py) · [Independent verifier](37-verify-half-board-certificate.py) · [Verification log](37-half-board-verification.json) · [Pair certificate](37-half-board-1-4-certificate.json) · [First triple certificate](37-half-board-1-4-7-certificate.json) · [Second triple certificate](37-half-board-1-4-8-certificate.json)
