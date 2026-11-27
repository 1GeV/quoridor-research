# Stage 92 — Two move orders and a protected c9 finish

The V(c,8) position at b6 now has winning replies for A after 93 of B's 95 legal choices. The independent replay verifies the full continuation for each listed first reply. The bound is at most 15 half-turns after B's first move.

The transfer of the b7 strategy initially left two pairs of B walls that could arrive in either order. Replaying the histories confirms that each pair gives the same layout, pawn pair, turn, and reserves in either order. A is at b7, B at c4, A to move, with reserves (4,3).

| Wall pair around A's b7 move | Result |
|---|---|
| H(a,8) and H(d,7) | A wins within eleven half-turns by placing H(b,7), then taking a7–a8–b8–c8–c9. The transfer table also verifies c7 as the first choice, with a thirteen-half-turn bound. |
| H(a,7) and V(b,6) | The tested policy has no continuation. The game value is open. |

With H(a,8), H(d,7), and H(b,7) all present, A's route enters row 8 through a7–a8 and reaches the sole open row-9 crossing c8–c9. The contact-aware projection checks every relevant wall slot against both route requirements. It checks ordinary steps and straight jumps and allows any diagonal that can result from an earlier compatible wall. The separate composition replay loads the policy, regenerates every legal B reply at a decision point, and checks each stored route without searching for alternatives.

At the earlier b6 node, the only two remaining B replies are H(a,7) and V(b,6). The tested b7 policy brings both to the unresolved state in the table. A can also choose a different move before that transposition. The V(c,7) b6 coverage remains six of 93. Earlier universal quantifiers and the standard opening remain open.

[Replay results](92-b6-policy-independent-replay.json) · [Policy verifier](92-replay-b6-policies.py) · [Contact-aware route lemma checker](91-b7-contact-projection.py) · [Two wall-pair histories](92-b7-two-transpositions.json).
