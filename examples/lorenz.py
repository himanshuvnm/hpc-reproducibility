"""Lorenz-63, classical RK4 with step 0.01."""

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
