"""Run with Python, NumPy, Matplotlib and FFmpeg (libx264)."""
from pathlib import Path
import subprocess
import sys
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
def rhs(p):
    x,y,z=p
    return (10*(y-x), x*(28-z)-y, x*y-8*z/3)


def advance(p):
    def shift(v,dt):
        return tuple(x+dt*u for x,u in zip(p,v))
    a=rhs(p)
    b=rhs(shift(a,.005))
    c=rhs(shift(b,.005))
    d=rhs(shift(c,.01))
    return shift([(w+2*x+2*y+z)/6 for w,x,y,z in zip(a,b,c,d)],.01)



def integrate(x):
    p = (x, 1., 1.)
    states = [p]
    for _ in range(6500):
        p = advance(p)
        states.append(p)
    return np.array(states)

a, b = integrate(1.), integrate(1.000001)
t = np.arange(6501) / 100
d = np.linalg.norm(a - b, axis=1)
cross = np.flatnonzero(d >= 1)[0]
print("First step at or above 1:",cross, "at",t[cross], flush=True)
W,H = 1920,1080
ink,slate,teal,amber,rule = "#162f40","#48606f","#00766f","#c65b18","#d4dfe1"
mpl.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix",
 "text.color":ink,"axes.labelcolor":ink,"axes.edgecolor":slate,
 "xtick.color":slate,"ytick.color":slate,"font.size":20,
 "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.9,
 "path.simplify":False,"axes.unicode_minus":True})
fig = plt.figure(figsize=(W/100,H/100),dpi=100,facecolor="white")
def txt(x,y,text,size=22,color=ink,**kw):
    return fig.text(x/W,1-y/H,text,size=size,color=color,va="center",**kw)
def line(x,y,x2,y2,color=rule,w=1):
    fig.add_artist(Line2D([x/W,x2/W],[1-y/H,1-y2/H],color=color,lw=w))
def panel(x,y,w,h):
    return fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])

txt(90,66,"HPC Reproducibility     /     Lorenz–63",22,teal,style="italic")
txt(88,144,"Sensitivity to initial conditions",42)
txt(1825,70,"Himanshu Singh",21,slate,ha="right")
clock=txt(1825,145,"",32,ha="right",animated=True)
line(90,200,1830,200)
line(1045,245,1045,940)
# The same projection and run colors as the README banner.
ax=panel(156,319,806,532)
ax.set(xlim=(-21,21),ylim=(0,51),xticks=[-20,-10,0,10,20],yticks=[0,10,20,30,40,50])
ax.set_xlabel(r"$x$",fontsize=24,labelpad=5)
ax.set_ylabel(r"$z$",rotation=0,fontsize=24,labelpad=20)
ax.tick_params(pad=8)
ax.axvline(0,lw=.85,color=rule,zorder=0)
for run in [a,b]:
    ax.plot(run[3001:,0],run[3001:,2],color="#e5ebed",lw=.7,zorder=0)
for x,c,marker,msg in [(162,amber,'o','Run A    (1, 1, 1)'),(530,teal,'D','Run B    (1.000001, 1, 1)')]:
    fig.add_artist(Line2D([x/W],[1-263/H],transform=fig.transFigure,
                          marker=marker,ms=12,mfc=c,mec=c))
    txt(x+27,263,msg,22)
txt(1130,264,"State separation",26)
distlabel=txt(1827,264,"",25,ha="right",animated=True)
g=panel(1220,327,584,309)
g.set_yscale("log")
g.set(xlim=(0,65),ylim=(1e-7,120),xticks=[0,10,20,30,40,50,60],
      yticks=[1e-6,1e-4,.01,1,100])
