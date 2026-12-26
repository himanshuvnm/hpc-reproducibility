"""Paired equivalence and restart trace comparisons."""

import csv
import math

import numpy as np

from .records import PREFIX


def table(path, header):
    with open(path, encoding="utf8", newline="") as fh:
        reader = csv.reader(fh, strict=True)
        if next(reader, None) != header:
            raise ValueError("required header " + ",".join(header))
        result = {}
        for row in reader:
            if len(row) != len(header):
                raise ValueError("wrong column count")
            key = row[0].strip()
            if not key or key in result:
                raise ValueError("empty or repeated identifier")
            values = list(map(float, row[1:]))
            if not all(map(math.isfinite, values)):
                raise ValueError("nonfinite observation")
            result[key] = values
    if not result:
        raise ValueError("empty CSV")
    return result


def paired(path, margin):
    from scipy.stats import t

    if not math.isfinite(margin) or margin <= 0:
        raise ValueError("positive finite margin required")
    pairs = table(path, ["pair", "a", "b"])
    n = len(pairs)
    if n < 2:
        raise ValueError("at least two pairs required")
    with np.errstate(all="raise"):
        a, b = np.asarray(list(pairs.values())).T
        delta = b - a
        m = float(delta.mean())
        sd = float(delta.std(ddof=1))
    result = dict(
        schema=PREFIX + "stats",
        pairs=n,
        mean_b_minus_a=m,
        sd=sd,
        margin=margin,
        ci90=None,
        decision="undefined_zero_variance",
    )
    if np.all(delta == delta[0]) or not sd:
        result["sd"] = 0.0
        return result
    half = float(t.ppf(0.95, n - 1)) * sd / math.sqrt(n)
    lo, hi = m - half, m + half
    if not lo < hi:
        raise ValueError("rescale the data before interval calculation")
    decision = "inconclusive"
    if -margin < lo and hi < margin:
        decision = "equivalent"
    elif lo >= margin or hi <= -margin:
        decision = "outside_margin"
    result.update(ci90=[lo, hi], decision=decision)
    return result


def trace(path):
    values = table(path, ["step", "value"])
    result = {}
    for key, (v,) in values.items():
        step = int(key)
        if step < 0 or (result and step <= next(reversed(result))):
            raise ValueError("steps must be nonnegative and strictly increasing")
        result[step] = v
    return result


def restart(reference, resumed, atol, rtol):
    if not all(math.isfinite(x) and x >= 0 for x in (atol, rtol)):
        raise ValueError("use finite nonnegative tolerances")
    a, b = trace(reference), trace(resumed)
    first = None
    mismatches = 0
    for step in sorted(a.keys() | b.keys()):
        x, y = a.get(step), b.get(step)
        if x is None or y is None:
            reason = "missing_step"
        else:
            error = abs(y - x)
            bound = atol + rtol * abs(x)
            if not math.isfinite(error) or not math.isfinite(bound):
                raise ValueError("rescale the trace")
            if error <= bound:
                continue
            reason = "tolerance"
        mismatches += 1
        if first is None:
            first = dict(step=step, reference=x, resumed=y, reason=reason)
    return dict(
        schema=PREFIX + "checkpoint",
        reference_steps=len(a),
        resumed_steps=len(b),
        atol=atol,
        rtol=rtol,
        first_difference=first,
        mismatches=mismatches,
        ok=first is None,
    )
