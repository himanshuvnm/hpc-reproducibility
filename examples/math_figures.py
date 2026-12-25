"""Run from the checkout root. Requires matplotlib and numpy."""
import math
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from lorenz import advance

mpl.rcParams.update({"svg.hashsalt":"hpc-repro-math", "font.size":12,
                     "text.color":"#172834", "axes.labelcolor":"#4c606a",
                     "xtick.color":"#49606b","ytick.color":"#344a56",
                     "axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#c5d3d5", "axes.axisbelow":True,
                     "path.simplify":False})
teal, amber,ink = "#057969","#b35a07","#132e40"


def frame(title, subtitle):
    fig = plt.figure(figsize=(11,4.25),facecolor="#f7f9f9")
    fig.text(.04,.87,title,size=20,weight="semibold",color=ink)
    fig.text(.04,.775,subtitle,size=12)
    return fig


def save(fig,name):
    fig.savefig(Path("figures",name+".svg"),metadata={"Date":None})
    path = Path("figures", name + ".svg")
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(fig)


def paired():
    # Two-sided 90% t interval with four degrees of freedom.
    critical = 2.131846786326649
    fig=frame("Same mean difference, different conclusions",
              "Illustrative paired losses   /   5 independent pairs per case   /   90% confidence intervals")
    ax=fig.add_axes([.19,.215,.62,.47],facecolor="none")
    ax.axvspan(-.01,.01,color="#d9efea")
    for x in (-.01,.01):
        ax.axvline(x,ls="--",lw=1.2,color=teal)
    for row,(label,scale,c) in enumerate([("Inconclusive",.009,amber),("Equivalent",.002,teal)]):
        d=.001+scale*np.arange(-2,3)
        m=d.mean()
        h=critical*d.std(ddof=1)/math.sqrt(d.size)
        print(label, d, m-h, m+h)
        assert (abs(m)+h < .01) == bool(row)
        ax.errorbar(m,row,xerr=h,fmt='o',lw=2.6,capsize=6,ms=9,color=c)
        ax.text(1.03,row,label,transform=ax.get_yaxis_transform(),color=c,va="center",weight="bold")
    ax.set(xlim=(-.02,.02),ylim=(-.5,1.5),xticks=np.arange(-2,3)*.01,
           yticks=[0,1],yticklabels=["Wider spread","Narrower spread"])
    ax.tick_params(axis="y",length=0,pad=12)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Mean loss difference  (B − A)     •     Equivalence margin  ±0.01",labelpad=10)
    save(fig,"paired-equivalence")


def trajectories():
    paths=[]
    for initial in (1.,1.+1e-6):
        p=(initial,1.,1.)
        trace=[p]
        for _ in range(6500):
            p=advance(p)
            trace.append(p)
        paths.append(np.array(trace))
    t=np.arange(6501)*.01
    a,b=paths
    delta=np.linalg.norm(a-b,axis=1)
    print("First sampled distance >= 1", t[np.flatnonzero(delta>=1)[0]])
    print("Mean z, steps 3001 to 6500",a[3001:,2].mean(),b[3001:,2].mean())
    fig=frame("Two trajectories, one small perturbation",
              "Lorenz–63   /   initial x differs by 0.000001   /   fixed step 0.01")
    ax=fig.add_axes([.085,.20,.39,.46],facecolor="none")
    bx=fig.add_axes([.575,.20,.39,.46],facecolor="none")
    for panel in (ax,bx):
        panel.grid(color="#dae3e5",lw=.7)
        panel.set_xlabel("Time")
    ax.set_title("State distance  ·  log scale",loc="left",fontsize=13)
    ax.semilogy(t,delta,color=teal,lw=1)
    ax.set(xlim=(0,65),yticks=[1e-6,1e-4,.01,1,100])
    bx.set_title("x coordinate  ·  late window",loc="left",fontsize=13)
    for data,c,label in [(a,teal,'A'),(b,amber,'B')]:
        bx.plot(t[-1001:],data[-1001:,0],color=c,label=label,lw=1.5)
    bx.set(xlim=(55,65),ylim=(-21,28))
    bx.legend(ncol=2,loc='upper right',frameon=False,fontsize=10)
    save(fig,"lorenz-distance")


if __name__ == "__main__":
    paired()
    trajectories()
