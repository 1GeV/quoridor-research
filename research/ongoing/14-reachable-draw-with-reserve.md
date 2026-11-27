# A reachable draw with one wall in reserve

The standard empty 9×9 opening with ten walls each has a legal history to a position in which A is at f4, B is at f2, A is to move, and B retains one wall. Both players can prevent the opponent from reaching their goal row under full legal play from that position. The rule assumptions are those of Stage 13.

## Witness and verification

Start with the 20-wall sequence in Stage 13. Delete H(f,8) and assign the retained sequence to alternating movers starting with A. The pawns stay on e1 and e9. After 19 walls have been placed, the reserves are (0,1) and B is to move. The certificate lists 19 pawn moves with no additional walls. The final state is (f4,f2,A).

The independent verifier reconstructs the entire history from the standard empty opening. It regenerates legal pawn actions including both jump types and, whenever B can still place a wall, checks all 128 positions for legality. For each protected player's turn the certificate specifies one legal continuation. For each opposing turn the verifier follows every legal continuation. Every visited leaf is that protected player's win. Every other visited state remains in the certificate domain. This is the safety induction of Stage 13 with the extra wall slot in the state.

| Protected player | Nonterminal rows | Checked transitions | Checked wall transitions | Distinct wall exits |
|---|---:|---:|---:|---:|
| A | 1,411 | 2,566 | 632 | 64 |
| B | 1,118 | 1,822 | 19 | 8 |

The A certificate handles every legal timing and location of B's last wall under A's policy. B's certificate sometimes uses the remaining wall. Both quantifiers range over all opposing play consistent with the policy being checked. They establish that neither side can force a win from the specified position.

## Search scope

The bounded diagnostic completed the 20 one-wall deletions from the Stage 13 layout with inventory (0,1). In that set only deleting H(f,8) supplied a draw. The targeted rerun completed one 18-wall parent, obtained by deleting H(f,8) and V(h,2), with reserves (1,1). Its layer's pawn states were all decisive. The other 18-wall parents remain open in this study. The certificate uses the single independently checked 19-wall instance.

The opening moves in this witness can be chosen cooperatively. Extending a root claim requires reaching a safe domain against every legal opposing response for each of the two players.

[Certificate with move history](14-reserve-draw-certificate.json) · [Independent verifier](14-verify-reserve-draw.py) · [Verification output](14-reserve-draw-verification.json) · [Targeted diagnostic](14-reserve-draw-two-targets.json)
