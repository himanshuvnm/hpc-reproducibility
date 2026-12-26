# Software toolkit

[Overview](../README.md) · [Scientific checklist](factors.md) · [Statistical design](mathematics/07.md) · [Executable demo](../examples/toolkit.py)

Install with `python -m pip install -e .` in an active Python 3.10+ environment. NumPy handles arrays and SciPy supplies the Student quantile. Run `python examples/toolkit.py` for a local example using all nine commands. It prints a path to a new offline report under the system temporary directory. Copy the directory elsewhere if you need to retain the results.

## Reusable workflow

The following blocks share one shell session in the repository root. Every command writes to standard output unless given `--output`. File output requires a new path. Use trusted inputs and review names and values before sharing. The records may contain sensitive configuration, relative filenames or generator states.

### repro-config

Merge two nonempty JSON objects. Nested objects merge recursively. Arrays and scalar values replace earlier values. This records explicit settings only. Export application defaults first when those affect your experiment.

```bash
run=$(mktemp -d)
echo '{"model":{"width":64},"batch":8}' > "$run/base.json"
echo '{"batch":16}' > "$run/override.json"
repro-config "$run/base.json" --output "$run/cfg-a.json"
repro-config "$run/override.json" --defaults "$run/base.json" --output "$run/cfg-b.json"
```

### repro-seed

Save a NumPy PCG64 state after eight float64 draws. The three preview values come from a restored copy. Use the same NumPy version when checking continuation.

```bash
repro-seed --seed 42 --draws 8 --output "$run/rng.json"
repro-seed --restore "$run/rng.json"
```

To capture a live stream, call `save_state(generator)` and `restore(record)` from `hpc_reproducibility.records`. The CLI owns a separate generator. Python's global RNG, PyTorch, device RNGs and worker states are outside its scope.

### repro-data

Inventory a stable directory, including hidden regular files. Each entry contains a relative path, byte count and SHA-256 digest. Empty directories and file permissions do not enter the comparison. Symbolic links and special files are rejected. Keep the manifest outside the dataset.

```bash
python examples/reduction.py "$run/inputs"
repro-data "$run/inputs" --output "$run/manifest.json"
repro-data "$run/inputs" --check "$run/manifest.json" --output "$run/check.json"
```

### repro-capture

Record Python, OS, architecture, selected package versions, Git revision and working tree status when available, and selected numeric scheduler and thread settings. Run inside the intended job. A single snapshot covers one process. Hardware model, accelerator placement, loaded libraries and uncommitted file contents require separate records.

```bash
for id in a b; do
  repro-capture --config "$run/cfg-$id.json" --data "$run/manifest.json" \
    --seed "$run/rng.json" --output "$run/$id.json"
done
```

The optional inputs are records produced by the preceding commands. Attaching a manifest records its digest. Verify live inputs separately with `repro-data --check`.

### repro-diff

```bash
repro-diff "$run/a.json" "$run/b.json" --output "$run/diff.json"
```

Inspect `changes`, `matched` and `unknown`. Field paths are lists of keys. Missing or null fields remain unknown. The time of capture is excluded. The example changes the declared batch size without training a model. Configuration differences suggest what to investigate and cannot determine causation.

### repro-validate

```bash
repro-validate "$run/inputs/reference.npy" "$run/inputs/candidate.npy" \
  --atol 1e-6 --rtol 0 --output "$run/arrays.json"
```

The [original array validator](validator.md) now accepts `--output`. The numerical criterion passes for this example. Adding `--require-bitwise` makes the comparison fail.

### repro-stats

```bash
printf 'pair,a,b\n1,0,-0.003\n2,0,-0.001\n3,0,0.001\n4,0,0.003\n5,0,0.005\n' > "$run/pairs.csv"
repro-stats "$run/pairs.csv" --margin 0.01 --output "$run/stats.json"
```

Use one finite outcome per condition per independent pair and unique pair IDs. The example uses constructed observations. Choose a positive margin before examining outcomes. Under the [paired model](mathematics/07.md), the complete 90% confidence interval for the mean of B minus A must lie strictly inside the margins to support equivalence. A disjoint interval is labeled outside the margin. Overlap with either boundary leaves equivalence unresolved. Fewer than two pairs is an error. Zero observed variance yields no interval or equivalence claim.

### repro-checkpoint

```bash
printf 'step,value\n9,0.8\n10,0.6\n11,0.4\n' > "$run/full.csv"
cp "$run/full.csv" "$run/resumed.csv"
repro-checkpoint "$run/full.csv" "$run/resumed.csv" --atol 0 --rtol 0 --output "$run/restart.json"
```

Export the same post-restart window from both runs. Use strictly increasing nonnegative integer steps and one finite scalar per step. Missing steps on either side fail the check. The reference sets the relative scale. The command records the first discrepancy and total mismatches. It never loads a checkpoint or verifies unobserved model state. The demo includes a separate deliberately divergent trace.

### repro-report

```bash
repro-report "$run/diff.json" "$run/check.json" "$run/arrays.json" \
  "$run/stats.json" "$run/restart.json" --note "Illustrative workflow" \
  --output "$run/report.html"
echo "$run/report.html"
```

Open the file locally. Accepted inputs are versioned run, diff, data check, validate, stats and checkpoint records. Each panel summarizes a supplied result. The user selects the records to group. The renderer does not establish that they belong to the same experiment.

## Exit codes

- 0 means the command completed, including a diff with changes or a statistical result that leaves equivalence unresolved.
- 1 means a dataset, array or restart comparison failed its required criterion. The result is still written.
- 2 means an argument or handled input error. Run `--help` for the expected arguments.

## Development

Run `python -m unittest discover -s tests -v` after installing. The integration test calls installed executables. Activate the environment so the scripts are on PATH.
