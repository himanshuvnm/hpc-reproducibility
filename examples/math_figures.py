"""From the repository root, run python examples/math_figures.py."""
import math
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from lorenz import advance

INK = "#182F42"
TEAL = "#00766F"
RUST = "#AE522E"
SLATE = "#526674"

# Use the same serif family for the text and mathematical notation.
# Store glyphs as paths so the SVG does not depend on the reader's fonts.
STYLE = {
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "font.size": 15, "font.weight": "normal", "axes.labelsize": 16,
    "xtick.labelsize": 13, "ytick.labelsize": 13,
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SLATE,
    "xtick.color": SLATE, "ytick.color": SLATE, "axes.linewidth": .7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "svg.fonttype": "path", "svg.hashsalt": "hpc-repro-math",
    "path.simplify": False, "figure.facecolor": "white", "savefig.facecolor": "white",
}


def save(fig, name):
    path = Path("figures", name + ".svg")
    fig.savefig(path, metadata={"Date": None})
    text = path.read_text(encoding="utf-8")
    path.write_text("\n".join(line.rstrip() for line in text.splitlines()) + "\n",
                    encoding="utf-8")
    plt.close(fig)


@mpl.rc_context(STYLE)
def paired():
    # Two-sided 90% t interval with four degrees of freedom.
    critical = 2.131846786326649
    margin = .01
    fig = plt.figure(figsize=(10.8, 3.04))
    ax = fig.add_axes([.195, .29, .60, .56])
    ax.axvspan(-margin, margin, color="#EBF5F3", lw=0)
    for x in (-margin, margin):
        ax.axvline(x, ls=(0, (4, 4)), lw=.9, color="#58938E")
    ax.axvline(0, lw=.7, color="#ADC5C4")
    ax.text(.5, 1.075, "Equivalence region", transform=ax.transAxes,
            ha="center", color=TEAL, style="italic", size=14)
    for row, (scale, color) in enumerate([(.009, RUST), (.002, TEAL)]):
        d = .001 + scale * np.arange(-2, 3)
        m = d.mean()
        h = critical * d.std(ddof=1) / math.sqrt(d.size)
        equivalent = abs(m) + h < margin
        label = "Equivalent" if equivalent else "Inconclusive"
        print(label, d, m - h, m + h)
        assert equivalent == bool(row)
        ax.errorbar(m, row, xerr=h, fmt="o", lw=1.7, capsize=5,
                    capthick=1.3, ms=7, color=color)
        ax.text(1.055, row, label, transform=ax.get_yaxis_transform(),
                va="center", color=color, size=16)
    ax.set(xlim=(-.02, .02), ylim=(-.5, 1.5), xticks=np.arange(-2, 3) * .01,
           yticks=[0, 1], yticklabels=["Wider spread", "Narrower spread"])
    ax.tick_params(axis="y", length=0, pad=14, colors=INK, labelsize=15)
    ax.tick_params(axis="x", pad=5)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(r"Mean loss difference $(B-A)$ with 90% confidence interval", labelpad=8)
    save(fig, "paired-equivalence")


@mpl.rc_context(STYLE)
def trajectories():
    paths = []
    for initial in (1., 1. + 1e-6):
        p = (initial, 1., 1.)
        trace = [p]
        for _ in range(6500):
            p = advance(p)
            trace.append(p)
        paths.append(np.array(trace))
    t = np.arange(6501) * .01
    a, b = paths
    delta = np.linalg.norm(a - b, axis=1)
    i = np.flatnonzero(delta >= 1)[0]
    print("First sampled distance >= 1", t[i])
    print("Mean z, steps 3001 to 6500", a[3001:, 2].mean(), b[3001:, 2].mean())

    fig = plt.figure(figsize=(11, 3.65))
    ax = fig.add_axes([.093, .21, .378, .62])
    bx = fig.add_axes([.574, .21, .39, .62])
    for panel in (ax, bx):
        panel.grid(axis="y", color="#E1E7E9", lw=.65)
        panel.set_xlabel(r"Time $t$", labelpad=5)
        panel.tick_params(axis="both", pad=5)
    ax.set_title("(a)   Trajectory separation", loc="left", size=16, pad=11)
    ax.semilogy(t, delta, color=TEAL, lw=1.1)
    ax.set(xlim=(0, 65), yticks=[1e-6, 1e-4, .01, 1, 100],
           ylabel=r"$\Vert X_A(t)-X_B(t)\Vert_2$")
    ax.axvline(t[i], lw=.8, ls="--", color=SLATE)
    ax.plot(t[i], delta[i], marker="o", ms=5, color=INK)
    ax.text(t[i]+2, 3e-5, rf"$t={t[i]:.2f}$", size=14)
    bx.set_title("(b)   First coordinate", loc="left", size=16, pad=11)
    for data, c, label in [(a, TEAL, r"$A$"), (b, RUST, r"$B$")]:
        bx.plot(t[-1001:], data[-1001:, 0], color=c, label=label, lw=1.35)
    bx.set(xlim=(55, 65), ylim=(-20, 20), xticks=np.arange(55, 66, 2), ylabel=r"$x(t)$")
    bx.legend(ncol=2, loc="lower right", bbox_to_anchor=(1, 1.025),
              frameon=False, fontsize=14, handlelength=1.5, borderaxespad=0,
              handletextpad=.45, columnspacing=1)
    save(fig, "lorenz-distance")


if __name__ == "__main__":
    paired()
    trajectories()
