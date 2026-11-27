"""Compare separate and merged searches at a real Quoridor proof frontier."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from statistics import median
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter

HERE = Path(__file__).resolve().parent
CHECKER = run_path(str(HERE / "frontier-verify.py"))
ACTIONS = CHECKER["actions"]
CANONICAL = CHECKER["canonical"]
REPLAY = CHECKER["replay"]
VERIFY = CHECKER["verify"]
SEARCH_ARGS = ["13", "5000", "16000", "race", "finish"]


def direct_actions(state):
    return ACTIONS(state, lambda *parts: parts)


def group_entries(root_case):
    def square(cell):
        return f"{chr(96 + cell[0])}{cell[1]}"

    starts = tuple(root_case["initial"])
    state = (5, 1), (5, 9), 0, starts, ()
    for action in root_case["history"]:
        state = dict(direct_actions(state))[action]
    assert state[:4] == ((4, 8), (8, 4), 0, (5, 6))
    exact = set()
    groups = {}
    terminals = 0
    for a_label, a_reply in direct_actions(state):
        if isinstance(a_reply, str):
            terminals += 1
            continue
        for b_label, position in direct_actions(a_reply):
            if isinstance(position, str):
                terminals += 1
                continue
            exact.add(position)
            key = CANONICAL(*position)
            a, b, turn, stocks, _ = position
            record = {
                "name": f"{a_label}/{b_label}",
                "initial": root_case["initial"],
                "history": [*root_case["history"], a_label, b_label],
                "position": [square(a), square(b), "AB"[turn]],
                "reserves": list(stocks),
            }
            groups.setdefault(key, []).append(record)
    return exact, groups, terminals


def solve(directory, name, roots):
    input_path = directory / f"{name}-cases.json"
    output_path = directory / f"{name}-output.json"
    input_path.write_text(json.dumps(roots), encoding="utf-8")
    start = perf_counter()
    proc = run(
        ["node", "--max-old-space-size=256", str(HERE / "frontier-solve.mjs"),
         str(input_path), str(output_path), *SEARCH_ARGS],
        cwd=HERE, capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr or proc.stdout)
    elapsed = perf_counter() - start
    outputs = json.loads(output_path.read_text(encoding="utf-8"))["results"]
    assert [result["name"] for result in outputs] == [entry["name"] for entry in roots]
    return elapsed, {entry["name"]: entry for entry in outputs}


def verified_metrics(sample, results, merged, checker):
    # Give both measurements fresh Python verifier caches.
    replay, verify = checker["replay"], checker["verify"]
    start = perf_counter()
    diagnosis = {}
    totals = Counter()
    for key, entries in sample:
        solved = entries[:1] if merged else entries
        certified = {}
        for entry in solved:
            name = entry["name"]
            raw = results[name]
            proof = verify(raw)
            certified[name] = (proof["outcome"], proof.get("half_turn_bound"),
                               tuple(sorted(
                                   (side, info["ruledOutThrough"], info["capped"])
                                   for side, info in raw["attempts"].items())))
            totals["visits"] += sum(info["visits"] for info in raw["attempts"].values())
            totals["proof_edges"] += proof.get("checked_edges", 0)
            totals["proofs"] += proof["outcome"] in ("A", "B")
        for entry in entries:
            if merged:
                assert replay(entry) == key
            diagnosis[entry["name"]] = certified[solved[0 if merged else entries.index(entry)]["name"]]
    return perf_counter() - start, dict(totals), diagnosis


def verify_shared_certificate(cases, directory):
    control, = (case for case in cases if case["name"] == "Va8")
    parent = control["history"][:-1]
    histories = [parent + suffix for suffix in (["Va8", "c8", "Vb1"], ["Vb1", "c8", "Va8"])]
    records = [
        {"name": "/".join(history[-3:]), "initial": control["initial"], "history": history,
         "position": ["c8", "h4", "A"], "reserves": [5, 5]}
        for history in histories
    ]
    _, results = solve(directory, "control", records[:1])
    certificate = results[records[0]["name"]]
    verifications = [
        VERIFY({**certificate, **record})
        for record in records
    ]
    assert all(check["outcome"] == "A" and check["half_turn_bound"] == 1
               for check in verifications)
    return verifications


def main():
    cases = json.loads((HERE / "frontier-roof-six-cases.json").read_text(encoding="utf-8-sig"))
    root_case, = (case for case in cases if case["name"] == "Vc7")
    exact, groups, terminals = group_entries(root_case)
    # Select a fixed hash bucket of whole canonical groups. Keep the
    # different histories and singleton groups in the selected bucket.
    sample = [(key, entries) for key, entries in groups.items()
              if sha256(repr(key).encode("ascii")).digest()[0] == 0]
    assert sample and any(len(entries) > 1 for _, entries in sample)
    modes = {
        "separate": [entry for _, entries in sample for entry in entries],
        "merged": [entries[0] for _, entries in sample],
    }
    diagnostics = {}
    metrics = {mode: [] for mode in modes}
    with TemporaryDirectory(prefix=".frontier-census-", dir=HERE) as temp:
        directory = Path(temp)
        for order in (("separate", "merged"), ("merged", "separate"), ("separate", "merged")):
            for mode in order:
                solve_time, results = solve(directory, mode, modes[mode])
                checker = run_path(str(HERE / "frontier-verify.py"))
                check_time, totals, labels = verified_metrics(sample, results, mode == "merged", checker)
                if mode in diagnostics:
                    assert diagnostics[mode] == labels
                diagnostics[mode] = labels
                metrics[mode].append({"solve_seconds": solve_time, "verify_seconds": check_time, **totals})
        control = verify_shared_certificate(cases, directory)
    assert diagnostics["separate"] == diagnostics["merged"], "Merged results differ from separate searches."
    summary = {
        "branch": "d8, Vc7",
        "verified_shared_win_control": control,
        "frontier_plies": 2,
        "search_cap": {"plies": 13, "nodes_per_side": 5000, "layouts_per_side": 16000},
        "census": {"nonterminal_histories": sum(map(len, groups.values())),
                   "exact_positions": len(exact), "reflection_classes": len(groups),
                   "terminal_histories": terminals,
                   "class_sizes": dict(Counter(map(len, groups.values())))},
        "benchmark": {"sample_histories": len(modes["separate"]),
                      "sample_positions": len(modes["merged"]),
                      "outcomes_by_history": dict(Counter(labels[0] for labels in diagnostics["separate"].values())),
                      "trials": metrics,
                      "medians": {
                          mode: {field: median(trial[field] for trial in trials)
                                 for field in ("solve_seconds", "verify_seconds")}
                          for mode, trials in metrics.items()},
                      "sample_history_labels": diagnostics["separate"]},
    }
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))

