"""Compare trusted NPY arrays and print a JSON result."""
import argparse
import json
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
    args = parser.parse_args()
    try:
        report = compare(read(args.reference), read(args.candidate),
                         atol=args.atol, rtol=args.rtol)
    except (ValueError, OSError, EOFError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    return int(not report["numerical"] or (args.require_bitwise and not report["bitwise"]))
