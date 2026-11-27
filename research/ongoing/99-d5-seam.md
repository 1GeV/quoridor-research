# Stage 99 — Two protected crossings after V(c,4)

In the V(c,8) history A has just played d5 on half-turn 41. B is at f4 with the turn and the reserves are (4,5). The verifier replays all 95 legal B replies. Only V(c,4) prevents A from moving immediately to c5. It increases A's ordinary graph distance to row 9 from five to nine and B's distance to row 1 from fourteen to sixteen.

After V(c,4), let $E$ be columns d–i in rows 3–8 of the reference board. For every continuation, neither d3–c3 nor c4–c5 can be cut on a turn when either pawn occupies $E$. In particular, if a pawn stays in $E$ throughout a period of play, both crossings remain open throughout that period.

Each of the following two-edge walls either conflicts with the reference layout or cuts every path from $E$ to both goal rows.

| Crossing | Conflicting wall | Wall disconnecting $E$ from both goal rows |
|---|---|---|
| d3–c3 | V(c,3) | V(c,2) |
| c4–c5 | H(c,4) | H(b,4) |

For d3–c3, the c/d boundary below row 3 can only matter if the runner can cross row 2. The horizontal wall chain H(b,2), H(d,2), H(f,2), H(h,2) prevents that crossing from $E$. The upper roof chain H(d,8), H(f,8), H(h,8) blocks row 9 from $E$. The only ordinary connection from $E$ to the west side is d3–c3, and adding V(c,2) deletes it. To check c4–c5, note that H(b,2) and V(a,3) already separate the corridor at b3, c3, b4, and c4 from rows 1–2 and file a. V(c,4) closes c4–d4, and the only two exits upward from those four squares are b4–b5 and c4–c5. H(b,4) deletes both. If further walls have been played, they only remove edges and therefore preserve each of these disconnections. A pawn in $E$ would then lose its required route, so the placement is illegal. The verifier checks the entire connected components on the reference board and all four candidate slots.

A's ordinary route via d4–d3–c3–c4–c5 uses both protected edges. Following A d4, B can play H(c,3) to cut both d4–d3 and c3–c4, H(d,3) to cut d4–d3, or H(c,5) to cut the further continuation c5–c6. The two protected crossings alone leave the response to these walls and to pawn contact open. Both the V(c,4) position and the earlier d5 position remain unresolved.

[Checker](99-verify-d5-seam.py) · [Exact history, distances, and components](99-d5-seam-check.json).
