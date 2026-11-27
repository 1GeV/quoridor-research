"""Transfer six further one-wall reference policies to the d5 frontier."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "165-verify-d5-c6-wall-transfer.py"))
PORTFOLIO = PRIOR["TRANSFER"]
CELL, REPLAY, ACTIONS, load = (
    PORTFOLIO[key] for key in ("CELL", "REPLAY", "ACTIONS", "load")
)
OUTPUT = HERE / "166-d5-more-reference-walls-check.json"
REFERENCE_WALLS = ("Hb3", "Hb4", "Hc5", "Hc7", "Vb3", "Vd5")


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUT"].name)
    prefix = prior["prefix"]
    root = REPLAY(prefix)
    assert root[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    first_actions = ACTIONS(root)
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    eligible = {tuple(pair.split("/")) for pair in prior["remaining_pairs"]}
    proved, references = {}, {}
    counts = Counter()
    for wall in REFERENCE_WALLS:
        menu = None if generate else saved["reference_policies"][wall]
        references[wall], additions = PORTFOLIO["prove_on_reference"](
            wall, first_actions, root[1], eligible, counts, menu)
        proved.update(additions)
        eligible -= {tuple(key.split("/")) for key in additions}
    residual = {"/".join(pair) for pair in eligible}
    first_wall_obligations = Counter(wall for pair in eligible for wall in pair)
    result = {"prefix": prefix, "reference_policies": references, "new_pairs": proved,
              "remaining_pairs": sorted(residual),
              "total_covered_pairs": prior["total_covered_pairs"] + len(proved),
              "counts": dict(counts)}
    assert len(residual) + result["total_covered_pairs"] == 3890
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Additional wins", len(proved), "covered", result["total_covered_pairs"],
          "remaining", len(residual))
    print("By reference", Counter(value["reference_wall"] for value in proved.values()))
    print("Worst deadline", max(value["deadline"] for value in proved.values()))
    print("Open by initial wall", len(first_wall_obligations), sorted(first_wall_obligations.items(),
                                                                    key=lambda row: (-row[1], row[0]))[:20])


if __name__ == "__main__":
    main()
