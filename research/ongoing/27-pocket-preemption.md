# Entering the middle row one move earlier reverses the pocket result

Take the Stage 26 history through A's placement of H(h,4), its tenth wall. At this point 29 half-turns have elapsed. A is on e4 with no wall left, B is on e6 with one wall left, and B is to move. B's reflected placement H(h,5) gives A the forced win of Stage 26.

**Proposition.** B instead forces a win within 11 half-turns by stepping from e6 to e5.

The only A replies are the step to e3 and the straight jump to e6. In either branch, B follows d5, d4, d3, d2, d1. Both vertical sides of each pocket are closed, and the e-file has no exit from the pockets except through e5. The independent checker enumerates all A pawn replies at each step of B's route. It checks that the prescribed B move is legal and that A never reaches row 9 first. There are 3, 7, 17, and 38 reply edges after the first four B route moves. B reserves its remaining wall.

Thus a single pawn move instead of the last reflected wall suffices on this exact branch. This gives a concrete condition to seek in a replacement for the exact mirror policy. A's final move has spent a turn without occupying the available middle square, and both pawns are otherwise confined to pockets until they enter that square.

[Independent checker](27-verify-pocket-preemption.py) · [Output](27-pocket-preemption-check.json)
