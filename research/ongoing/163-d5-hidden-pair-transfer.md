# Stage 163. A shared b5 policy for 2,467 wall pairs

Start from the exact Stage 99 d5/f4 position with reserves (4,5) and B to move after half-turn 41. B places a wall, A plays c5, then B places a second wall. Assume neither wall is V(c,4). This gives 7,780 legal ordered histories and 3,890 distinct layouts at c5/f4, with A to move and reserves (4,3). A wins by half-turn 61 against all legal continuations on 2,467 of those layouts.

The certificate plays b5 and checks a common continuation on the reference board without the two installed walls. It includes every compatible and legal B wall reply and every B pawn destination. The H(a,7) reply selects V(b,8) and an additional exchange. The projected defender at both of these B turns is either still at f4 or makes an ordinary pawn move. The checker verifies the separation of f4 from b5 on the reference graphs. Further edge deletion cannot create pawn adjacency there.

For each actual pair, the verifier checks that both walls leave c5–b5 open. It discards B wall actions conflicting with an installed wall. An action legal on the actual board preserves both routes on the reference because the reference has more edges. Each surviving route must remain open on the actual board. For an A placement, the checker tests compatibility and both goal components for the actual layout and eligible B squares. If an optional placement at a route leaf is already installed, A skips it. The reference route projection after such a placement includes a stay by B, so it covers the unchanged square. The H(a,7) repair exchange requires V(b,8) to be available as a new placement.

The projected pawn moves at route leaves include all open two-edge paths through A. Any diagonal enabled by an installed wall is included on the reference graph. The same route-cut exclusion transfers to the actual board because goal paths can only disappear when extra walls are added. The mask representation is checked against the graph implementation on the exact two-wall layouts and the reference policy boards.

The two-wall policy leaves 1,423 layouts unresolved. The report records the first failed sufficient test in each. Stage 162 already closes the initial V(a,7) reply. Stage 163 alone closes no additional first wall reply at d5.

```powershell
Set-Location '../ongoing'
& 'python' -B '163-verify-d5-hidden-pair-transfer.py'
```

[Verifier](163-verify-d5-hidden-pair-transfer.py) · [Policy and layout partition](163-d5-hidden-pair-transfer-check.json)
