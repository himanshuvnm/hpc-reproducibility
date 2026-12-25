# Twenty factors in a reproducible HPC run

[Overview](../README.md) · [Criteria](criteria.md)

Select a factor to open its chapter. Use this checklist before submission and at restart. Mark missing evidence as unknown. Keep credentials, raw environment dumps and identifying paths out of shared records.

## Computational provenance

| Factor | Record | Verify |
|---|---|---|
| [01 · Source](foundations/01.md) | Commit, submodules, local changes | A clean checkout plus the saved patch reproduces the source tree. |
| [02 · Dependencies](foundations/02.md) | Resolved package builds and container digest | Compare imported versions and loaded libraries inside the job. |
| [03 · Hardware](foundations/03.md) | CPU model, accelerator family, memory and interconnect | Compare the resources visible to each process with the allocation. |
| [04 · Build environment](foundations/04.md) | OS, drivers, compiler flags and math libraries | Check the linked BLAS and compiler options on both systems. |

## Data and model

| Factor | Record | Verify |
|---|---|---|
| [05 · Dataset](foundations/05.md) | Version, file sizes and content digests | Check the manifest before preprocessing. |
| [06 · Preprocessing](foundations/06.md) | Units, masks, transforms and fitted statistics | Compare a fixed transformed sample and confirm training-only fitting. |
| [07 · Splits and order](foundations/07.md) | Sample IDs, split rules, sampler, worker count and epoch | Check for overlap and compare the first batch on each rank. |
| [08 · Initialization](foundations/08.md) | Architecture, hyperparameters, trainable flags and initial tensors | Compare parameter names, shapes and initial values. |

## Training and arithmetic

| Factor | Record | Verify |
|---|---|---|
| [09 · Randomness](foundations/09.md) | Seeds and generator states by library, device, rank and worker | Restore in isolation and compare the next draws. |
| [10 · Batch](foundations/10.md) | Per-replica batch, replica count, accumulation and last-batch policy | Count samples contributing to each optimizer step. |
| [11 · Optimization](foundations/11.md) | Optimizer buffers, clipping, schedule and update count | Check the learning rate and parameter update on a fixed batch. |
| [12 · Precision](foundations/12.md) | Storage, accumulation and reduction dtypes, autocast and loss scaler | Check representative intermediate dtypes and skipped updates. |

## Distributed execution

| Factor | Record | Verify |
|---|---|---|
| [13 · Determinism](foundations/13.md) | Kernel flags, algorithm selection and fallback policy | Repeat a fixed input and identify operations that vary. |
| [14 · Communication](foundations/14.md) | Backend, group membership, collective and reduction order if known | Compare a small reduction with a higher-precision baseline. |
| [15 · Placement](foundations/15.md) | Node count, parallel decomposition, rank mapping and CPU affinity | Check rank-to-device assignments inside the job. |
| [16 · Scheduler](foundations/16.md) | Launch command, requested resources and selected nonsecret settings | Compare requested resources with the allocation actually received. |

## Scientific verification

| Factor | Record | Verify |
|---|---|---|
| [17 · Restart](foundations/17.md) | Model, optimizer, scaler, random states and data cursor | Compare the next batch, loss and update with uninterrupted execution. |
| [18 · Evaluation](foundations/18.md) | Metric formula, weights, masks, units and aggregation order | Recompute a hand-checkable case. |
| [19 · Uncertainty](foundations/19.md) | Independent units, pairing, repetitions and equivalence margins | Report intervals and retain failed runs in the record. |
| [20 · Provenance](foundations/20.md) | Run ID, parent checkpoint, commands, configuration and output manifest | Trace a reported value back to its exact inputs and calculation. |
