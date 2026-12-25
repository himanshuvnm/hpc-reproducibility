"""Array comparison for repeat computational experiments."""
import numpy as np


def compare(reference, candidate, *, atol, rtol):
    """Use reference magnitudes for relative error. Compare bytes in C index order."""
    a, b = map(np.asarray, (reference, candidate))
    if a.shape != b.shape or not a.size:
        raise ValueError("Provide equal, nonempty shapes")
    if any(x.dtype.kind != "f" or x.itemsize not in (2, 4, 8) for x in (a, b)):
        raise ValueError("Use real float16, float32 or float64 arrays")
    if not all(np.isfinite(x).all() for x in (a, b)):
        raise ValueError("NaN or infinity in input")
    atol, rtol = float(atol), float(rtol)
    if not all(np.isfinite(t) and t >= 0 for t in (atol, rtol)):
        raise ValueError("Use finite nonnegative tolerances")
    bits = a.dtype == b.dtype and a.tobytes(order="C") == b.tobytes(order="C")
    with np.errstate(over="raise", invalid="raise", under="raise"):
        ref = a.astype(np.float64)
        error = np.abs(b.astype(np.float64) - ref)
        failed = error > atol + rtol * np.abs(ref)
    return dict(shape=list(a.shape), reference_dtype=a.dtype.str, candidate_dtype=b.dtype.str,
                bitwise=bits, numerical=not bool(failed.any()), atol=atol, rtol=rtol,
                max_abs=float(error.max()), mismatches=int(failed.sum()))
