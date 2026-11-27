# Quoridor exact-search research

Research on the standard two-player 9 × 9 game with ten walls per side.
The game begins with A on e1 moving first toward row 9 and B on e9 moving
toward row 1. The perfect-play outcome of the standard opening is open.

## Verified results

| Result | Scope |
| --- | --- |
| [Vc8, full reply frontier after half-turn 55](research/ongoing/vc8-p55/REPORT.md) | All 79 legal B replies verified. A wins by half-turn 83. [Reproduction bundle](research/ongoing/vc8-p55/vc8-p55-reproduction.zip). |
| [Vc8, g4 response frontier](research/ongoing/vc8-g4-complete.md) | All 79 legal responses to the given 57-move prefix. A wins by half-turn 83. |
| [Sixteen-turn opening defense](research/ongoing/research-root-delay-16.md) | From the standard opening either player can survive the opponent's first 16 turns. |
| [Seventeen-turn defense, eight attacking walls](research/ongoing/research-root-delay-17-local-summary.md) | All 144 traces in this wall-count slice. The all-wall-count conclusion remains open. |
| [Finite-win horizon](research/ongoing/PhaseHorizon.lean) | Lean proves a uniform upper bound of 215,082 half-turns for any forced win from the standard opening. |
| [Opening geometry pilot](research/ongoing/root-geometry-pilot/REPORT.md) | One checked B strategy covers over 16 trillion reachable zero-stock layouts. The winning condition from the standard opening remains open. |
| [Exact opening transpositions](research/ongoing/opening-transposition-census.md) | Reproducible census of the first three half-turns. |
| [Continuation checkpoint](research/ongoing/CHECKPOINT.md) | Open frontiers, prior certificates and known counterexamples. |

## Reproduce

Use Python 3.13 and Node.js 24. The latest certificates and the short
checks run using the standard libraries:

```sh
cd research/ongoing
python -B verify-vc8-g4.py
node research-root-delay-16-complete.mjs
python -B research-root-delay-17-eight-coverage.py
node --max-old-space-size=256 opening-transposition-census.mjs ../../vendor
```

The latter two commands audit the recorded batches and their coverage.
Their linked reports give the algorithms and the individual scan commands.
The g4 check independently enumerates legal moves and replays strategy
certificates. Python assertions must be enabled.

To check the highlighted Lean theorems using the pinned toolchain:

```sh
lake update
lake exe cache get
lake env python verify-lean.py
```

See [Restore and resume](RESTORE.md) for large proof streams, historical
results, and where to pick up the research.

The game's website has a separate [repository](https://github.com/1GeV/quoridor).
The only vendored website source is `rules.js` at
`32dc7787eeefd5359cf52c451e9e88c0a14cd989`. It is used for cross-checks.
The source is distributed under the [MIT license](LICENSE).
The optional [AI experiment notes](AI-EXPERIMENTS.md) summarize the
benchmarks and link the preserved endgame prototype.
