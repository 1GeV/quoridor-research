# Stages 95–96 — The c5 predecessor

The V(c,8) history now has verified wins after **93 of 95** legal B replies to A c5 on half-turn 43. B is at e4 and the stocks are (4,5). The longest verified continuation takes seventeen half-turns after B's reply.

Stage 95 applies the b5 policy to the actual board and pawn pair after each of B's first two replies. If B first plays d4, A b5 reaches the exact Stage 94 winning state. The first transfer covers 83 replies. Additional routes cover seven more, including two pairs of walls that can arrive in either order. A covers H(a,7) separately by taking c6 and choosing a checked continuation after any of B's 91 replies.

Stage 96 adds two preemptive walls. After H(d,5), A places V(b,8) and handles all 88 following B replies within a total of thirteen half-turns. After V(b,6), A places H(a,8) and handles all 88 B replies within seventeen. Each continuation is an ordinary route preceded by at most one further A wall. The checker tests each repair for wall legality on the actual board and uses the contact-aware projection to account for every later B action.

The remaining two replies are V(b,4) and V(b,5). Both close c5–b5 and prevent immediate transfer. After V(b,5), H(a,8) covers 87 of 88 B replies in the tested route family. H(c,5) is the exception. The exact game values after the two initial replies remain open.

[Initial transfer](95-c5-b5-transfer-extra-check.json) · [H(a,7) replay](95-c5-bypass-check.json) · [Two wall repairs and exact history](96-c5-preemptive-repair-check.json) · [Stage 96 checker](96-verify-c5-preemptive-repairs.py).
