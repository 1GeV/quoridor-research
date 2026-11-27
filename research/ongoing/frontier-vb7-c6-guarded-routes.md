# Guarded routes at the Stage 84 V(b,7) c6 frontier

A can reach c6 against every reply after c8, H(b,8), V(c,7). The full-rule replay yields 4,070 distinct B-turn arrival states.

A departure edge is guarded when each initially compatible wall that would close it also removes every route from the departure square to the goal. The actual board after that wall and any other placements is a subgraph of the board with just that wall added. If A legally stands at the departure square, the edge is therefore open. The earliest-arrival route search also bounds the time before B can contact A or reach its own goal. The replay checks the edges and expands an ordinary-move cone independently of the search. A second verifier variant includes projected contact and all wall-enabled diagonals. It handles the V(a,6) repair that the no-contact test misses.

The fixed-route scan verifies 11 of the 4,070 B-turn arrivals. One reference arrival follows B:g4, A:c7, B:f4, A:c6. At this exact position, the verified strategy covers 93 of 94 B replies, with a bound of 20 half-turns counted from the B turn for those replies. The replay checks 14,384 route leaves. V(a,6) is answered by V(c,5), with conditional finishes. The uncovered first reply is V(b,5), which blocks c6–b6 and c5–b5. Other c6 arrivals and the full V(b,7) branch are open.

[Frontier replay and scan](frontier-vb7-c6-guarded-routes.py) · [C6 family scan](frontier-vb7-c6-guarded-routes.json) · [Projected route verifier](frontier-contact-guard.py) · [Policy replay](frontier-vb7-c6-contact-policy.py) · [Certificate](frontier-vb7-c6-contact-policy.json)

## Follow-up after the V(b,5) reply

A:c5 leaves H(c,4) as the sole uncovered reply among 88 in the bounded template. A:V(c,4) leaves H(c,5) as the sole one among 84. These two exact exits reached the layout limit at horizon 25, with no full-game outcome. A different response, V(c,5), protects c6–c5–c4 by the unique-exit theorem. The full-rule checker verifies the transfer through 6,603 ordered B reply pairs and 3,306 distinct c4 states. A single fixed route wins in 316 of these. Two exact sampled layouts with B still at f4 have complete policies over 76 and 75 legal replies, both within 16 half-turns from c4. The remaining c4 states include one with B already adjacent at d4. This contact case and the full family are open.

The checker rejects a certificate missing the V(b,5) reply after the V(a,6) repair, and rejects a route that starts with an illegal c6–c8 move.

[Unique-exit and stock results](wall-route-and-stock.md) · [New c4 checker](frontier-vb7-c4-after-double-cut.py) · [c4 family scan](frontier-vb7-c4-after-double-cut-scan.json) · [Two completed c4 certificates](frontier-vb7-c4-completed-arrivals.json)

## Pawn contact at c4/d4

The two pawn replies e4 and d4 during the transfer produce A at c4, B at d4 and B to move with reserves (3,4). From that exact arrival, the checked policy wins after 83 of the 84 legal first B replies. It takes at most 16 half-turns measured from the B turn on those branches. The checker replays 12,240 route leaves. B:b4, a straight jump, is the open reply. With A:b5 and B:b6, A:b7 has a tested defensive answer V(a,7). A 25-half-turn pilot hit its resource limits in both this descendant and the original B:b4 position. The both-route projection permits a wall-cut test using B's goal component as well as A's. It was insufficient to close B:b4 within the tested template.

[Contact policy and replay](frontier-vb7-c4-contact-certificate.py) · [Bounded exact pilot](frontier-vb7-c4-contact-open-25.json)
