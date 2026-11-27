# Adaptive wall-envelope attacker solver: regression audit

**Date:** 2026-11-27  
**Status:** both the known six-ply certificate and a synthetic positive fixture that actually uses an attacker wall replay in the independent checker. Lean now verifies the finite-horizon pawn-tree invariance lemma for hidden edge deletions, and an independent soundness audit supplies the restricted solver's lifting argument. This is solver/certificate progress only; neither fixture settles the standard opening.

## Fixes found while running the regression

The first end-to-end check exposed four interface/checker defects:

1. The JavaScript runner writes an object containing `results`, while the Python checker initially expected a bare list.
2. The independent rules encode a wall as `(orientation, x, y)`, but the checker formatted it as the older nested-coordinate representation.
3. The checker had A/B pawn-coordinate updates reversed on pawn transitions.
4. The runner destructured the visible wall labels, then wrote the now-undefined `r.visible` count.

The runner and checker were corrected. The checker now accepts either documented JSON shape, distinguishes capped/unknown results from bounded no-wins, and only reports positive certificates as independently verified. Its two tampering tests remain enabled.

## Positive regression

Input: the existing legal ten-wall opening history ending at `A=e6, B=i9, B to move`, with reserves `(7,7)`, from `frontier-adaptive-wall-envelope-multiturn.json`.

Re-run with the attacker-wall solver at horizon 6 and a 30,000-node cap:

- Search: `win=true`, 12,461 states, 73,734 cached layouts.
- Independent replay: 12,461 projected states; 30,787 defender-visible-wall transitions; 904 hidden-pass transitions; 13,369 pawn transitions; legal opening prefix confirmed.
- Certificate tampering checks: both rejected.
- The certificate uses **zero attacker-visible-wall actions**. It therefore does not yet exercise that new action branch.

Artifacts: `frontier-adaptive-wall-envelope-attacker-regression-case.json`, `frontier-adaptive-wall-envelope-attacker-regression-result.json`, and the checker `frontier-adaptive-wall-envelope-attacker-verify.py`.

## Attacker-wall action regression

A second legal local fixture starts with custom inventories `(10,1)`, uses a replayed 14-action prefix, and reaches `A=e5, B=d4, A to move` with reserves `(9,0)`. At horizon 9, the solver emits a win certificate with one attacker-visible-wall action (`Hd1`, later in the policy); the independent checker verifies the whole 55-row policy, 102 pawn transitions, prefix, wall legality, and both tampering rejections. This exercises attacker-wall generation and replay, but is **not** a standard `(10,10)` opening history and does not test a hidden-wall pass followed by an attacker wall.

Artifact: `frontier-adaptive-wall-envelope-attacker-visible-wall-fixture.json` and `frontier-adaptive-wall-envelope-attacker-visible-wall-result.json`.

## Six V(c,8) cut descendants

The same solver was run on all six existing first-wall-cut descendants at horizon 17, with a 30,000-node cap per case:

| Defender's cut | Search result | Nodes | Interpretation |
|---|---:|---:|---|
| H(c,5) | capped / unknown | 30,000 | no outcome |
| H(d,5) | capped / unknown | 30,000 | no outcome |
| V(c,4) | no A win within horizon in the projected search | 28,680 | not a certificate that B wins or that the full game is lost |
| H(b,7) | capped / unknown | 30,000 | no outcome |
| H(c,7) | capped / unknown | 30,000 | no outcome |
| H(b,8) | capped / unknown | 30,000 | no outcome |

The independent certificate checker found no positive certificates in this batch. The one uncapped `false` result is only a finite-horizon search result; the other five are explicitly inconclusive. No full-game outcome was established.

Artifacts: `frontier-adaptive-wall-envelope-attacker-vc8-six-cases.json` and `frontier-adaptive-wall-envelope-attacker-vc8-six-results.json`.

## Soundness boundary and next work

The implementation permits attacker visible walls only before the defender's first hidden-wall pass. After that, it restricts the attacker to pawn moves. This restriction avoids choosing an attacker wall without knowing the identity of omitted defender walls. An independent soundness review confirmed the lifting argument, under the explicit condition that the footprint contains every inspected pawn edge through the horizon, including edges used to test straight-jump priority:

- Any real hidden wall avoids the footprint. Since walls only delete edges, all later pawn histories remain within the relaxed entry-board envelope; hidden walls cannot change pawn moves or jump-priority tests within the horizon.
- Before the first hidden pass, no omitted wall exists, so attacker walls are checked against the exact current known layout and both route conditions.
- After a hidden pass, the attacker is pawn-only; therefore omitted wall identities cannot invalidate a later attacker placement.
- Every real defender visible-wall reply is included. Checking it against a subset of the concrete walls can add illegal projected defender replies; the static hidden-slot count can add phantom passes. These are safe extra defenses, not a source of false attacker wins, so long as every real reply maps to a projected successor.

The independent checker verifies the emitted projected tree and the replayed prefix. For an optional way to justify attacker walls after hidden placements, see the common-subgraph check, its Lean reachability theorem, and the concrete replay of an eight-half-turn win. [Follow-up](robust-hidden-wall-standard-proof.md)

## Lean-verified footprint lemma

`PawnWallEnvelope.lean` formalizes a finite 9×9 orthogonal graph, ordinary and jump/diagonal pawn legality with straight-jump priority, and the relaxed footprint over all histories through a finite horizon. The theorem `hidden_deletions_tree_eq` proves that the legal pawn-action history tree is unchanged when arbitrary history-dependent common deletions are augmented by hidden deletions outside that footprint. The common deletions may touch the footprint; the additional hidden deletions may not. A `stay` action can model a projected wall turn, but this theorem does not itself prove that a particular wall placement is legal or preserves goal routes.

Independent rerun from `the Lean project root` with `lake env lean PawnWallEnvelope.lean` exited 0. There are no `sorry`, `admit`, or custom `axiom` declarations. Lean reports only `[propext, Classical.choice, Quot.sound]`. [Lean source](PawnWallEnvelope.lean) · [Verification log](PawnWallEnvelope.log).

Do not confuse this restricted implementation with `adaptive-wall-envelope-with-attacker-walls.md`, which proposes a more general exact belief-set model and remains design-only. Before using any new positive certificate as a Quoridor result:

1. Connect the JavaScript/Python footprint computation to the exact Lean footprint definition with a cross-implementation test, then formalize the remaining route-preserving wall-placement lifting conditions if useful.
2. Compare the common-subgraph sufficient conditions with exact hidden-layout tracking in cases with larger defender stocks.
3. Keep cap hits and bounded non-wins separate from full-game outcomes.
