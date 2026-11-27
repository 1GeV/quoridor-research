# Endpoint protection fits into the rear-cut race

Start at the standard empty 9×9 opening with ten walls per player. B follows the file-e descending pawn policy in Stage 29. While the policy applies, A may place any wall that preserves the file-e path from B's current cell to e1.

**Theorem.** B can follow this policy and guarantee victory by half-turn 36 on all such histories, while also making e1–e2 permanently immune to wall placement whenever the first two A wall actions occur before B wins. If a wall first cuts B's remaining route, the theorem gives a continuation obligation at that exact state. A cut at e1–e2 cannot be this first cut after the two guarded replies.

## Choice of wall replies

Whenever A uses either of its first two walls, B makes the paired reply from Stage 31. Its hypotheses are satisfied by the open remaining route. B holds sufficient stock because it has used at most one wall before the second reply. After these first two walls, if the entire file e is still open, B pairs any further e-preserving A wall according to Stage 16. Once e has been cut and the first two A walls have been answered, B answers each further wall with a pawn move. If e is first cut on A's third or later placement, that placement itself receives a pawn reply.

For the proof delete all paired wall turns from the chronological list of rounds. A pawn round is always retained. B gets a pawn action in every retained round. All e-file gaps deleted so far are behind B until a retreat starts. Each wall placement that was kept as a round either first cuts e behind B or follows an earlier such cut. A deleted gap can originate in either a paired or a retained round.

## Finishing in time

Before a retreat, the descent and jump bounds in Stage 29 use only B's remaining route, the cumulative number of retained rounds, and the earliest possible first straight jump. Hence A cannot finish before retained round 8. If B executes a straight jump, it finishes its descent or starts the retreat maneuver by retained round 7.

Suppose B has made only normal descending steps and A could finish in retained round 8. With no retained A wall, the same-color argument at the start of each A turn applies regardless of all paired wall placements. A would have to take eight ordinary forward steps in file e. Its arrival at e5 on retained round 4 would have allowed B to jump straight to e4, which contradicts the case hypothesis.

With a retained A wall, A needs a forward straight jump. As in Stage 29 its last one must be in retained round 5 and must land on e6. A was on e4 before jumping and must have taken three ordinary forward steps in the first four retained rounds. At least one of those rounds must be a wall because the move onto e6 would otherwise start from a same-color configuration. The first retained wall either cut e itself or was preceded by a paired wall that cut e. In either case the first cut was placed when B was in row 6 or higher, since no B jump preceded the hypothesized finish. It closes some gap among 6, 7, and 8. A cannot use the required three e-file steps from e6 to e9. The open remaining route still enables B's descent.

The retreat response remains legal. When A occupies e1 and its two lateral edges are closed, A's static route forces e1–e2 and e2–e3 open and both lateral edges at e2 are closed. B alternates between e2 and e3 on unpaired A walls, and stays put for paired walls. On A's next pawn move B takes e1. A retreat on retained round 8 requires a retained A wall by then, by the same-color argument. Thus by the time B finishes there were at most eight A pawn actions and ten A wall actions, giving 36 half-turns.

The guarantee applies until an A wall cuts B's current remaining route. Endpoint protection can remove that exit only after the first two A wall actions have received their guarded replies.

[Independent guard verification](31-endpoint-guard-verification.json) · [Race proof and audit](29-rear-central-cuts.md)
