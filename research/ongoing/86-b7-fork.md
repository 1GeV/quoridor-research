# Stage 86 — The b8 fork after V(c,7) and V(c,8)

A forces a win within five half-turns after 85 of 92 replies in one reachable V(c,7) position and 87 of 94 replies in the matching V(c,8) position. In both positions A just reached b7, B is at b4, and the reserves are (4,5). The seven remaining replies are the same in both histories.

## A four-half-turn finish from b8

Assume B is to move with its pawn in rows 3–6 and A at b8. The layout contains H(d,8). Assume b8–b9, a8–a9, c8–c9, b8–a8, and b8–c8 are all open.

- After a B pawn move or a wall other than H(a,8) or H(b,8), A plays b9 and wins. These are the only slots that close b8–b9. A B pawn at row 3–6 has no jump over A yet, cannot reach row 1 in one step, and cannot occupy b9.
- After H(a,8), A plays c8. The finish c8–c9 survives any following wall because H(b,8) overlaps H(a,8) and H(c,8) overlaps H(d,8). The first B reply was a wall. B still starts its only intervening pawn turn in rows 3–6 and can reach neither row 1 nor c9.
- After H(b,8), A plays a8. The finish a8–a9 survives any following wall because its only cutting slot H(a,8) overlaps H(b,8). The same pawn argument applies.

This proof permits every legal B reply and arbitrary remaining stocks. It also applies starting at b7 with A to move, provided b7–b8 is open and the other hypotheses hold when A takes that step.

## Exact histories and checked replies

The common first 33 half-turns are

```text
e2 e8 e3 e7 e4 e6 e5 e4 e6 e3 Hd2 d3 e7 Hd8 f7 Hf8
g7 Hh8 Hb2 d4 Hf2 d3 Va3 e3 Hh2 f3 g8 g3 f8 h3 e8 h4 d8
```

The next moves reach the positions of the theorem.

| First branch wall | Suffix from half-turn 34 | B reply turn | Replies covered |
|---|---|---:|---:|
| V(c,7) | Vc7 d7 Hd6 Va5 g4 e7 f4 f7 e4 f6 d4 e6 c4 d6 b4 c6 c4 b6 b4 b7 | 54 | 85 / 92 |
| V(c,8) | Vc8 d7 Vc6 Va5 g4 d6 f4 d5 e4 c5 d4 b5 c4 b6 b4 b7 | 50 | 87 / 94 |

Every covered reply preserves the hypotheses for A b8. The independent checker also expands the complete short finish after each covered reply. It checks 7,520 and 7,871 second B replies and 14,196 and 14,878 third B replies, respectively. A never spends another wall.

## Exact obstructions at the five-half-turn deadline

The seven outstanding first walls are H(a,7), H(a,8), H(b,7), H(b,8), V(a,8), V(b,7), and V(b,8). H(a,7) and H(b,7) make b8 illegal. After each of the other five, B has the following legal continuation if A starts b8.

| First B wall | B wall after A b8 |
|---|---|
| H(a,8) | V(b,8) |
| H(b,8) | V(a,8) |
| V(a,8) | H(b,8) |
| V(b,7) | H(a,8) |
| V(b,8) | H(a,8) |

Each pair leaves A more than two ordinary edges from row 9. B has stayed at b4. Before A's two remaining actions B has at most one pawn action, and the pawns stay separated by at least two rows, even if A steps back to row 7. A cannot jump to shorten the route. Any later wall can only delete edges. These lines therefore rule out every five-half-turn win starting with b8 after the listed walls. Alternate first actions and longer deadlines remain open. Short searches on those seven entries reached caps. The histories earlier than b7, including the choice to play V(a,5), still need coverage of other B replies.

[Checker](86-verify-b7-policy.py) · [Exact histories and checked counts](86-b7-policy-replay.json) · [Independent ranked replay at b7 and b8](86-roof-retreat-replay.json) · [Bounded search on exceptions](86-roof-b7-exceptions-search.json).
