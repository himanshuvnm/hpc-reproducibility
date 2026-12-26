"""Compare trusted NPY arrays and print a JSON result."""

import argparse
import json
from pathlib import Path

import numpy as np

from . import compare


def read(path):
    result = np.load(path, allow_pickle=False)
    if isinstance(result, np.lib.npyio.NpzFile):
        result.close()
        raise ValueError("Use one NPY array per input")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("candidate")
    parser.add_argument("--atol", required=True, type=float)
    parser.add_argument("--rtol", required=True, type=float)
    parser.add_argument("--require-bitwise", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = compare(
            read(args.reference), read(args.candidate), atol=args.atol, rtol=args.rtol
        )
    except (ValueError, OSError, EOFError, ArithmeticError) as exc:
        parser.error(str(exc))
    report.update(
        schema="hpc-reproducibility/1/validate", require_bitwise=args.require_bitwise
    )
    text = json.dumps(report, indent=2, allow_nan=False)
    if args.output:
        try:
            with args.output.open("x", encoding="utf8") as out:
                print(text, file=out)
        except OSError as exc:
            parser.error(str(exc))
    else:
        print(text)
    return int(
        not report["numerical"] or (args.require_bitwise and not report["bitwise"])
    )
