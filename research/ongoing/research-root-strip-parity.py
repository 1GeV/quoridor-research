"""Check JavaScript stop masks against an independent coordinate graph."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from random import Random
from runpy import run_path
import subprocess

HERE = Path(__file__).resolve().parent
REF = run_path(str(HERE / "research-root-astra-rank-delay.py"))
WALLS = sorted(REF["SLOTS"], key=lambda wall: (wall[2], wall[1], wall[0]))
CUTS, GRAPH, COMPONENT, COMPATIBLE = (
    REF[name] for name in ("cuts", "graph", "component", "compatible")
)


def replacement_mask(strips, gap):
    blocked = 0
    for file in range(8):
        h = "H", file, gap
        if not COMPATIBLE(h, strips):
            continue
        after = GRAPH((gap, gap + 1), (*strips, h))
        if all(end in COMPONENT(after, begin) for begin, end in CUTS(h)):
            blocked |= 3 << file
    return blocked


def expected(indices, gap):
    placed = tuple(WALLS[index] for index in indices)
    local = tuple(
        w for w in placed
        if (w[2] == gap if w[0] == "H" else abs(w[2] - gap) <= 1)
    )
    if any(w[0] == "H" for w in local):
        return 16 if gap == 8 else 0
    if gap < 8:
        return replacement_mask(local, gap)
    answer = 511
    for guard in REF["GUARDS"]:
        if COMPATIBLE(guard, local):
            answer &= replacement_mask((*local, guard), gap) | (3 << guard[1])
    return answer | 16


def run(sample):
    rng = Random(20261127)
    selections = [(), *combinations(range(128), 1)]
    for count in range(2, 8):
        for _ in range(sample):
            selected = []
            for _ in range(count):
                available = [index for index, wall in enumerate(WALLS)
                             if COMPATIBLE(wall, [WALLS[i] for i in selected])]
                selected.append(rng.choice(available))
            selections.append(tuple(sorted(selected)))
    selections = list(dict.fromkeys(selections))
    probe = """
import {readFileSync} from 'node:fs';
import {guaranteedMask} from './research-root-delay-14.mjs';
const selected = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify(selected.map(s => [2, 3, 4, 5, 6, 7, 8].map(g => guaranteedMask(s, g)))));
"""
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", probe], input=json.dumps(selections),
        capture_output=True, encoding="utf-8", check=True, cwd=HERE,
    )
    actual = json.loads(completed.stdout)
    for indices, seen in zip(selections, actual, strict=True):
        for gap, mask in zip(range(2, 9), seen, strict=True):
            assert mask == expected(indices, gap), (indices, gap, mask)
    report = {"layouts": len(selections), "mask_comparisons": len(selections) * 7}
    print(json.dumps(report))
    (HERE / "research-root-strip-parity.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", type=int, default=500)
    args = parser.parse_args()
    run(args.sample)
