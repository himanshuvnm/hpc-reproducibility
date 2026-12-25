"""Same 17 float32 values, two explicit summation orders."""
from pathlib import Path
import sys
import numpy as np


def totals():
    one = np.float32(1)
    increments = [np.float32(2**-24)] * 16

    def accumulate(values):
        total = np.float32(0)
        for value in values:
            total = np.float32(total + value)
        return np.array([total])

    return accumulate(increments + [one]), accumulate([one] + increments)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name, x in zip(("reference", "candidate"), totals()):
        with (folder / (name + ".npy")).open("xb") as out:
            np.save(out, x)
        print(name, float(x[0]))
