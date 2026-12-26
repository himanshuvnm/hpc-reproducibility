"""Local provenance with explicit inputs only."""

import hashlib
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

import numpy as np

PREFIX = "hpc-reproducibility/1/"


def pairs(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f"duplicate key {k}")
        result[k] = v
    return result


def load(path, kind=None):
    data = json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=pairs)
    json.dumps(data, allow_nan=False)
    if not isinstance(data, dict) or not data:
        raise ValueError("expected a nonempty JSON object")
    if kind and data.get("schema") != PREFIX + kind:
        raise ValueError("expected a " + kind + " record")
    return data


def digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def configuration(values, defaults=None):
    """Recursively overlay dictionaries. Lists and scalar values replace defaults."""
    result = dict(defaults or {})
    for k, v in values.items():
        if isinstance(v, dict) and isinstance(result.get(k), dict):
            v = configuration(v, result[k])
        result[k] = v
    return result


def manifest(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("expected a dataset directory, not a symbolic link")
    files = {}

    def scan(folder):
        for path in sorted(folder.iterdir()):
            if path.is_symlink():
                raise ValueError("dataset contains a symbolic link")
            if path.is_dir():
                scan(path)
            elif path.is_file():
                h = hashlib.sha256()
                size = 0
                with path.open("rb") as fh:
                    for block in iter(lambda: fh.read(1024 * 1024), b""):
                        h.update(block)
                        size += len(block)
                files[path.relative_to(root).as_posix()] = dict(
                    bytes=size, sha256=h.hexdigest()
                )
            else:
                raise ValueError("unsupported file type")

    scan(root)
    if not files:
        raise ValueError("empty dataset")
    return files


def git(*args):
    try:
        return subprocess.check_output(
            ["git", *args], stderr=subprocess.DEVNULL, timeout=5, text=True
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def inventory():
    versions = {}
    for name in ("numpy", "scipy", "hpc-reproducibility", "torch"):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    status = git("status", "--porcelain")
    keys = (
        "SLURM_NTASKS",
        "SLURM_CPUS_PER_TASK",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "WORLD_SIZE",
    )
    return dict(
        os=platform.system(),
        release=platform.release(),
        arch=platform.machine(),
        python=platform.python_version(),
        packages=versions,
        launch={k: os.environ[k] for k in keys if os.environ.get(k, "").isdigit()},
        revision=git("rev-parse", "--verify", "HEAD"),
        dirty=None if status is None else bool(status),
    )


def snapshot(config=None, data=None, seed=None):
    record = dict(
        schema=PREFIX + "run",
        utc=datetime.now(timezone.utc).isoformat(),
        environment=inventory(),
        config=None,
        dataset=None,
        random_state=None,
    )
    if config:
        c = load(config, "config")
        if digest(c["values"]) != c["digest"]:
            raise ValueError("config digest mismatch")
        record["config"] = c["values"]
    if data:
        d = load(data, "manifest")
        if digest(d["files"]) != d["digest"]:
            raise ValueError("manifest digest mismatch")
        record["dataset"] = d["digest"]
    if seed:
        s = load(seed, "seed")
        restore(s)
        record["random_state"] = digest(s["state"])
    return record


def difference(left, right):
    changes, unknown, matched = [], [], []

    def walk(a, b, path):
        if a is None or b is None or (a == b == {}):
            unknown.append(path)
        elif isinstance(a, dict) and isinstance(b, dict) and (a or b):
            for k in sorted(a.keys() | b.keys()):
                walk(a.get(k), b.get(k), path + [k])
        elif digest(a) == digest(b):
            matched.append(path)
        else:
            changes.append(dict(field=path, source=a, target=b))

    for key in ("environment", "config", "dataset", "random_state"):
        walk(left[key], right[key], [key])
    return dict(
        schema=PREFIX + "diff", changes=changes, unknown=unknown, matched=matched
    )


def save_state(generator):
    if type(generator.bit_generator) is not np.random.PCG64:
        raise ValueError("only NumPy PCG64 is supported")
    return dict(
        schema=PREFIX + "seed",
        numpy=np.__version__,
        state=generator.bit_generator.state,
    )


def restore(record):
    if (
        record["schema"] != PREFIX + "seed"
        or record["state"]["bit_generator"] != "PCG64"
    ):
        raise ValueError("expected a NumPy PCG64 record")
    gen = np.random.Generator(np.random.PCG64(0))
    gen.bit_generator.state = record["state"]
    return gen
