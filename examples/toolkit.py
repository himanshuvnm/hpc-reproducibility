"""Offline demonstration. Outputs stay in a new directory outside the checkout."""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from reduction import totals


def run(*args, output, expected=0):
    completed = subprocess.run([*args, "--output", output], check=False)
    if completed.returncode != expected:
        raise RuntimeError(
            f"{args[0]} returned {completed.returncode}, expected {expected}"
        )


def demo(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)

    def emit(name, *args, expected=0):
        path = folder / (name + ".json")
        run(*args, output=path, expected=expected)
        return path

    inputs = folder / "inputs"
    inputs.mkdir()
    for key, value in zip(("reference", "candidate"), totals()):
        np.save(inputs / (key + ".npy"), value)
    manifest = emit("manifest", "repro-data", inputs)
    verified = emit("verified", "repro-data", inputs, "--check", manifest)
    state = emit("state", "repro-seed", "--seed", "42", "--draws", "8")
    replay = emit("replay", "repro-seed", "--restore", state)
    if json.loads(state.read_text()) != json.loads(replay.read_text()):
        raise RuntimeError("stream continuation differs")
    runs = []
    for name, order in [("a", "small-first"), ("b", "large-first")]:
        raw = folder / (name + "-settings.json")
        raw.write_text(json.dumps(dict(order=order, precision="float32")))
        cfg = emit(name + "-config", "repro-config", raw)
        runs.append(
            emit(
                name,
                "repro-capture",
                "--config",
                cfg,
                "--data",
                manifest,
                "--seed",
                state,
            )
        )
    diff = emit("changes", "repro-diff", *runs)
    validation = emit(
        "arrays",
        "repro-validate",
        inputs / "reference.npy",
        inputs / "candidate.npy",
        "--atol",
        "1e-6",
        "--rtol",
        "0",
    )
    pairs = folder / "synthetic.csv"
    pairs.write_text("pair,a,b\n1,1,.997\n2,1,.999\n3,1,1.001\n4,1,1.003\n5,1,1.005\n")
    stats = emit("paired", "repro-stats", pairs, "--margin", ".01")
    baseline = folder / "continuous.csv"
    resumed = folder / "resumed.csv"
    baseline.write_text("step,value\n9,0.8\n10,0.6\n11,0.4\n")
    resumed.write_text("step,value\n9,0.8\n10,0.7\n11,0.4\n")
    mismatch = emit(
        "restart",
        "repro-checkpoint",
        baseline,
        resumed,
        "--atol",
        "1e-6",
        "--rtol",
        "0",
        expected=1,
    )
    if json.loads(mismatch.read_text())["first_difference"]["step"] != 10:
        raise RuntimeError("incorrect first divergence")
    output = folder / "report.html"
    run(
        "repro-report",
        diff,
        verified,
        validation,
        stats,
        mismatch,
        "--note",
        "Demonstration with computed float32 sums, illustrative paired losses and synthetic restart traces. The mismatch at step 10 is intentional.",
        output=output,
    )
    return output


if __name__ == "__main__":
    print(demo(Path(tempfile.mkdtemp()) / "comparison"))
