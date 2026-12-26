"""Render only selected fields. No scripts, external resources or raw config dumps."""

from html import escape

from .records import PREFIX


def number(x):
    return f"{x:.6g}"


def result(value):
    if type(value) is not bool:
        raise ValueError("expected a Boolean comparison result")
    return "Pass" if value else "Fail"


def section(d):
    kind = d["schema"].removeprefix(PREFIX)
    if d["schema"] != PREFIX + kind:
        raise ValueError("unknown record schema")
    if kind == "validate":
        return "Array comparison", [
            ("Bitwise identity", result(d["bitwise"])),
            ("Numerical agreement", result(d["numerical"])),
            ("Required criterion", "Both" if d["require_bitwise"] else "Numerical"),
            ("Maximum absolute error", number(d["max_abs"])),
            (
                "Absolute / relative tolerance",
                f"{number(d['atol'])} / {number(d['rtol'])}",
            ),
            ("Outside tolerance", d["mismatches"]),
        ]
    if kind == "run":
        e = d["environment"]
        return "Run environment", [
            ("System", f"{e['os']} · {e['arch']}"),
            ("Python", e["python"]),
            ("Source revision", e["revision"] or "Unknown"),
            ("Working tree changed", e["dirty"]),
            (
                "Records supplied",
                ", ".join(
                    k for k in ("config", "dataset", "random_state") if d[k] is not None
                )
                or "None",
            ),
        ]
    if kind == "diff":
        paths = [" / ".join(c["field"]) for c in d["changes"]]
        return "Run differences", [
            ("Changed fields", ", ".join(paths) or "None observed"),
            ("Matched fields", len(d["matched"])),
            ("Unknown fields", len(d["unknown"])),
        ]
    if kind == "data":
        return "Dataset identity", [("Manifest check", result(d["ok"]))] + [
            (k.title(), len(d[k])) for k in ("added", "missing", "modified")
        ]
    if kind == "stats":
        bounds = d["ci90"]
        labels = {
            "equivalent": "Mean equivalence supported",
            "inconclusive": "Inconclusive",
            "outside_margin": "Outside margin",
            "undefined_zero_variance": "Undefined · zero sample variance",
        }
        return "Paired observations", [
            ("Pairs", d["pairs"]),
            ("Mean difference (B − A)", number(d["mean_b_minus_a"])),
            (
                "90% confidence interval",
                " to ".join(map(number, bounds)) if bounds else "Undefined",
            ),
            ("Equivalence margin", "±" + number(d["margin"])),
            ("Decision", labels[d["decision"]]),
        ]
    if kind == "checkpoint":
        f = d["first_difference"]
        return "Restart trace", [
            ("Scalar agreement", result(d["ok"])),
            ("Unmatched steps", d["mismatches"]),
            (
                "First difference",
                f"Step {f['step']} · {f['reason']}" if f else "None observed",
            ),
        ]
    raise ValueError(
        "expected a run, diff, data check, validation, stats or checkpoint result"
    )


def render(records, note=""):
    panels = []
    for i, d in enumerate(records, 1):
        title, rows = section(d)
        body = "".join(
            f'<tr><th scope="row">{key}</th><td>{escape(str(value)) if value is not None else "Unknown"}</td></tr>'
            for key, value in rows
        )
        panels.append(
            f"<section><h2><span>{i:02d}</span>{title}</h2><table>{body}</table></section>"
        )
    return (
        """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HPC Reproducibility · Comparison report</title>
<style>
body{margin:4% auto;padding:0 5%;max-width:920px;background:white;color:#172f42;
font:18px/1.42 "STIX Two Text",STIXGeneral,Georgia,"Times New Roman",serif}
header{border-top:2px solid #087770;padding-top:16px}
i,span{color:#00766f}h1,h2,th{font-weight:400}h1{font-size:2em;margin:.15em 0 .65em}
main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 36px}
section{break-inside:avoid}h2{font-size:1.27em;margin:0 0 6px}span{margin-right:.6em;font-size:.78em}
table{width:100%;border-collapse:collapse;font-size:.92em;font-variant-numeric:tabular-nums}
th,td{padding:7px 0;border-top:1px solid #dbe2e4;overflow-wrap:anywhere}
th{text-align:left;color:#476170;width:52%}td{text-align:right}
footer{margin-top:28px;padding:12px 0;border-top:1px solid #789595;color:#476170;font-size:.9em}
@media(max-width:740px){main{grid-template-columns:1fr}}
</style></head><body><header><i>HPC Reproducibility</i><h1>Comparison report</h1>"""
        + ("<p>" + escape(note) + "</p>" if note else "")
        + """</header><main>"""
        + "".join(panels)
        + """</main>
<footer>Each section summarizes one supplied record. Missing checks remain unassessed.
Scientific conclusions require a separate domain decision.</footer></body></html>"""
    )
