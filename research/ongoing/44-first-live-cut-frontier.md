# A bounded first-live-cut frontier

Use the standard opening and the Stage 43 B policy. Stop at an A win, a B win, or the first A wall cutting B's live route down file e. The first live cut, when it occurs, satisfies the following bounds. The wall counts include the cut.

| Prior B correction | Latest half-turn | Most A walls used | B walls remaining |
|---|---|---|---|
| None | 15 | 8 | 10 |
| One | 17 | 5 | 9 |

Both pairs of bounds are attained. This reduces the B continuation question to exits before its ninth reply, with at most eight A walls spent and at most one B wall spent.

## Proof

During the endpoint maneuver, A is at e1 behind permanently closed lateral edges. The two edges e1–e2 and e2–e3 must remain open for A's static route. These are the only edges that could be live while B alternates between e2 and e3. The first live cut therefore occurs before that maneuver starts. Stage 43 gives at most eight A turns before the endpoint decision without a correction, and at most four plus five with a correction. Without a correction B has placed no walls and A has used at most eight walls by its eighth turn.

With a correction A has used exactly one wall on its first four turns. If the cut occurs within the next four turns, A has used at most five walls by then. If it occurs on the fifth new turn, at least one of the first two new A turns was a pawn move. Otherwise A stayed at e4, B stepped to e5 on its first new turn and jumped to e3 on its second. The two required edges of this jump were live and open and would have survived every earlier A turn. B would have won or started the endpoint maneuver by its fourth new turn. Thus at most four of the five new A actions were walls. B has spent one wall and has nine left.

## Sharp examples

**No correction.** In the first seven rounds A places H(a,1), H(a,2), …, H(a,7). B descends to e2. On half-turn 15 A plays H(d,1). Both retain legal routes via the east side. B can use e2–f2–f1, and A can use e1–f1–f2 and ascend f.

**After a correction.** The following rounds end with the first cut at half-turn 17.

| Round | A | B |
|---|---|---|
| 1 | H(a,8) | e8 |
| 2 | e2 | e7 |
| 3 | e3 | e6 |
| 4 | e4 | H(d,7) |
| 5 | H(a,7) | e5 |
| 6 | d4 | e4 |
| 7 | H(a,6) | e3 |
| 8 | H(a,5) | e2 |
| 9 | H(d,1) | |

The center edges in front of B are open until the final wall. The two pawns can still bypass on file f, since A can traverse e4 from d4 and static route legality ignores B's pawn. The final wall is A's fifth. It follows that B's first-live-cut obligation under this policy never includes an exit with zero or one A wall remaining. The guarded live-cut examples remain checks against extensions that allow many earlier wall replies.

The checker verifies the correction against all 112 neutral first walls, and it replays both sharp histories including the legal final cut. [Checker](44-verify-live-cut-frontier.py) · [Output](44-live-cut-frontier-check.json)

[Stage 43](43-rear-wall-timing-correction.md) · [Maxwell's guarded loss](parallel-guarded-live-cut.md)

