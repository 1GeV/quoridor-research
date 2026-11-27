# Five-wall multi-rank result through turn 16

The canonical ten-wall defense stops all 896 remaining ordered pawn traces in each of the 4V+1H and 5V splits. For each split, 448 traces place their three lateral moves on two ranks and 448 place them on three. This completes both splits together with the one-lateral and same-rank cases in [the earlier reduction](parallel-root16-five-trace-reduction.md).

| Quantity | 4V+1H | 5V |
|---|---:|---:|
| Trace/guard/layout combinations after triple enumeration | 63,048,608 | 20,728,790 |
| Excluded by first-guard selection | 29,419,035 | 9,855,887 |
| Excluded by the local strip test | 33,136,457 | 10,561,853 |
| Excluded by the whole-board stop | 492,784 | 310,184 |
| Remaining combinations | 332 | 866 |
| Exact move-order replays of remaining combinations | 523 | 1,304 |
| Canonical wins | 0 | 0 |

The first defender move installs Hd8 when the defender starts. For an attacker-first opening the checker also admits He8 when the final inventory contains a wall conflicting with Hd8. The opening guard check verifies that a geometrically compatible Hd8 preserves both routes in the possible opening board configurations. In 4V+1H the attacker can supply either guard. The chosen guard remains an eligible attacker slot, and 969,648 inspected trace/guard/layout combinations include it in the attacker inventory. Replay charges a placement to the player who makes it and uses the actual guard selected for that history.

The envelope uses first arrival at every rank from 2 to 8 whose exit file equals its entry file. The opening e2 exception itself stops that file. A wall cutting a future trace edge cannot already be present. Earlier defender stops are included whenever they could cover a visited file and leave the exit rung open. A legal stop on this envelope also works on the actual prefix. Each surviving replay allows all five attacker placements in arbitrary order and timing. The repair was invoked zero times. The v5 run also checked a sample of global exclusions by 73,828 exact replay calls. The v4 counts above use only the survivor replays.

The aggregation scripts regenerate all 896 pawn words independently by choosing three lateral move positions among the first ten pawn moves, check uniqueness and both rank counts, and reconcile the per-trace survivors against the exact call counts. The searches and geometric filters use the project's common JS wall conventions.

- 4V+1H [enumeration](parallel-root16-five-v4-multirank.mjs), [complete per-trace evidence](parallel-root16-five-v4-multirank-0-896.json), [aggregation check](parallel-root16-five-v4-aggregate.mjs).
- 5V [enumeration](parallel-root16-five-v5-multirank.mjs), [traces 0–31](parallel-root16-five-v5-multirank-0-32.json), [traces 32–895](parallel-root16-five-v5-multirank-32-896.json), [aggregation check](parallel-root16-five-v5-aggregate.mjs).
