# Twenty factors in a reproducible HPC run

[Overview](../README.md) · [Criteria](criteria.md)

Use this checklist before submission and at restart. Mark missing evidence as unknown. Keep credentials, raw environment dumps and identifying paths out of shared records.

## Computational provenance

| Factor | Record | Verify |
|---|---|---|
| 01 · Source | Commit, submodules, local changes | A clean checkout plus the saved patch reproduces the source tree. |
| 02 · Dependencies | Resolved package builds and container digest | Compare imported versions and loaded libraries inside the job. |
| 03 · Hardware | CPU model, accelerator family, memory and interconnect | Compare the resources visible to each process with the allocation. |
| 04 · Build environment | OS, drivers, compiler flags and math libraries | Check the linked BLAS and compiler options on both systems. |

## Data and model

| Factor | Record | Verify |
|---|---|---|
| 05 · Dataset | Version, file sizes and content digests | Check the manifest before preprocessing. |
| 06 · Preprocessing | Units, masks, transforms and fitted statistics | Compare a fixed transformed sample and confirm training-only fitting. |
| 07 · Splits and order | Sample IDs, split rules, sampler, worker count and epoch | Check for overlap and compare the first batch on each rank. |
| 08 · Initialization | Architecture, hyperparameters, trainable flags and initial tensors | Compare parameter names, shapes and initial values. |

## Training and arithmetic

| Factor | Record | Verify |
|---|---|---|
| 09 · Randomness | Seeds and generator states by library, device, rank and worker | Restore in isolation and compare the next draws. |
| 10 · Batch | Per-replica batch, replica count, accumulation and last-batch policy | Count samples contributing to each optimizer step. |
| 11 · Optimization | Optimizer buffers, clipping, schedule and update count | Check the learning rate and parameter update on a fixed batch. |
| 12 · Precision | Storage, accumulation and reduction dtypes, autocast and loss scaler | Check representative intermediate dtypes and skipped updates. |

## Distributed execution

| Factor | Record | Verify |
|---|---|---|
| 13 · Determinism | Kernel flags, algorithm selection and fallback policy | Repeat a fixed input and identify operations that vary. |
| 14 · Communication | Backend, group membership, collective and reduction order if known | Compare a small reduction with a higher-precision baseline. |
| 15 · Placement | Node count, parallel decomposition, rank mapping and CPU affinity | Check rank-to-device assignments inside the job. |
| 16 · Scheduler | Launch command, requested resources and selected nonsecret settings | Compare requested resources with the allocation actually received. |

## Scientific verification

| Factor | Record | Verify |
|---|---|---|
| 17 · Restart | Model, optimizer, scaler, random states and data cursor | Compare the next batch, loss and update with uninterrupted execution. |
| 18 · Evaluation | Metric formula, weights, masks, units and aggregation order | Recompute a hand-checkable case. |
| 19 · Uncertainty | Independent units, pairing, repetitions and equivalence margins | Report intervals and retain failed runs in the record. |
| 20 · Provenance | Run ID, parent checkpoint, commands, configuration and output manifest | Trace a reported value back to its exact inputs and calculation. |
