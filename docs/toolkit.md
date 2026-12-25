# Toolkit roadmap

[Overview](../README.md) · [Factors](factors.md)

Only [repro-validate](validator.md) is implemented in this preview. The other rows describe the proposed interface.

| Command | Input | Intended output |
|---|---|---|
| repro-capture | Local process and explicit context | Versioned run record with selected environment fields |
| repro-config | Model and training configuration | Normalized parameters and resolved defaults |
| repro-seed | Supported random generators | State record and restoration check |
| repro-data | Explicit dataset selection | File manifest and content verification |
| repro-diff | Two run records | Changed, unchanged and unknown factors |
| repro-validate | Two NPY arrays and tolerances | Bitwise and numerical decisions |
| repro-stats | Repeated measurements and design | Effect estimate, interval and equivalence assessment |
| repro-checkpoint | Resumed and continuous traces | First divergent step and recorded discrepancies |
| repro-report | Run records and comparison results | Offline HTML report with scope and missing evidence |

Scientific conclusions remain domain decisions. Avoid interpreting absent evidence as a match.
