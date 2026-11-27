# Stage 185. A uniform win from the east side of the corridor entrance

Use the Stage 184 wall layout as a reference. Let E be the connected component of e5 after removing the edge e5–e4. A starts at e5 with B to move. B occupies one of the 30 vertices of E at reference-graph distance at least two from e5. The actual board may contain a compatible set of up to two extra walls. Both required routes must exist. A has at least three walls, and B's reserve plus the number of extra walls is two. Then A wins within 42 half-turns.

A's route is e4–e3–d3–c3–b3–b4–b5. The verifier propagates all 30 initial defender squares together and permits an ordinary step or a stay at every B turn. Each layer avoids A and its reference neighbors before that B turn. Actual edge deletion preserves this separation, so the envelope includes all actual pawn moves. For each possible wall cutting an unused route edge, the checker tests both required routes on the reference board with that wall added. In every case at least one pawn would lose its route. This excludes a cut already present in the initial extra walls as well as a later placement. The projected defender squares at the subsequent A turn on b5 lie in the 39-square envelope of Stages 180–184.

The actual extra walls at b5 are the union of the initial extra walls and the B walls placed since e5. Their number determines which earlier policy applies. For two walls, the Stage 181 sprint tree is replayed on the full 39-square envelope and finishes within 28 half-turns from the e5 entry. For zero and one wall, Stage 184 covers the same envelope. Its bound gives 42 half-turns from the e5 entry regardless of the absolute entry time. A can disregard any reserve above three.

At d5/g4 after Hc3, Ve3, Vd4, A can play d6, e6, e5 against any two B pawn replies. The replay checks all 14 ordered pawn histories. The resulting B squares lie in the new region or equal f5, where Stage 184 applies on the exact board. A wins by half-turn 91 on those histories. B's wall replies during the east-side approach remain a separate obligation.

    & 'python' -B '185-verify-d6-e5-entry-region.py'

[Verifier](185-verify-d6-e5-entry-region.py) · [Region, projection and exact histories](185-d6-e5-entry-region-check.json)
