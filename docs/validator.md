# Comparing two arrays

[Overview](../README.md) · [Implementation](../src/hpc_reproducibility/__init__.py) · [Tests](../tests/test_validate.py)

Use two trusted, finite, real float16, float32 or float64 NPY arrays. Align coordinates, units, masks and ordering first. The validator rejects empty arrays and unequal shapes. Both arrays, byte strings and float64 workspaces must fit in memory.

```bash
repro-validate reference.npy candidate.npy --atol 1e-6 --rtol 0
```

The JSON result reports array shapes and types, element-byte agreement, numerical agreement, maximum absolute error and mismatch count. Exit 0 means the required checks passed. Exit 1 means a comparison failed. Exit 2 indicates a handled input or argument error. Add `--require-bitwise` to require both tests.

## Why order matters

The example adds 1 and sixteen copies of 2⁻²⁴. At 1, the gap to the next larger float32 number is 2⁻²³. Adding half that gap to 1 rounds back to 1 under round-to-nearest, ties-to-even. Each small increment is lost when the large term comes first.

Adding the small terms together first gives 2⁻²⁰. Adding 1 then yields 1.0000009536743164. The difference of 2⁻²⁰ falls below the illustrative tolerance of 10⁻⁶ and exceeds 10⁻⁷. This is a serial demonstration of order dependence. It does not measure any distributed backend.

## Python

```python
from hpc_reproducibility import compare
report = compare([1.0], [1.0000005], atol=1e-6, rtol=0)
assert report["numerical"] and not report["bitwise"]
```

Run `python -m unittest discover -s tests -v` from the installed checkout.
