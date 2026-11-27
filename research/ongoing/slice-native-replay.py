"""Normalize family entry states, then independently replay a unilateral proof."""
import argparse
import json
import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "slice-verify-streamed-pawn.py"))
COMPILER = Path(os.environ.get("WINDIR", "Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
EXE = HERE / "SliceStreamReplay.exe"
SOURCE = HERE / "SliceStreamReplay.cs"


def build():
    if not EXE.exists() or EXE.stat().st_mtime_ns < SOURCE.stat().st_mtime_ns:
        compiled = EXE.with_suffix(".building.exe")
        subprocess.run([str(COMPILER), "/nologo", "/optimize+", f"/out:{compiled}", str(SOURCE)],
                       check=True, cwd=HERE)
        compiled.replace(EXE)


def normalize(data):
    cell, actions, index, label = (RULES[k] for k in ("CELL", "ACTIONS", "INDEX", "ID"))
    proof = data["certificate"]
    assert "stocks" not in proof and proof.get("partitioned") is True
    winner = "AB".index(proof["winner"])
    owner = "AB".index(proof["wallOwner"])
    stock = proof["rootStock"]
    actual = cell("e1"), cell("e9"), 0, (10, 10), ()
    for action in data["history"]:
        actual = dict(actions(actual, RULES["CHECK"]["identity"]))[action]
    a, b, side, reserves, base = actual
    assert list(reserves) == data["actualStock"]
    assert stock <= reserves[owner]
    def name(point):
        return chr(96 + point[0]) + str(point[1])
    assert data["position"] == [name(a), name(b), "AB"[side]]
    family = data.get("family")
    if family is not None:
        assert winner == 0 and owner == 1
        if family == "V(b,5)-c4-reference":
            seeds, history, pairs = RULES["reference_family"](base, (0, stock))
        else:
            assert family == "V(b,5)-c7-h4"
            seeds, history, pairs = RULES["reference_vb5_h4_family"](base, (0, stock), data)
        assert len(seeds) == data["seedCount"]
        scope = {"family_entry_history": history, "starting_positions": len(seeds), "reply_pairs": pairs}
        if family == "V(b,5)-c7-h4":
            scope["seed_walls"] = data["seedWalls"]
    else:
        seeds = [(tuple(stock if p == owner else 0 for p in range(2)), (), index(actual))]
        scope = {"root_position": data["position"], "real_stock": list(reserves)}
    scope.update(winner=proof["winner"], certified_stock=[stock if s == owner else 0 for s in range(2)])
    lines = [(winner, owner, stock, int(family is None)),
             (proof["rows"], proof["groups"], proof["terminalEdges"]),
             tuple(sorted(map(label, base))), (len(seeds),)]
    lines += [(sum(allocation), position, *extra) for allocation, extra, position in seeds]
    return scope, "\n".join(" ".join(map(str, line)) for line in lines) + "\n"


def verify(certificate, summary):
    data, = json.loads(summary.read_text("utf-8-sig"))
    scope, plan = normalize(data)
    build()
    with tempfile.TemporaryDirectory(prefix=".native-replay-plan-", dir=HERE) as folder:
        path = Path(folder) / "plan.txt"
        path.write_text(plan, "utf-8")
        run = subprocess.run([str(EXE), str(path), str(certificate)], check=True, text=True,
                             stdout=subprocess.PIPE, cwd=HERE)
    return {**scope, **json.loads(run.stdout)}


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--certificate", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.certificate.resolve(), args.summary.resolve())
    output = args.summary.with_name(args.summary.stem + "-native-verification.json")
    output.write_text(json.dumps(result, indent=2) + "\n", "utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
