# Vertical walls alone cannot save the first player

At the standard empty 9×9 opening with ten walls each, B has a strategy to win against every A strategy that uses only pawn moves and vertical walls. B also uses only pawn moves and vertical walls. B reaches row 1 by its eighteenth turn, which is half-turn 36.

A starts at e1 and aims for row 9. B starts at e9 and aims for row 1. Vertical walls cut horizontal pawn edges only. This leaves every file's vertical edges open. Each player therefore has a static route to its goal row from every cell throughout such a game. The standard straight and diagonal jump rules apply.

## A legal wall reply to every A wall

Whenever A places a vertical wall, B places a geometrically compatible vertical wall anywhere. B has the inventory because its wall count matches A's count after each completed turn pair. There are eight column boundaries. Each has eight vertical-wall slots. One placed vertical wall forbids at most three slots on its own boundary. With at most nineteen walls on the board at the moment of the reply, some boundary has at most two walls. At least two slots on that boundary are compatible. All vertical placements preserve both routes because the file edges remain open.

Treat an A pawn action and its B pawn reply as a pawn round. A wall and its B reply leave both pawn cells unchanged. Pairing walls thus ensures A always moves first in a pawn round. Up to ten wall pairs can occur. The layout may differ between pawn rounds.

## B's pawn strategy

B stays in file e and advances toward row 1. When A occupies its next cell, B jumps straight toward row 1 if that is possible. If A occupies e1, B can jump diagonally to row 1 whenever e1 has an open lateral edge. The only other case is A at e1 with both lateral edges blocked and B at e2. B then goes to e3. Continue matching wall actions. A's next pawn move is necessarily e1→e2 because e1 has that single open edge and e3 is two rows away. B replies e3→e1 by a straight jump and wins.

## Proof of winning before A

Before B's first straight forward jump, retreat, or victory, all earlier B pawn moves were ordinary. At the start of each such A pawn turn, the two pawns have the same checkerboard color. They began with the same color. Ordinary moves by each player once per pawn round preserve this relation, and wall moves never change color. A thus also made only ordinary moves in this part of the game. Straight and diagonal jumps both require adjacency, which is impossible at the same color. In particular A cannot win on any of the first seven pawn turns without B having jumped earlier.

Suppose B makes its first straight forward jump on pawn turn j. Just before that jump let A be at row 1+d. Since A has made j ordinary moves from e1, d≤j. B's jump lands on row d. Until B's possible endgame retreat to e3, B's row is nonincreasing. Any forward straight jump made by A during that interval lands at row at most 1+d. Every other A move increases its row by at most one. Induction from pawn round j therefore bounds A's row after its ith pawn move by 1+i for as long as B proceeds without the retreat. With a forward straight jump, B wins by pawn turn seven if it does not need the retreat. This comes before a possible A win.

If B must retreat when A occupies e1, then A is at e1 immediately before the retreat and can get only as far as e2 on its next pawn move. B wins in the following reply. If there has already been a forward straight jump, B reaches e2 by pawn turn six or earlier. The retreat and finish then take B at most eight pawn turns in total.

If B has made no straight jump, a retreat cannot be needed. At the start of the relevant A pawn turn, B would have been at e2 and both pawns still the same color. A can reach e1 only by an ordinary move from a lateral neighbor because B occupies e2. The just-used lateral edge is open when B replies, so a diagonal finish is available. Without a straight jump B thus reaches row 1 by its eighth pawn move unless A wins earlier on its own eighth pawn move. In that event all eight A pawn moves would have to be forward ordinary steps in file e. A would then be on e5 after its fourth pawn move, and B would have jumped straight from e6 to e4 on its fourth pawn move. This contradicts the no-jump case.

In all cases B wins within eight pawn rounds. There are at most ten wall rounds, so B's winning turn is no later than its eighteenth.

The proof covers every A pawn move and every legal vertical placement, including placements that close both lateral exits at a center-file endpoint. It gives a B policy up to A's first horizontal wall in the original game. A root certificate requires a continuation for each first horizontal wall reached under that policy, or a different opening policy.

[Pawn-round verifier](15-verify-vertical-policy.py) · [Pawn-round verifier output](15-vertical-policy-check.json)
