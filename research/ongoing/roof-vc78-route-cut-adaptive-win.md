# Adaptive finish after the V(c,7)/V(c,8) route cut

**Date:** 2026-11-27. **Scope:** two exact descendants of the Stage 84 roots only. No claim is made about other replies from the predecessor or the standard opening.

## Checked local theorem

In each line below, the full history reaches A at b8, B at c4, A to move, with stocks (4,4). The exact histories are in the machine-readable case file; the suffix after half-turn 34 is shown here.

- After B's V(c,7): `d7, H(d,6), V(a,5), g4, e7, f4, f7, e4, f6, d4, e6, c4, d6, b4, c6, c4, b6, b4, b7, c4, b8, H(a,8)`.
- After B's V(c,8): `d7, V(c,6), V(a,5), g4, d6, f4, d5, e4, c5, d4, b5, c4, b6, b4, b7, c4, b8, H(a,8)`.

At this exact state A wins within three half-turns against **every** legal B reply:

1. A plays `c8` from `b8`.
2. After any legal B move, A plays `c9` and wins.

The key edge is `c8–c9`. The only wall slots that delete it are `H(b,8)` and `H(c,8)`. The position already contains `H(a,8)` and `H(d,8)`, respectively overlapping those two slots. Thus no legal B wall can close `c8–c9`. B is at `c4`, so no one-move pawn reply can occupy `c9` or create jump contact with A at `c8`. Every other legal reply leaves the finishing step available. This is a direct geometric proof; the full-rule certificate independently expands all B pawn and wall replies.

The result is useful precisely because B's `H(a,8)` does cut A's originally prescribed `b8–b9` route. The concrete attempt to refute that fixed route therefore reaches a state where A can switch to the guarded c-file finish.

## Verification and limits

The full-rule frontier certificate is rank 3 in both cases. Independent replay from the standard empty position verified the exact prefixes and checked 89 B replies / 85 wall replies in the V(c,7) line, and 91 B replies / 87 wall replies in the V(c,8) line. The checked certificate is in `roof-vc78-after-wall-cut-5.json`; the independent output is `roof-vc78-after-wall-cut-verification.json`.

This proves a local win only after the specified B pawn replies and the route-cutting `H(a,8)`. It does not prove that A can force arrival at either state against all earlier B choices. The broader post-counterwall roots remain unresolved. The fixed-route audit is exact for its prescribed route; the earlier generic “protected route” negative remains conservative and is not used in this proof.

Artifacts: [exact histories](roof-vc78-after-wall-cut-cases.json) · [ranked full-rule certificate](roof-vc78-after-wall-cut-5.json) · [independent replay output](roof-vc78-after-wall-cut-verification.json) · [fixed-route refutation audit](roof-vc78-fixed-route-exact-audit.json).
