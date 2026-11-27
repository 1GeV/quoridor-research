# Stage 184. A wins from the e5/f5 contact

In the exact opening history recorded in Stage 179, A is at e5 and B is at f5 after half-turn 49. B has the turn and the reserves are (3,2). A forces a win by half-turn 91 against all legal actions.

The Stage 180 policy advances along the protected corridor, jumping through B where needed. It reaches b4 and then b5, except when B jumps to b5 and A jumps to b6. Stage 183 covers every reply in the resulting b6/b5 state after half-turn 57. It checks three pawn moves and 77 walls and uses exact reply menus, finishing routes, immediate goal moves and a bounded pawn recurrence on boards where B has spent both walls.

The Stage 181 and 182 policies cover the b5 arrivals except the zero-spend b5/b4 position and three one-spend pawn destinations. At the zero-spend exception A plays b6. B can move to b3, b5 or c4 with both walls still available, or place a first wall. Each such placement reaches a one-wall b6/b4 position. The other one-spend exceptions occur after A b6 and B pawn moves to b4, b5 or c4 with one wall already present. There are respectively 76, 77 and 76 eligible complete states for those three squares. The b5 cases are exactly the successors of B wall moves in Stage 183. The other 152 states and the three states with both B walls left have new certificates. The three zero-wall b6 cases, including b6/b5 with A to move, all have full-rule policies.

The composition uses layout, reserves, turn and both pawn locations to match every reused continuation. The Stage 183 replay checks 12,183 exact replies, including 6,180 leaves where B has zero walls. Stage 184 checks 155 additional states, with 607 exact replies. The earlier e5 arrival frontiers and the standard opening remain open.

Run the two verifiers with assertions enabled from the delivery directory.

    & 'python' -B '183-verify-d6-b6-b5-contact.py'
    & 'python' -B '184-verify-d6-f5-contact-composition.py'

[Contact verifier and policies](183-d6-b6-b5-contact-check.json) · [Composition verifier](184-verify-d6-f5-contact-composition.py) · [Exact history and policies](184-d6-f5-contact-composition-check.json) · [Arrival projection](182-d6-contact-exit-continuations.md)
