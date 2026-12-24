"""A sword fern in the round. Each tier opens further as it grows.
The newest fronds are upright, pale, narrow and folded. The oldest
stand on a lower rim and bend right over at the tip. Catch the light
on the upper surface by banking each blade around its central rib.
"""
from mesh import V,X,Y,Z,unit,blend,tint,rgb
import fernleaf as ink
from dataclasses import dataclass
from math import tau,pi,sin,cos,radians,sqrt
import numpy as np
from functools import lru_cache
NAME='lb-sword-fern'
HERE='sword-fern'
STATES=['near','room','lane','distant']
RAD=.12
def axis(a):return V(sin(a),.0,cos(a))
@dataclass(frozen=True)
class Frond:
    a:float
    length:float
    across:float
    theta:float
    turn:float
    curl:float
    bank:float
    angle:float
    crease:float
    k:int
    tone:float
    r:float
    def rib(self,t):
        th=self.theta
        b=self.turn
        u,v=axis(self.a),axis(self.a+pi*.5)
        x=self.r+self.length*(cos(th)-cos(th+b*t))/b
        y=self.length*(sin(th+b*t)-sin(th))/b
        return u*x+Y*y+v*self.curl*t*t
    def point(self,s,t,l):
        h=self.theta+t*self.turn
        z=axis(self.a)
        d=unit(self.length*(cos(h)*Y+sin(h)*z)+2.*self.curl*t*axis(self.a+.5*pi))
        f=unit(sin(h)*Y-cos(h)*z)
        a=unit(np.cross(f,d))
        angle=self.bank*(t*.897+.103)+self.angle*sin(t*pi)
        across=a*cos(angle)+f*sin(angle)
        folded=unit(np.cross(d,across))
        w=self.across*(.5+(.0,.042,.118,.253)[l])
        col=1.-.832*max(.0,1.-t/.221)**1.337
        v=self.rib(t)+w*col*(s*across+(self.crease*abs(s) if l==0 else 0.)*folded)
        if t==.0:v[1]=.0
        return v
    def colour(self,t):
        return tint(blend('a3ae97','fcf7e4',min(t*1.482,1.)**.748),self.tone)
def design():
    r=np.random.default_rng(551816)
    for k,n in enumerate((9,7,5)):
        for i in range(n):
            a=tau*i/n+r.uniform(-.163,.144)+k*.57
            L,A=ink.LENGTH[k]
            start=r.uniform(23.,32.)-k*9.
            end=r.uniform(101.,119.)-k*42.+(5. if k==2 else .0)
            end=max(end,start+9.)
            yield Frond(a,L*r.uniform(.883,1.101),A*r.uniform(.859,1.082),
                radians(start),radians(end-start),r.uniform(-.112,.113),r.uniform(-.623,.642),r.uniform(-.431,.348),
                r.uniform(.177,.397)+.045*k,k,r.uniform(.841,1.113),(.022-.007*k)*r.uniform(.77,1.026))
@lru_cache
def fronds():return tuple(design())
def select(l):
    return [
        list(range(21)),
        [0,1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,18,19,20],
        [0,1,3,4,5,6,8,9,10,12,13,15,16,18,20],
        [0,1,3,5,6,8,10,12,14,16,18],
    ][l]
@lru_cache
def build(l=0):
    m=ink.blank(l)
    for i in select(l):
        b=fronds()[i]
        spans=[6-b.k//2,5-b.k,3,2][l]
        cols=2 if l==0 else 1
        t=[.0,.155,*np.linspace(.155,1.,spans)[1:]]if spans>=4 else np.linspace(.0,1.,spans+1)
        for j in range(spans):
            for h in range(cols):
                low,high=2.*h/cols-1.,2.*(h+1)/cols-1.
                points=[(low,t[j]),(low,t[j+1]),(high,t[j+1]),(high,t[j])]
                pos=np.array([b.point(s,v,l)for s,v in points])
                uv=[ink.uv(b.k,l,s,v)for s,v in points]
                c=[b.colour(v)for s,v in points]
                m.face(pos,c,uv=uv,smooth=('lamina',i,h))
    if l<2:crosiers(m,l)
    return m
def crosiers(m,l):
    for j,(a,h,b)in enumerate([(-1.47,.538,.156),(.149,.584,.114),(2.8119,.463,.107)]):
        side=axis(a)
        d=axis(a+pi*.5)
        width=h*ink.TAIL/449.
        def blade(t,s):
            w=width*(.542 if t>.5 else .359)
            return h*t*Y+(b*t*t+.011)*side+d*(.028*sin(pi*t)+.037*t*t+w*s)
        def tex(t,s):
            return V(ink.CELL*3+(s*.48+.5)*ink.TAIL,465.-451.*t)*ink.DIMS[l]/np.array(ink.SIZE)
        slices=3-l
        for i in range(slices):
            u,v=i/slices,(i+1)/slices
            item=[(u,-1.),(u,1.),(v,1.),(v,-1.)]
            m.face([blade(*q)for q in item],[tint('fffaec',.78+.202*t)for t,s in item],
                   uv=[tex(t,s)for t,s in item],smooth=('crosier',j))
def make(add):
    add(HERE,'Sword fern','Nature',
        'fern houseplant groundcover leaves frond plant shady green foliage garden tropical understory',
        'A green rosette of arching fern fronds. The oldest bend over to show the backs of the leaflets. Root pivot at soil level. Use on the floor of the woods or plant in a tub with a 280 mm opening.',
        lambda:build(0),(36.,17.),summary='Three hand-drawn frond patterns, on individually rolled leaf blades. One cutout material per view distance.',
        states=[('room','Room','Open folds for a flat face on each rib.',lambda:build(1)),
                ('lane','Lane','Retain the base and tips of fifteen fronds.',lambda:build(2)),
                ('distant','Distant','A small green cluster across a courtyard.',lambda:build(3))],
        base=('near','Close'))
