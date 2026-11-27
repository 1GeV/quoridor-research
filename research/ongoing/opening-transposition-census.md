# Quoridor opening census

This reproducibility sample enumerates all legal histories through the first
three half-turns of standard 9×9 Quoridor with ten walls per player. The web
rules come from 1GeV/quoridor commit
32dc7787eeefd5359cf52c451e9e88c0a14cd989. The census uses the web engine's
coordinate convention.

| Half-turn | Histories | Distinct positions | Distinct up to left-right reflection |
| ---: | ---: | ---: | ---: |
| 1 | 131 | 131 | 66 |
| 2 | 16,677 | 8,725 | 4,391 |
| 3 | 2,062,264 | 369,154 | 184,634 |

With Node.js 22 or newer, run this command from this directory.

```sh
node --max-old-space-size=256 opening-transposition-census.mjs ../../vendor
```

Compare the output with opening-transposition-census.json. The keys record the
wall layout, both pawn squares, both remaining wall stocks, and the player to
move. Each half-turn has its own census. Reflection maps pawn columns and wall
anchor columns separately. The census checks that reflection is an involution
on the enumerated set. The counts measure the reduction from merging identical
and reflected positions at these depths. The perfect-play outcome is open.
