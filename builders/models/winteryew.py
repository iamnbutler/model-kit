"""A narrow garden yew, with short flat leaves and red arils.
Long vertical sprays surround the top. The lower shelves occasionally
fork, turn down, or throw a single shoot outwards. The fluted trunk
fits a 308 mm grille. Origin in the middle of the root at grade.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import tau,pi,cos,sin,sqrt
import random
from mesh import V,X,Y,Z,unit,rgb,tint,blend
import numpy as np
import redaril
NAME='lb-berry-yew'
HERE='berry-yew'
STATES=['near','yard','lane','distant','horizon']
GOLD=tau/(.5*(sqrt(5)+1.))**2
D=4.284
R=.1427
def centre(y):
    s=min(y,3.563)/3.563
    return V(.0382*sin(3.589*y)*s-.042*s,y,.0474*sin(1.517*y)*s)
def trunk(m,l):
    n=[12,8,5][l]
    path=[(.0,R),(.046,.132),(.386,.094),(.927,.089),
          (1.484,.079),(1.925,.063),(2.568,.053),(3.128,.036),(3.662,.0146)]
    select=[range(len(path)),[0,2,3,4,6,7,8],[0,2,4,6,8]][l]
    def ring(index):
        y,r=path[index]
        def vertex(j):
            a=j*tau/n+.0287*sin(1.662*y+j)
            v=1.-.087*(1.-y/D)*(.5+.5*cos(a*6.281+.762))
            return centre(y)+r*v*(cos(a)*X-sin(a)*Z)
        return np.array([vertex(k)for k in range(n)])
    rows=[ring(i)for i in select]
    for i,(p,q)in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            k=(j+1)%n
            face=np.array([p[j],p[k],q[k],q[j]])
            nrm=face.mean(0)-(p.mean(0)+q.mean(0))*.5
            u=.0 if j==0 else j/n
            v=(j+1)/n
            tex=[redaril.bark(t,float(s[1]),l)for t,s in zip([u,v,v,u],face)]
            m.face(face,tint('fcf3de',.936+.063*cos(2.341*j+.441*i)),uv=tex,smooth='bole')
    for h,s in [(rows[0],-Y),(rows[-1],Y)]:
        uv=[(V(488.,461.)+(v-h.mean(0))[::2]*92.)*(redaril.chart(l).width/512.) for v in h]
        m.face(h,'b79476',s,uv=uv)
def circle(theta):return V(sin(theta),0.,cos(theta))
@dataclass(frozen=True)
class Bough:
    start:np.ndarray
    end:np.ndarray
    breadth:float
    turn:float
    roll:float
    cup:float
    tang:float
    curl:float
    face:int
    light:float
    side:bool
    def axes(self):
        v=unit(self.end-self.start)
        # Even on the upright leader the local normal is radial.
        s=circle(self.turn+pi*.5)
        u=unit(s-(s@v)*v)
        w=unit(np.cross(u,v))
        a=u*cos(self.roll)+w*sin(self.roll)
        b=unit(np.cross(a,v))
        return a,b,v
    def line(self,t):
        a,b,v=self.axes()
        sweep=b*(self.curl+(.064 if self.side else .0))+a*self.tang
        return self.start*(1.-t)+self.end*t+sweep*(4.*t*(1.-t))
    def patch(self,u,t):
        a,b,v=self.axes()
        lift=self.cup*abs(u)*(.63+.37*sin(pi*t))
        width=(.914+.132*sin(pi*t))*(1.-.09*t)
        return self.line(t)+self.breadth*.5*(u*a*width+b*lift)
    def colour(self,t):
        return tint(blend('b9bdb0','fffbe9',t**.816),self.light)
def fan():
    r=random.Random(523144)
    for j in range(73):
        s=j/72
        y=.741+s*2.737+r.uniform(-.093,.093)
        yaw=j*GOLD+r.uniform(-.196,.196)
        rad=.835-.496*s**1.8+.087*sin(3.*yaw-.44*y)+r.uniform(-.132,.13)
        y1=.242+.386*s+.131*sin(.712*j)+r.uniform(-.139,.197)
        width=r.uniform(.65,.894)*(1.-.377*s)
        p=centre(y)
        q=p+Y*y1+circle(yaw)*rad
        curl=r.uniform(-.024,.062)+.082*(1.-s)
        b=Bough(p,q,width,yaw,r.uniform(-.68,.68),r.uniform(.136,.418),
                  r.uniform(-.084,.084),curl,j%4,r.uniform(.816,1.064),False)
        yield b
        if j%3==1:continue
        sign=r.choice([-1.,1.])
        u=b.line(r.uniform(.115,.331))
        d=unit(b.end-u)
        tip=b.end+d*r.uniform(-.088,.052)+circle(yaw+sign*1.47)*r.uniform(.084,.294)
        tip+=Y*r.uniform(-.081,.183)
        yield Bough(u,tip,width*r.uniform(.413,.853),yaw,r.uniform(.767,1.565)*sign,
              r.uniform(.12,.32),r.uniform(-.042,.055),r.uniform(-.071,-.014),r.randint(0,3),r.uniform(.872,1.12),True)
    for j in range(17):
        y=3.051+.507*(j/16.)+r.uniform(-.036,.039)
        a=j*GOLD+.73
        spread=.066+.293*(1.-j/16.)
        peak=D-.239*(1.-j/16.)-r.uniform(.031,.151)
        if j==16:peak=D
        u=centre(y)
        tip=centre(peak)+circle(a)*spread
        yield Bough(u,tip,r.uniform(.241,.43),a,r.uniform(-.461,.461),
                 r.uniform(.15,.4),r.uniform(-.034,.029),r.uniform(.0,.087),j%4,r.uniform(.946,1.113),False)
@lru_cache
def branches():return list(fan())
def spray(m,b,l):
    # Use a true fold across the ridgeline at close range. At room
    # distance keep the same area and place the spray on one face.
    short=b.side
    cols=2 if (l==0 and not short)or(l==1 and not short and b.face%2==1) else 1
    rows=3 if l==0 and not short else 2 if l==0 or(l==1 and not short)else 1
    for j in range(rows):
        for k in range(cols):
            low=(k*2.-cols)/cols
            high=((k+1)*2.-cols)/cols
            points=[(low,j/rows),(high,j/rows),(high,(j+1)/rows),(low,(j+1)/rows)]
            pos=np.array([b.patch(u,t)for u,t in points])
            colours=[b.colour(t)for u,t in points]
            uv=[redaril.uv(b.face,t,u,l) for u,t in points]
            m.face(pos,colours,uv=uv,smooth=('spray',tuple(np.round(b.end,6))))
@lru_cache(None)
def live(l=0):
    m=redaril.blank(l)
    trunk(m,l)
    for i,b in enumerate(branches()):
        if b.side and l==2 and i%3:continue
        if b.side and l==1 and i%2==0:continue
        spray(m,b,l)
    return m
def build(l=0):
    if l<3:return live(l)
    from clipped import stand
    return stand(l)
def make(add):
    add(HERE,'Berry yew','Nature',
        'tree fruit berry evergreen yew conifer winter garden green needle branch park landscape treewell',
        'A single upright yew. Mark the base on the planting surface. Allow a 308 mm opening in a tree grate. Young branches stand on end, with small red arils among the shoots.',
        build,(26.,12.),summary='A fluted trunk and four patterns of green needles turn into an uneven winter crown. One material per distance.',
        states=[('yard','Yard','Wide sprays on the same boughs.',lambda:build(1)),
            ('lane','Lane','Keep the main shoots and a single central trunk.',lambda:build(2)),
            ('distant','Distance','Crossed profiles for a crown in the next garden.',lambda:build(3)),
            ('horizon','Horizon','A small tree for a skyline or a large grove.',lambda:build(4))],
        base=('near','Close'))
