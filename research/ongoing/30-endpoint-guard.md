# Two early wall replies can permanently protect e1–e2

Start from the standard empty board and use the descending e-file pawn policy of Stage 29. Consider the first two A wall placements, with arbitrary intervening pawn moves. Suppose both wall placements keep all e-file vertical edges open.

**Theorem.** B can choose its paired responses to these two placements so that every subsequent legal wall leaves e1–e2 open. These paired responses keep e open and preserve both static routes. They can be used within Stage 29.

A horizontal wall cutting e1–e2 must be H(d,1) or H(e,1). A placement of V(d,1) or H(c,1) makes H(d,1) geometrically incompatible. A placement of V(e,1) or H(f,1) makes H(e,1) incompatible. These four response slots all preserve the e-file vertical edges.

## First response and second response

After A's first wall, B chooses V(d,1) except in six cases.

| A's first wall | B's first wall |
|---|---|
| V(d,1) | H(c,1) |
| V(f,1) | V(e,1) |
| H(g,1) | V(e,1) |
| V(d,2) | H(c,1) |
| V(e,2) | H(f,1) |
| H(f,2) | V(e,1) |

After the second A wall, if the two attacks are already incompatible, B uses a legal vertical reply supplied by Stage 16. Otherwise B chooses the first of V(d,1), H(c,1), V(e,1), H(f,1) which preserves A's route and makes both attacks geometrically incompatible. B is still in file e and has a route there.

The independent verifier regenerates the legal slots and the route test. For every one of the 112 A first wall slots preserving e, the specified first response is compatible and preserves the route from every nonterminal A cell with a route in the one-wall graph. The second response is verified for every second A compatible e-preserving slot and every nonterminal A cell with a route after that placement. These quantifiers cover all intervening pawn moves. The second reply is selected using A's actual cell. Once both attacks are incompatible, additional wall deletions and pawn moves do not restore geometric compatibility.

The protection applies when both A placements precede the first closure anywhere in file e. Together with Stage 29 this removes one live gap from the continuation cases for that prefix. The strategy still needs to cover earlier cuts and cuts at the other remaining gaps.

[Policy table](30-endpoint-guard-check.json) · [Independent verifier](30-verify-endpoint-guard.py) · [Output](30-endpoint-guard-verification.json)
