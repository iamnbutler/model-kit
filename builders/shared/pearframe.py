"""Four tiers of trained pear. The growth follows one leader,
with elbows at slightly different heights on alternate sides.
The frame is in millimetres. Each cut describes a point on the
centre line of a stem, with an optional side branch. Preserve
the first and last point of each tier at every detail level.
"""
from mesh import V,X,Y,Z,unit
from math import pi,sin,cos
from dataclasses import dataclass
import numpy as np
from functools import lru_cache
WIRE=(608.,1128.,1648.,2168.)
FOOT=V(.0,.0,.0)
WIRE_Z=-64.
@dataclass(frozen=True)
class Knot:
    at:object
    r:float
    twig:object=None
@dataclass(frozen=True)
class Stem:
    key:int
    order:int
    radius:float
    cuts:list
    def nodes(self):return [q.at for q in self.cuts]
def wake(s):
    for i,k in enumerate(s.cuts):
        if k.twig:yield from wake(k.twig)
    yield s
def spur(at,u,sgn,j,level):
    # Fruit spurs cluster behind the cut. Lift alternate whips and
    # lean the rest over a front wire. A clipped stub stays on each.
    w=u*9.418+.283*j
    rear=(j%3==0)
    side=.17 if not rear else -.111
    a=V(sgn*(.179+.222*cos(w)),.77+.106*sin(w),side+.156*sin(.793*w))
    h=[156.,109.,213.,121.,79.,173.,149.,242.,89.][j%9]
    if u>.71:h*=.76
    if j in (15,4,24):h*=1.51
    f=V(sgn*15.*sin(w),7.*cos(w),17.*sin(w*.218))
    r=4.21+1.24*cos(.421*j)
    points=[Knot(at+.411*h*a+.114*f,r*.858),
            Knot(at+.739*h*a+f,r*.629),
            Knot(at+h*a+1.271*f,1.441+.327*cos(w))]
    if level>=1:points=points[::2]
    return Stem(64+j,2,r,points)
def branch(at,i,sgn,l):
    idx=2*i+(1 if sgn<0. else 0)
    k=sin(.47+idx*2.002)
    w=WIRE[i]
    reach=[1224.,1261.,1235.,1194.,1232.,1102.,1064.,1007.][idx]
    end=V(sgn*reach,w+29.+42.*sin(idx*1.07+.367),22.8*cos(4.36*idx))
    depth=17.*cos(idx*.541)-9.
    # The near bend is older, the taper is the last season's cut.
    r=17.39-1.731*i+.957*k
    p=[Knot(at+V(sgn*93.,53.+12.*k,7.23*sin(idx)),r*.909),
       Knot(V(sgn*(176.+13.*k),w-24.+3.18*k,depth*.46),r*.844)]
    if l>=2:p=p[-1:]
    order=[.234,.402,.532,.711,.879]
    site=[0,1,2,3,4]if not l else ([0,2,3,4]if l==1 else[2])
    for j in site:
        u=order[j]
        h=idx*5+j
        wave=u*14.1+.998*idx
        x=sgn*reach*(u+.01137*sin(wave))
        y=w+11.27*sin(wave)+5.3*sin(h*3.13)+u*7.94
        z=depth+16.3*cos(wave*.613)+13.2*sin(wave*.411+j*.364)
        b=V(x,y,z)
        sprout=((idx+3*j)%6 not in (0,1)and l==0)or(l==1 and j==2)
        g=spur(b,u,sgn,h,l)if sprout else None
        p.append(Knot(b,(1.-u)*r*.914+u*4.63,g))
    p.append(Knot(end,2.874+.745*k))
    return Stem(idx,1,r,p)
def plant(level=0):
    # Leave the backs of the limbs forward of the training wires.
    cuts=[]
    if not level:
        cuts.extend([Knot(V(2.,16.,.0),41.38),Knot(V(11.,67.,1.),38.86),
          Knot(V(16.,132.,-7.),32.14),Knot(V(7.,247.,-3.),29.7)])
    elif level==1:cuts.append(Knot(V(8.,144.,-3.),34.78))
    for i,h in enumerate(WIRE):
        for j in range(2):
            s=1 if (i+j)%2==0 else -1
            b=V(-6.+9.02*cos(i*1.913+j),h-193.+j*119.,8.01*sin(i*3.411+j*.71))
            cuts.append(Knot(b,26.117-i*4.91-j*1.654,branch(b,i,s,level)))
        if level<2:cuts.append(Knot(V(12.*sin(i*3.714),h+68.,14.*cos(i+2.3)),23.89-5.1*i))
    tip=V(41.4,2417.,-2.4)
    if not level:
        cuts.append(Knot(V(33.1,2321.,12.3),6.514))
    cuts.append(Knot(tip,3.71))
    return Stem(50,0,47.3,cuts)