g.minorticks_off()
g.tick_params(pad=8,labelsize=18)
g.grid(axis="y",lw=.7,color=rule)
g.set_xlabel("Model time, $t$",labelpad=8)
g.axhline(1,ls=(0,(4,4)),color=slate,lw=1)
txt(1128,765,r"$d(t)=\Vert X_A(t)-X_B(t)\Vert_2$",24)
note=txt(1128,863,"",22,slate,linespacing=1.35,animated=True)
line(90,970,1830,970)
txt(90,1023,r"$\sigma=10,\quad \rho=28,\quad \beta=8/3$",20,slate)
txt(970,1023,"Projection onto the x–z plane",19,slate,ha="center")
txt(1828,1023,r"Runge–Kutta 4     $\Delta t=0.01$",20,slate,ha="right")
def artist(panel,**kw):
    return panel.plot([],[],animated=True,**kw)[0]
curves=[]
for run,clr,mark in [(a,amber,'o'),(b,teal,'D')]:
    tails=[artist(ax,color=clr,lw=w,alpha=alpha,solid_capstyle="round")
           for w,alpha in [(1.5,.23),(2,.45),(2.5,.75),(3,1)]]
    point=artist(ax,marker=mark,ms=16 if mark=="o" else 10,
                 mfc=clr,mec="white",mew=1.5)
    curves.append((run,tails,point))
history=artist(g,color=ink,lw=1.65)
now=artist(g,marker="o",ms=9,mfc=ink,mec="white")
event=artist(g,color=amber,ls="--",lw=1)
threshold=artist(g,marker="o",ms=8,color=amber)
fig.canvas.draw()
background=fig.canvas.copy_from_bbox(fig.bbox)
def draw(obj):
    fig.draw_artist(obj)
def frame(i):
    fig.canvas.restore_region(background)
    for run,tails,point in curves:
        for obj,lo,hi in zip(tails,(425,245,115,45),(245,115,45,0)):
            r=run[max(0,i-lo):max(0,i-hi+1)]
            obj.set_data(r[:,0],r[:,2])
            draw(obj)
    for run,tails,point in curves:
        point.set_data([run[i,0]],[run[i,2]])
        draw(point)
    history.set_data(t[:i+1],d[:i+1])
    draw(history)
    if i>=cross:
        event.set_data([t[cross]]*2,[1e-7,d[cross]])
        threshold.set_data([t[cross]],[d[cross]])
        draw(event)
        draw(threshold)
    now.set_data([t[i]],[d[i]])
    draw(now)
    clock.set_text(f"t = {t[i]:.2f}")
    value=f"{d[i]:.3g}" if d[i]>=.001 else f"{d[i]:.2e}"
    if 'e' in value:
        m,e=value.split('e')
        value=rf"{m} $\times 10^{{{int(e)}}}$"
    distlabel.set_text("d = "+value)
    if i<1300:
        msg="Only the initial x coordinate differs.\nThe two markers overlap at this scale."
    elif i<cross:
        msg="The distance grows unevenly.\nThe logarithmic scale reveals early changes."
    elif i<2823:
        msg=f"At t = {t[cross]:.2f}, the sampled distance\nfirst reaches one unit."
    elif i<3150:
        msg="At t = 30, the runs occupy opposite lobes.\nBoth follow the same equations."
    elif i<5200:
        msg="The paths can approach each other again.\nSeparation need not grow monotonically."
    else:
        msg="Do the runs share long-term statistics?\nThat requires a separate comparison."
    note.set_text(msg)
    for item in (note,clock,distlabel):
        draw(item)
    return fig.canvas.buffer_rgba()


def render(output):
    # 50 frames/s. Slow near the first crossing and first lobe change.
    indices=([0]*75 + list(range(4,2001,4)) + list(range(2002,2457,2)) +
             [cross]*65 + list(range(2458,2801,2)) + list(range(2801,3001)) +
             [3000]*70 + list(range(3002,3301,2)) + list(range(3304,6501,4)) + [6500]*95)
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s","1920x1080",
         "-framerate","50","-i","pipe:0","-an","-c:v","libx264","-preset","veryfast",
         "-crf","20","-threads","5","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for n,i in enumerate(indices):
            if n%400==0: print(n,len(indices),flush=True)
            p.stdin.write(frame(i))
        p.stdin.close()
        if p.wait():
            raise RuntimeError("FFmpeg failed")

if __name__=="__main__":
    render(Path(sys.argv[1] if len(sys.argv)>1 else "lorenz-63.mp4"))
