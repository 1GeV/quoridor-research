"""Run with lake env python verify-lean.py from the repository root."""
import os
from pathlib import Path
import subprocess
import tempfile

sources = Path(__file__).resolve().parent / "research" / "ongoing"

with tempfile.TemporaryDirectory(prefix="quoridor-lean-") as output:
    env = os.environ.copy()
    env["LEAN_PATH"] = os.pathsep.join(filter(None, (output, env.get("LEAN_PATH"))))
    def verify(name, *options):
        subprocess.run(["lean", *options, f"{name}.lean"], cwd=sources, env=env, check=True)
        print(f"Verified {name}", flush=True)

    for name in ("03-root-certificates", "PawnWallEnvelope", "StandardQuoridorArena"):
        verify(name, "-o", str(Path(output) / f"{name}.olean"))
    for name in ("PhaseHorizon", "RootCertifiedSwitch", "RootTurnSixteen",
                 "RootShuttleLowerBound", "WallBatchSchedule"):
        verify(name)
