# AI experiments

The 64-round Gen85 EMA run finished 512 self-play games and 1,024 optimizer
updates. In the first held-out cohort against the pinned deployed engine,
the candidate won 6 games, lost 9, and left 1 unfinished at the 240-half-turn
limit. Both engines used a 1,200 ms budget per move including inference.
The reserve cohort was skipped after the candidate missed the first
qualification gate. The website's default model was retained.

The certificates in this repository can serve as regression fixtures for
endgame moves. Their full reachable positions, stocks and wall layouts are
part of each claim. Generalization to arbitrary positions or a measurable
improvement in the website engine remains to be tested.

An earlier pawn-only endgame prototype was integrated in a local web build.
On eligible desktop turns where it found a proof, the warm median from
Continue to move application fell from 108 ms to 60 ms. The first six
paired games at 1,200 ms per move finished 2–4 against the deployed
reference. This sample showed no strength gain. The experimental early
return has not been released as the website default.

The [browser benchmark](experiments/pawn-endgame-cutoff/web-cutoff-report.md)
includes the timings and the [prototype](experiments/pawn-endgame-cutoff/)
contains the integration patch, a harness, and synthetic replay fixtures.
The precise [first-cohort counts](experiments/pawn-endgame-cutoff/held-out-strength/first-verified.json)
are recorded separately. The website revision and its model artefacts can
be retrieved from the website repository.
