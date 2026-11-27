# Experimental exact-belief wall envelope

The Node solver searches for an attacker policy over a fixed horizon. Its state contains the pawn squares, turn, wall reserves, remaining half-moves, visible walls added after entry, and Ω, the exact set of hidden defender-wall layouts. The independent Python checker rebuilds Ω from the entry and the transitions. Both programs use the existing coordinate and wall conventions. A heads toward rank 9 and B toward rank 1.

## Transitions and footprint

- A hidden defender action enumerates every concrete hidden slot for each current layout. It checks overlap and crossing, and checks both goal routes on the resulting full board. Each legal extension adds the slot identity. The transition spends one wall and half-move, and the union deduplicates layouts reachable in different orders. The existing slot conflicts with itself, so reuse fails the compatibility check.
- A defender visible wall keeps exactly the layouts in which the same wall is legal. An attacker visible wall must pass compatibility and both route checks in every represented layout.
- The footprint is computed once from the entry geometry for the entire horizon. The relaxed trace includes an edge-free stay for wall turns and permits every nonbacktracking hop through an adjacent pawn. It records the first edge to that pawn, the straight-landing edge used for priority, and both perpendicular landing edges whenever they are open at entry. An edge already blocked at entry stays blocked. Later wall cuts can enable a diagonal by suppressing a straight jump, and the relaxed trace already includes that diagonal.
- Inductively, every pawn pair and side reached before the horizon occurs in the relaxed trace. All inspected edges of that turn either occur in the footprint or were already blocked at entry. A hidden wall therefore cannot affect the pawn move set or the straight-versus-diagonal decision. The checker also compares the projected and exact move sets for every represented layout on each replayed state.
- Each real defender action maps to a checked branch containing its actual hidden layout. The selected attacker action is legal throughout Ω. The certificate requires every explored branch to reach the attacker's goal before the rank expires, so the same policy can be followed on each corresponding concrete line.

The solver omits hidden attacker walls and requires one attacker policy across all layouts within a belief. Either restriction can prevent it from finding a concrete winning policy. Search caps abort the entire candidate without retaining a partial belief or a partial certificate. A capped result or an exhausted bounded search gives no game-theoretic verdict. The explicit belief set can grow combinatorially.

The checker uses the supplied local entry states and verifies their static legality. It does not verify prior reachability or implement a separate repetition or move-limit adjudication. The replayed local results assume goal arrival under the stated move and wall rules.

## Reproduce

Run from the directory containing this report. The solver requires a fresh output filename. The checker takes the original case file as its trusted specification and checks every positive result.

    node --check frontier-exact-belief.mjs
    $run = Join-Path $env:TEMP ('exact-belief-' + [guid]::NewGuid().ToString() + '.json')
    node frontier-exact-belief.mjs frontier-exact-belief-regression.json $run
    & 'python' frontier-exact-belief-verify.py frontier-exact-belief-regression.json $run --regression

The recorded run used Node 24.19.0 and Python 3.13.7. The raw result is in frontier-exact-belief-regression-result.json. The independently checked counts and mutations are in frontier-exact-belief-regression-check.json.

## Recorded results

Eight cases produced eight verified transition probes, three independently replayed local win certificates, one intentional belief-cap hit, and nine rejected mutations.

| Case | Verified result |
| --- | --- |
| One hidden defender placement then an attacker wall check | Ω contains 80 one-wall layouts after e2 and the hidden placement. Hb1 is legal in 79 and rejected because it overlaps Ha1 in the remaining layout. He1 is legal in all 80, and the accepted placement spends one attacker wall. |
| Visible defender wall after a hidden placement | After e3, defender Hb1 keeps 79 layouts and drops the Ha1 history. |
| Second hidden defender placement | 6,124 legal ordered extensions yield 3,062 distinct two-wall layouts. Reusing a slot and crossing Ha1 with Va1 are excluded. |
| Jump priority | A 64-layout probe starts with adjacent pawns. Removing the inspected straight-landing edge b4–c4 from the recorded footprint is rejected. |
| Illegal route cuts | Hidden placements that cut either pawn's route are excluded. In a separate probe, visible Va1 is compatible with hidden Ha2 and still fails because the combination cuts A's route. |
| Positive certificates | A wins within one, two, and nine half-moves from three specified local entries. The certificates have 1, 16, and 55 rows. The two-ply proof covers 10 visible defender walls and a hidden defender branch with 112 layouts. The nine-ply proof selects one attacker visible wall. |
| Deliberate cap | A one-layout cap reports an inconclusive result without a certificate as soon as another layout is needed. |

The multi-history attacker-wall checks are transition tests. The three positive certificates concern their own local entries. The opening-entry probe exercises a transition sequence and makes no claim about the opening outcome.

