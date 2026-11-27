# Most initial lower replies admit a short replacement table

In Stage 56 let A place H(b,2) on half-turn 19, with A on g7 and B on d3. Classify B's legal wall placements on half-turn 20. Here a lower wall means a placement leaving the induced graph on rows 7–9 unchanged. There are 31 upper and 81 lower replies.

Of the lower replies, 63 preserve the original Stage 57 candidate set and its connected augmented graph. Another 10 admit replacement candidate sets of size at most six. The verifier publishes those sets, their decision tables, and their checks. At each decision the checker includes every ordinary B move and the option of staying. It checks the pre-move row gap, A wall legality, and a six-move ordinary distance lower bound at every sprint entry.

The proof of Stage 57 applies to each replacement as well. It wins by half-turn 45 if subsequent B walls preserve its chosen connected augmented layout during preparation and the fixed upper graph throughout. The weaker route test of Stage 60 covers the eight remaining first lower replies.

[Checker](59-verify-first-lower-replies.py) · [Table and counts](59-first-lower-replies-check.json) · [Stage 57](57-third-roof-with-lower-waits.md)

