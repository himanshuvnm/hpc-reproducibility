![HPC Reproducibility. Two nearby Lorenz-63 trajectories in the x–z plane.](figures/lorenz.svg)

**[Himanshu Singh](https://himanshuvnm.github.io/)** · Python 3.10+ · NumPy and SciPy · Development preview

[Software toolkit](#software-toolkit)  ·  [20 factors](#scientific-foundations)  ·  [Mathematical criteria](#mathematical-foundations)  ·  [Experiments](#experiments)  ·  [Lorenz–63 animation](figures/lorenz-63.mp4)

A training run can use the same seed and still produce different weights. A simulation can follow a different trajectory and still support the same conclusion. **What must agree for your result to count as reproduced?**

## Software toolkit

[Validate two arrays](docs/validator.md) · [Python source](src/hpc_reproducibility/__init__.py) · [Tests](tests/) · [Command guide](docs/toolkit.md)

![Two float32 sums differ by 9.54e-7. They pass the absolute tolerance of 1e-6 but differ bitwise.](figures/reduction.svg)

### Try the comparison

Add one large term and sixteen small terms in two orders. Both runs consume the same numbers. Only the order of addition changes.

From the repository root on macOS or Linux, use Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

run=$(mktemp -d)
python examples/reduction.py "$run"
repro-validate "$run/reference.npy" "$run/candidate.npy" --atol 1e-6 --rtol 0
```

**Try a stricter decision.** Append `--require-bitwise` to the last command. The same arrays now produce exit code 1. The numerical check still passes. [Why order matters](docs/validator.md#why-order-matters)

### Command directory

Run all nine commands locally after installation. The [demonstration](examples/toolkit.py) combines computed sums with illustrative paired losses and a synthetic restart failure at step 10. It prints the path to an offline HTML report.

```bash
python examples/toolkit.py
```

| Command | Purpose | Source |
|---|---|---|
| [`repro-capture`](docs/toolkit.md#repro-capture) | Record a local environment and attach run inputs. | [`records.py`](src/hpc_reproducibility/records.py) |
| [`repro-config`](docs/toolkit.md#repro-config) | Merge explicit JSON defaults and overrides. | [`records.py`](src/hpc_reproducibility/records.py) |
| [`repro-seed`](docs/toolkit.md#repro-seed) | Save and restore a NumPy PCG64 stream. | [`records.py`](src/hpc_reproducibility/records.py) |
| [`repro-data`](docs/toolkit.md#repro-data) | Inventory files and verify dataset contents. | [`records.py`](src/hpc_reproducibility/records.py) |
| [`repro-diff`](docs/toolkit.md#repro-diff) | Identify changed, matching and unknown run fields. | [`records.py`](src/hpc_reproducibility/records.py) |
| [`repro-validate`](docs/toolkit.md#repro-validate) | Compare array bytes and numerical values. | [`__init__.py`](src/hpc_reproducibility/__init__.py) |
| [`repro-stats`](docs/toolkit.md#repro-stats) | Assess mean equivalence using paired outcomes. | [`analysis.py`](src/hpc_reproducibility/analysis.py) |
| [`repro-checkpoint`](docs/toolkit.md#repro-checkpoint) | Find the first discrepancy between scalar restart traces. | [`analysis.py`](src/hpc_reproducibility/analysis.py) |
| [`repro-report`](docs/toolkit.md#repro-report) | Render selected results as an offline HTML report. | [`report.py`](src/hpc_reproducibility/report.py) |

## Scientific foundations

A run record should explain what was held fixed, what changed and what remains unknown. The [20-chapter handbook](docs/factors.md) pairs each factor with a practical check. Start with [summation order](docs/foundations/14.md), [checkpoint replay](docs/foundations/17.md) or [statistical equivalence](docs/foundations/19.md).

| Area | What to record |
|---|---|
| [01–04 · Computational provenance](docs/factors.md#computational-provenance) | Code revision, dependencies, hardware, system and compiler |
| [05–08 · Data and model](docs/factors.md#data-and-model) | Dataset, transforms, splits and ordering, initialization |
| [09–12 · Training and arithmetic](docs/factors.md#training-and-arithmetic) | Random states, batching, optimization, precision |
| [13–16 · Distributed execution](docs/factors.md#distributed-execution) | Kernel determinism, reductions, placement, scheduler settings |
| [17–20 · Scientific verification](docs/factors.md#scientific-verification) | Restarts, metrics, uncertainty, experiment records |

## Mathematical foundations

Choose the criterion before comparing runs. A single pair of outputs can answer the first two questions. The last two require an experimental design and a scientific decision rule.

| Criterion | Question |
|---|---|
| Bitwise | Do the arrays have the same shape, dtype and element bytes in logical order? |
| Numerical | Does every value meet its prescribed absolute and relative tolerance? |
| Statistical | Does the uncertainty interval for a chosen effect lie within a justified equivalence margin? |
| Scientific | Does the evidence support the same predefined scientific conclusion? |

[All eight mathematical chapters](docs/criteria.md#eight-mathematical-chapters) · [Rounding](docs/mathematics/03.md) · [Variance](docs/mathematics/06.md) · [Equivalence tests](docs/mathematics/07.md) · [Trajectory sensitivity](docs/mathematics/08.md)

[![Illustrative paired loss differences with identical means. Only the narrower interval fits within the equivalence margin.](figures/paired-equivalence.svg)](docs/mathematics/07.md)

*Paired comparisons.* Each example uses five illustrative pairs with a mean loss difference of 0.001. Only the narrower 90% confidence interval lies entirely within ±0.01. [Inspect the example and its assumptions](docs/mathematics/07.md).

## Experiments

### Lorenz–63 — Sensitivity to initial conditions

How long can two nearly identical initial states produce
indistinguishable trajectories?

Both runs evolve under identical Lorenz–63 equations, parameters
and numerical integration schemes. Only the initial x-coordinate
differs by one millionth.

[![Lorenz–63 trajectory separation](figures/lorenz-preview.png)](figures/lorenz-63.mp4)

**[View animation](figures/lorenz-63.mp4)** ·
[Experimental methodology](examples/lorenz-63.md) ·
[Python implementation](examples/lorenz_video.py) ·
[Mathematical foundations](docs/mathematics/08.md)

*47 seconds · Full HD · Fourth-order Runge–Kutta integration*

| Quantity | Run A | Run B |
|---|---:|---:|
| Initial state | (1, 1, 1) | (1.000001, 1, 1) |
| Time step | 0.01 | 0.01 |
| Integration steps | 6,500 | 6,500 |

The Euclidean distance between the two states first exceeds one
unit at model time 24.56 and reaches approximately 33.61 units
at model time 30.

The experiment illustrates the distinction between computational
repeatability and sensitivity to initial conditions. Establishing
equivalence of long-term statistics requires a separate analysis.

### Further experiments

| Experiment | Scientific question | Status |
|---|---|---|
| [Summation order](examples/reduction.py) | How does floating-point reduction order affect numerical agreement? | Available |
| Training variability | How sensitive are learned models to random initialization? | Planned |
| Checkpoint restart | Can resumed training reproduce an uninterrupted run? | Planned |

[Figure methods](docs/criteria.md#figure-methods) · [HPC Portability](https://github.com/himanshuvnm/hpc-portability) · [HPC for Scientific AI](https://github.com/himanshuvnm/hpc-for-scientific-ai)
