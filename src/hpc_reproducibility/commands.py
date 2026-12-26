"""Console entry points. Outputs are exclusive-create files or stdout."""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from . import records as rec
from .analysis import paired, restart
from .records import PREFIX, digest, load


def run(name, description, setup, action):
    p = argparse.ArgumentParser(prog="repro-" + name, description=description)
    setup(p.add_argument)
    p.add_argument("--output", type=Path, help="new output file, defaults to stdout")
    args = p.parse_args()
    try:
        doc = action(args)
        text = (
            doc
            if isinstance(doc, str)
            else json.dumps(doc, indent=2, sort_keys=True, allow_nan=False)
        )
        if args.output:
            with args.output.open("x", encoding="utf8") as stream:
                print(text, file=stream)
        else:
            print(text)
        return int(isinstance(doc, dict) and doc.get("ok") is False)
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        ArithmeticError,
        csv.Error,
        IndexError,
        AttributeError,
    ) as exc:
        print(f"{p.prog}: {exc}", file=sys.stderr)
        return 2


def capture():
    def setup(add):
        for k in ("config", "data", "seed"):
            add("--" + k, help="record JSON from repro-" + k)

    return run(
        "capture",
        "Record the local environment and optional inputs.",
        setup,
        lambda a: rec.snapshot(a.config, a.data, a.seed),
    )


def config():
    def setup(add):
        add("file")
        add("--defaults")

    def action(a):
        values = rec.configuration(load(a.file), load(a.defaults) if a.defaults else {})
        return dict(schema=PREFIX + "config", values=values, digest=digest(values))

    return run(
        "config", "Resolve JSON overrides over optional defaults.", setup, action
    )


def data():
    def setup(add):
        add("directory", type=Path)
        add("--check", help="compare with a previously saved manifest")

    def action(a):
        if a.output and a.output.resolve().is_relative_to(a.directory.resolve()):
            raise ValueError("write the manifest outside the input directory")
        files = rec.manifest(a.directory)
        if not a.check:
            return dict(schema=PREFIX + "manifest", files=files, digest=digest(files))
        original = load(a.check, "manifest")
        old = original["files"]
        if digest(old) != original["digest"]:
            raise ValueError("manifest digest mismatch")
        return dict(
            schema=PREFIX + "data",
            ok=files == old,
            missing=sorted(old.keys() - files.keys()),
            added=sorted(files.keys() - old.keys()),
            modified=sorted(k for k in files.keys() & old.keys() if files[k] != old[k]),
        )

    return run(
        "data",
        "Inventory or verify files in an explicit dataset directory.",
        setup,
        action,
    )


def seed():
    def setup(add):
        add("--seed", type=int)
        add("--restore")
        add("--draws", type=int, default=0, help="advance by this many float64 draws")

    def action(a):
        if (a.seed is None) == (a.restore is None) or not 0 <= a.draws <= 1000000:
            raise ValueError("choose one of --seed or --restore and 0 to 1000000 draws")
        g = (
            rec.restore(load(a.restore, "seed"))
            if a.restore
            else np.random.Generator(np.random.PCG64(a.seed))
        )
        g.random(a.draws)
        doc = rec.save_state(g)
        doc["next_three"] = rec.restore(doc).random(3).tolist()
        return doc

    return run("seed", "Save or resume a NumPy PCG64 stream.", setup, action)


def diff():
    def setup(add):
        add("source")
        add("target")

    return run(
        "diff",
        "Compare tracked fields and label missing evidence.",
        setup,
        lambda a: rec.difference(load(a.source, "run"), load(a.target, "run")),
    )


def stats():
    def setup(add):
        add("pairs")
        add("--margin", type=float, required=True)

    return run(
        "stats",
        "Paired t equivalence with a 90% interval.",
        setup,
        lambda a: paired(a.pairs, a.margin),
    )


def checkpoint():
    def setup(add):
        add("reference")
        add("resumed")
        add("--atol", required=True, type=float)
        add("--rtol", required=True, type=float)

    return run(
        "checkpoint",
        "Find the first discrepancy between scalar traces.",
        setup,
        lambda a: restart(a.reference, a.resumed, a.atol, a.rtol),
    )


def report():
    from .report import render

    def setup(add):
        add("files", nargs="+")
        add("--note", default="", help="context for this report")

    return run(
        "report",
        "Render comparison records as standalone HTML.",
        setup,
        lambda a: render([load(p) for p in a.files], a.note),
    )
