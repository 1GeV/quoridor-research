# Both immediate sparse cuts force a third defending wall

Use the two immediate sparse cuts of Stage 47, with the full stocks (9,10) and B to move. For k=1 or 2, A is on e(8−k), B on e(k+1), and H(d,k) is the sole installed wall. The cut occurs on half-turn 15−2k. An upper wall deletes an edge with both endpoints in rows 8−k through 9.

**Theorem.** A can win by half-turn 29 or force B to place a third wall by half-turn 28. Thus A wins against all B continuations allowed at most two walls after the cut. The file-reflected seeds have the same guarantee. On histories where B plays its second upper wall with no previous lower wall, A can force a third upper wall or win by the same deadline, even allowing arbitrary subsequent lower placements.

## The initial policy

Follow Stage 49. If A completes its ascent without an obstruction and B has made at most two upper placements, A has used at most two lower preparation walls and at most two lateral moves, in addition to k+1 steps north. This finishes by half-turn 25. An obstruction requires at least two upper walls. If a B lower wall preceded the second upper wall, B has already used three walls.

Otherwise the first obstruction is exactly among the Stage 54 histories. The audit regenerates all previous legal B replies with zero, one, or two upper walls and no lower wall. At the obstruction, the two-step route in Stage 53 exists. The Stage 54 table verifies the Stage 52 continuation directly for 172 gap-1 and 462 gap-2 entries. These continuations permit later B lower walls. Before a reactive A wall, a B wall cannot cause the distance to tie, so a B lower placement on that reply cannot affect compatibility of the chosen repair.

## The deferred cases

Stage 55 verifies legal proactive repairs at all 14 obstructions where the reactive test failed. A starts by placing the repair. It preserves both lateral edges of the bypass and the whole vertical route at its end. The repair raises B's distance to at least l+3, where l is A's remaining number of upward steps. The row gap is initially at least four. A follows the two lateral steps, with two intervening B replies after the wall and before A reaches the destination file. If either reply is a third upper wall, the wall alternative holds. Otherwise the horizontal and vertical routes remain open. Both B replies are ordinary moves or lower placements, so B is still at distance at least l+1 and at least two rows below A after the two lateral steps. Stage 49 now gives the finish unless another upper wall occurs.

The remaining 84 obstructions have a two-row gap and B distance at least l+2. At each one the checker finds a two-step bypass ending in a file different from B's file. After the first lateral step, B cannot jump. If B moves upwards, the new gap is one, but B's file did not change. A takes the second lateral step. A is now at least one row above B, and if the gap is one then the files differ. B has distance at least l+1.

While A now climbs vertically, B remains nonadjacent before every B turn. When the row gap is one and B moves upwards, it does so in the other file. A advances to restore the one-row gap. A B lateral move or lower wall leaves B's row unchanged, so A's advance restores a gap of at least two. B cannot occupy A's next cell or use a jump. The distance margin from Stage 49 applies with this adjacency check. No third upper wall means A finishes.

## Deadline and verification

Before an obstruction A has made k+1−l north steps, at most two lower placements and at most one lateral step. After it A makes at most l+3 actions, including any optional repair. A uses at most k+7 actions from the cut, counting both parts. The last possible A action is therefore on half-turn (15−2k)+2(k+7)=29. The B wall alternative occurs by half-turn 28. A uses at most three additional walls.

The proof uses a finite prefix audit and local distance checks. Reproduce them in order from this directory with the configured Python 3.13 executable.

```powershell
$python = 'python'
& $python -B '54-audit-two-wall-obstructions.py' | Set-Content -Encoding utf8 '54-two-wall-obstruction-audit.json'
& $python -B '55-verify-third-wall-forcing.py'
```

The Stage 52 distance arithmetic is checked in Lean. The concrete board replay and wall checks are in Python. The result closes the two-wall resource case at the two immediate seeds. The deeper gap-1 seed has its separate one-wall result in Stage 51. Full-stock outcomes still require further continuation.

[Stage 54](54-two-wall-obstruction-audit.md) · [Deferred-case verifier](55-verify-third-wall-forcing.py) · [Output](55-third-wall-forcing-check.json) · [Lean](52-two-step-bypass.lean)

