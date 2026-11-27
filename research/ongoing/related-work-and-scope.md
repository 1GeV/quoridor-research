# Related results and what they do not settle

## Fixed small boards: retrograde reuse

Ikeda, Iwanaga, Sakamoto, and Ito study a 5×5 Quoridor miniature. For one fence per player, they report a perfect-play second-player win. For positions with at most two fences per player, their retrograde run enumerates 498,764 positions. Splitting states by number of walls and reusing lower-wall layers reduces the number enumerated at once by about 14%, but the authors report that roughly 80% of lower-layer win/loss labels change and that the method does not reduce computational complexity in their experiment. This is directly relevant to our wall-inventory layers: reuse is possible, but merely layering by wall count is unlikely to be a decisive compression. The 5×5 outcome is a regression target, not evidence for the 9×9 standard opening.

Source: Ikeda et al., “An analysis of Quoridor by reusing results from the reduced version,” Journal of Robotics, Networking and Artificial Life 10(3), 231–234 (2023). [J-STAGE article](https://www.jstage.jst.go.jp/article/jrnal/10/3/10_4/_article/-char/ja) · [PDF](https://www.jstage.jst.go.jp/article/jrnal/10/3/10_4/_pdf/-char/ja)

## Generalized boards: complexity boundary

Two 2026 preprints prove PSPACE-completeness for generalized Quoridor on board sizes that are part of the input; one gives a formula-game reduction, and another gives a graph-Hex reduction. This rules out a polynomial-time algorithm for the generalized input problem unless P = PSPACE, but it is not an exponential-time lower bound. It does **not** solve, or prove intractable as a single fixed instance, the empty 9×9 opening with ten walls per player. A special theorem or a large exact computation for that one position remains possible.

Sources: Drop, Rin, and van der Velde, “Quoridor is PSPACE-Complete” (2026 preprint), [arXiv:2605.22747](https://arxiv.org/abs/2605.22747); Carboni and Muscillo, “One Hex reduction to rule them all: Quoridor, Maze Attack, Pinko Pallino and Blockade are PSPACE-complete” (2026 preprint), [arXiv:2606.28931](https://arxiv.org/abs/2606.28931).

## Implications for this project

1. Keep separate claims for a reduced-board result, a local reachable state, a bounded-horizon certificate, and the standard opening.
2. Treat retrograde wall-count reuse as a baseline to compare against the adaptive footprint abstraction. Do not assume fewer walls means the same outcome: adding legal wall options can change a state’s value.
3. Prioritize certificate-producing reductions of the standard-root reply tree. Generalized PSPACE-completeness motivates structural compression but does not imply this root is hopeless or has no winning strategy.


