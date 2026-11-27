# Stages 180–182. Contact exits and b5 continuations

The Stage 179 e5/f5 position has B to move after half-turn 49 and reserves (3,2). A follows the bridge-corridor policy, jumping through the next square when B occupies it. The verifier propagates defender squares and spent-wall counts through six exchanges. On each pawn turn it includes every ordinary move and every surviving two-edge path through A. This includes diagonal jumps enabled by hidden deletions. On a wall turn it leaves the defender square fixed and spends one reserve. Every resulting arrival under the policy is at b4.

Only b3 can be adjacent to b4 at an arrival. Both edges b4–b5 and b5–b6 are protected by the route tests at b4 over the projected B squares. Thus if B jumps from b3 to b5, A jumps to b6. The only projected occurrence of that case has A at b6 and B at b5 with B to move and stocks (3,2) after half-turn 57. The exact history in Stage 179 extends with B b5 and A b6 to realize this state. Otherwise A moves to b5 by half-turn 63. The verifier includes the following B reply and determines the possible squares when A next acts.

| B walls spent at the b5 A turn | Verified continuation | Outstanding cases |
| --- | --- | --- |
| Zero | 38 of 39 projected defender squares by 79 | b4 |
| One | Play b6. Every last-wall reply wins by 87. Pawn replies in 38 destination classes transfer to a certified state by 79. | Pawn destinations b4, b5, c4 |
| Two | All projected legal layouts and 37 defender squares by 77 | None |

For zero walls, 19 states match Stage 177 and 19 have new exact policies. The new replays check 2,814 exact replies and 2,795 route leaves. For two walls, the reference policy reveals any earlier wall cutting its planned route until it has a surviving route. For one early wall W, the b5–b6 move is protected and B is separated from b6 on every projected square. A B pawn response to q can therefore transpose to the state in the zero-wall family where B was already at q and places W after A b6. There are 2,778 eligible wall/square matches. If B spends its last wall, the verifier uses the same early-wall reveal argument at b6. The H(a,7)/V(b,6) leaf uses a bounded pawn-only recurrence on its exact layout. It checks every possible defender square through a horizon of 21 half-turns with B stock zero.

The open contact obligations are three pawn destinations in the one-spent family, the b5/b4 zero-spent arrival and the earlier b6/b5 position with B to move. Reachability of the larger e5/f5 state under a universal policy remains a separate obligation.

Run the following replays in the delivery directory with assertions enabled.

    & 'python' -B '180-verify-d6-contact-exit-projection.py'
    & 'python' -B '181-verify-d6-contact-b5-partial.py'
    & 'python' -B '182-verify-d6-contact-one-early-wall.py'

[Projection verifier](180-verify-d6-contact-exit-projection.py) · [Arrival data](180-d6-contact-exit-projection-check.json) · [Zero- and two-wall verifier](181-verify-d6-contact-b5-partial.py) · [Zero- and two-wall policy](181-d6-contact-b5-partial-check.json) · [One-wall verifier](182-verify-d6-contact-one-early-wall.py) · [One-wall policy and remaining destinations](182-d6-contact-one-early-wall-check.json)
