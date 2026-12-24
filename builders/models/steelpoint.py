"""A marbled dip pen and steel nib on its side. The two broad bands
of the handle are the support surfaces. Roll at the edge of the desk
is arrested by the shallow flats worn into the ferrules.
"""
from inkgrain import *
from shapely import Polygon,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
NAME='lb-marbled-pen'
SLEEVE=63.5
H=6.12
TIP=96.24
def body(l):
    yield -91.837,2.513,RIM
    if l<2:
        yield -90.234,4.538,BRIGHT
        yield -84.191,4.717,JADE
        if not l:
            yield -83.77,5.243,GUN
            yield -82.12,5.272,BRIGHT
    yield -80.45,H,RIM
    yield -77.44,H,BRIGHT
    yield -75.36,4.62,RIM
    if not l:yield -73.127,4.791,INK
    yield -4.,5.712,JADE
    if l<2:
        yield 13.761,5.527,JADE
        yield 15.48,5.871,RIM
        yield 16.98,5.86,BRIGHT
        yield 18.21,5.338,INK
        yield 31.951,4.827,JADE
    yield 39.175,4.97,JADE
    yield 43.873,H,RIM
    yield 48.721,H,BRIGHT
    if not l:
        yield 49.371,5.775,INK
        yield 49.981,5.131,RIM
        yield 50.322,5.394,GUN
        yield 52.11,5.27,BRIGHT
        yield 52.451,4.837,GUN
    yield 58.,4.7,RIM
    yield SLEEVE,4.38,RIM
def handle(m,l):
    n=[12,8,6][l]
    prev=None
    for x,r,w in body(l):
        t=(np.arange(n)+.5)*tau/n
        p=np.stack([np.full(n,x),H-r*np.cos(t)/cos(pi/n),r*np.sin(t)/cos(pi/n)],1)
        if prev is not None:
            for j in range(n):
                i=(j+1)%n
                q=[prev[j],p[j],p[i],prev[i]]
                s0,s1=(j+.04)/n,(j+.951)/n
                face(m,l,q,w,coords=np.array([[.0,s0],[1.,s0],[1.,s1],[.0,s1]]),
                     smooth='marble'if w==JADE else None)
        else:face(m,l,p,RIM,-X)
        prev=p
    face(m,l,prev,GUN,X)
def outline(l=0):
    a=[(SLEEVE,2.28),(75.61,2.572),(81.34,4.076),(86.335,2.086),(TIP,.23)]
    if not l:a=[a[0],(68.03,2.71),(72.36,2.81),a[1],(76.841,3.1),(77.122,2.461),(77.73,2.35),
           (78.674,3.837),a[2],(83.818,2.973),a[3],(91.321,.834),(95.221,.384),a[4]]
    # The ink slit is part of the boundary. It terminates in the
    # very small rounded eye. The opening never becomes a decal.
    points=a+[(x,-v)for x,v in reversed(a)]
    if l<2:
        i=len(a)
        arc=np.linspace(.094,tau-.094,13 if not l else 7)
        y=1.013*np.sin(.094)
        inner=[(TIP,y)]+[(82.154+1.87*cos(s),1.013*sin(s))for s in arc]+[(TIP,-y)]
        points=points[:i]+inner+points[i:]
    poly=orient(Polygon(points),1.)
    assert poly.is_valid
    return poly
def nib(m,l):
    def sample(x,u,offset):
        s=(x-SLEEVE)/(TIP-SLEEVE)
        h=8.071+.466*np.sin(pi*s)-6.657*(s**2)*(.811+.189*s)
        y=h-.083*u*u+offset
        return V(x,y,u)
    poly=outline(l)
    thick=[.211,.319,.458][l]
    for h in (1.,-1.):
        for t in constrained_delaunay_triangles(poly).geoms:
            pts=np.array([sample(x,u,h*thick*.5)for x,u in list(t.exterior.coords)[:-1]])
            colour=GUN if h<0. else (BRIGHT if pts[:,0].min()<=72.36 else GUN)
            uv=(pts[:,::2]-V(SLEEVE,-4.2))/V(TIP-SLEEVE,8.4)
            face(m,l,pts,colour,Y*h,uv,1. if h>0. else .82)
    outline0=list(poly.exterior.coords)
    for (x,v),(z,u) in zip(outline0,outline0[1:]):
        q=np.array([sample(x,v,.5*thick),sample(z,u,.5*thick),
                sample(z,u,-.5*thick),sample(x,v,-.5*thick)])
        d=V(u-v,.0,x-z)
        face(m,l,q,GUN,d,warm=.831)
def build(l=0):
    m=chart(l)
    handle(m,l)
    nib(m,l)
    return m
def make(add):
    add3(add,NAME,'Marbled dip pen','Stationery',
        'letter nib steel writing pen ink desk gold brass handle tool dip',
        'Rests on two ferrules on a flat surface. The steel point is at positive X. The origin is halfway along the pen on the support plane, at the axis of the groove in the inkstand.',
        'A tapered marbled grip and a split point with a little rounded eye for the ink.',build,(23.,37.))
