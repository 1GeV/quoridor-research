# Stage 109 — The H(d,5) seam arrival

Use the Stage 100 approach and suppose H(d,5) was B's only wall through half-turn 54. A plays b5 and wins by half-turn 77 from every projected arrival square. Stage 107 covers every first reply except H(a,7). Against H(a,7), A places V(b,8) on half-turn 57.

The verifier checks all 72 wall or grouped pawn observations after V(b,8). Only V(b,4) requires separate cases by B square. When B is elsewhere than d3 or d5, a verified ordinary route or wall-plus-route continuation finishes. At d3 or d5 the verifier replays the following choices against every legal response.

- At b5 against d3, A places H(c,3), then plays b6–c6–c7–c8–c9.
- At b5 against d5, A plays b4. If B replies d4, A plays b3. If B then replies d3, A places H(c,3) and returns via b4–b5–b6–c6–c7–c8–c9. Following any earlier departure from these B replies, A finishes through b3–c3–c4–c5–c6–c7–c8–c9.

The route tests check the applicable B reserve, all compatible cuts and both goal components, as well as all projected pawn interference. The replay stores legal opening histories for the two contact cases and every reply at their decision points.

Stages 107–109 now cover 79 of the 82 projected one-wall layouts. V(b,4) and V(b,5) require alternatives to b5. For V(b,6), a live obligation after b5 and H(a,7) is B d3 when A V(b,8) is answered by V(b,4). The full V(c,4) seam frontier and the standard root remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '109-verify-seam-hd5-contact-repair.py'
```

[Checker](109-verify-seam-hd5-contact-repair.py) · [Replay data and contact histories](109-seam-hd5-contact-repair-check.json)

