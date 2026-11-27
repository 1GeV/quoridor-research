# The Stage 84 V(b,7) funnel

The root here follows A:d8, B:V(b,7), with A at d8, B at h4, and reserves (5,6). The checker rebuilds the full history from the standard opening and enumerates legal actions under the full rules.

A:c8 threatens c9. Of the 102 legal replies, 101 leave an immediate A finish. H(b,8) is the sole reply that prevents it. A:V(c,7) then closes the sides of the top of the c-file. Closing c6–c7 with H(b,6) or H(c,6) would trap A away from every goal square at either c8 or c7, so B cannot place either wall during the descent. B cannot reach the c-file in two moves from h4. Accordingly A can play c7 and c6 on the next two A turns.

The checker covers 92 first B replies and 8,132 ordered pairs of replies, reaching 4,070 distinct states at c6. B moves next. B is on one of eleven squares from f4 to i5 and has 3–5 walls left. A has four walls left. In 86 of those states, c6–b6 is already blocked. A finish from c6 still requires a strategy for the resulting layouts. The known 19-half-turn defense continues to apply from the V(b,7) root.

[Reproducible checker](frontier-vb7-c8-funnel.py) · [Full results](frontier-vb7-c8-funnel.json) · [19-half-turn defense](frontier-vb7-tempo.md)
