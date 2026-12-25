"""Regenerate both README figures from the project root."""
from pathlib import Path
from reduction import totals
from hpc_reproducibility import compare


def start(h, label, color):
    return [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}">
<title>{label}</title>
<rect width="1200" height="{h}" rx="18" fill="{color}"/>''']


def text(x,y,s,size,color,weight=400,font="Inter,Arial,sans-serif",space=0):
    out.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}" letter-spacing="{space}">{s}</text>')


def finish(name):
    Path("figures", name+".svg").write_text("\n".join(out+["</svg>\n"]))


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


gold="#ffbc61"
teal="#62dfce"
out=start(390,"Two nearby Lorenz-63 trajectories in the x-z plane","#101c24")
out.append('<defs><clipPath id="cut"><rect x="640" width="555" height="390" rx="16"/></clipPath></defs>')
for x in range(685,1190,42):
    for y in range(30,380,30):
        out.append(f'<circle cx="{x}" cy="{y}" r="1.1" fill="#34434c"/>')
out.append('<g clip-path="url(#cut)">')
for k,color in enumerate([gold,teal]):
    p=(1+k*1e-6,1.,1.)
    points=[]
    for j in range(6500):
        p=advance(p)
        if j>=3000:
            points.append(f'{914+13.3*p[0]:.1f},{395-7.65*p[2]:.1f}')
    out.append(f'<polyline points="{" ".join(points)}" stroke="{color}" fill="none" stroke-width="1.45" opacity=".74"/>')
out.append('</g>')
text(49,64,'SCIENTIFIC COMPUTING    /    HPC',18,gold,600,space=3)
text(46,155,'HPC Reproducibility',58,'#fafaf8',600,space=-1.8)
text(50,216,'What changed between runs?',30,'#dbe6ec')
text(50,258,'Which conclusions still hold?',30,'#dbe6ec')
text(50,343,'LORENZ–63',16,'#b3c3cc',600,space=2)
for x,label,c in [(213,'Run A',gold),(359,'Run B',teal)]:
    out.append(f'<path d="M{x} 336h34" stroke="{c}" stroke-width="4"/>')
    text(x+47,343,label,19,'#dce8ed')
finish("lorenz")
a,b=totals()
r=compare(a,b,atol=1e-6,rtol=0)
assert r['max_abs']==2**-20 and r['numerical'] and not r['bitwise']
out=start(253,'Summation order changed the bits. Absolute error is below 1e-6.','#14242c')
text(37,46,"EXPERIMENT   01     /     FLOAT32",17,gold,600,space=2)
text(37,104,"Same values, different order",33,"#fff",600,space=-.6)
text(38,158,"Small terms first",22,"#bfd2d9")
text(38,202,"Large term first",22,"#bfd2d9")
for y,n in [(158,a),(202,b)]:
    text(278,y,f"{float(n[0]):.10f}",24,"#ffffff",font="monospace")
out.append('<path d="M551 34v185" stroke="#485960"/>')
text(599,54,"Absolute error",21,"#cddae0")
text(599,110,"9.54 × 10⁻⁷",39,"#fff",600)
text(599,163,"Bitwise",22,"#cddae0")
text(599,204,"Different",26,gold,600)
text(891,54,"Tolerance",21,"#cddae0")
text(891,110,"1 × 10⁻⁶",39,"#fff",600)
text(891,163,"Numerical",22,"#cddae0")
text(891,204,"Pass",26,teal,600)
finish("reduction")
