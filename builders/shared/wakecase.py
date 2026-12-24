"""Pressed enamel and drawn brass. All dimensions are in millimetres
in the local case frame. The whole case leans back on three level feet.
Use the same section for a clock behind a counter and one in the hand.
"""
from mesh import Mesh,V,X,Y,Z,O,unit,circle,basis,rot,rgb,mix,tint,colors
from finish import Pixels,Surface
import wakeprint as ink
from dataclasses import dataclass
from functools import lru_cache
from math import radians,pi,tau
import numpy as np
from PIL import Image,ImageOps
METAL,ENAMEL,STEEL,PAINT=range(4)
GOLD='e4aa54'
LIGHT='ffd995'
BRASS='bc7c35'
DULL='925021'
SHADE='5d351e'
GREEN='286962'
RIND='17463f'
BLUE='17323a'
PITCH='272330'
RED='c13524'
GARNET='8e221a'
FELT='594332'
LIME='f3e4c5'
BACK='415554'
CENTER=66.68*Y
TILT=rot(-6.8,X)
SPINDLE=TILT@Z
FACE=18.13
HOUR=19.924
MINUTE=21.263
SMALL=18.623
SECS=V(.0,-15.74,.0)
RING=54.762
STRIKE=V(.0,54.475,.0)
TIME=(7.,13.,38.)
ANGLES=(TIME[0]*30+TIME[1]*.5,TIME[1]*6,TIME[2]*6)
def world(p):return CENTER+np.asarray(p)@TILT.T
def local(p):return (np.asarray(p)-CENTER)@TILT
def start(level):return [32,20,12][level]
@lru_cache
def surface(level):
    eye=ink.face(level)
    return lambda:Surface(paint=Pixels(eye),orm=ink.metal(level),repeat=False,rough=.44,ao=0.)
class Form(Mesh):
    def __init__(self,level):
        super().__init__()
        self.l=level
        self.width=ink.SIZE[level]
        self.finish=METAL
    def at(self,k):
        self.finish=k
        return self
    def face(self,p,c,side=None,uv=None,norm=None,smooth=None):
        if uv is None:uv=np.tile(np.array(ink.glaze(self.finish))*self.width,(len(p),1))
        super().face(p,c,side,uv,norm,smooth)
    def cap(self,row,color,direction,inked=False):
        # Weave a strip across a convex disk without the centre vertex.
        # The dial has affine coordinates, one scale in both axes.
        v=np.array(row)
        n=len(v)
        u=ink.printed(v[:,:2])*self.width if inked else None
        t=colors(color,n)
        lo,hi=0,n-1
        for j in range(n-2):
            seq=[lo,hi-1,hi]if j%2 else [lo,lo+1,hi]
            if j%2:hi-=1
            else:lo+=1
            self.face(v[seq],t[seq],side=direction,norm=direction,uv=u[seq]if inked else None)
    def stamp(self,center,axis,profile,count,bands,first=None,last=None,phase=.0,radial=False,ref=None):
        """Rows of radii and heights along a spindle. A pair of colours
        can tint a fold at a pressed return. Corners share analytic
        normals only where the roll continues round the next edge.
        """
        B=basis(axis,ref)
        vec=circle(count,phase)@B[:,:2].T
        p=np.asarray(profile,dtype=float)
        q=np.diff(p,axis=0)
        tang=q/np.linalg.norm(q,axis=1)[:,None]
        nn=tang[:,::-1]*[1.,-1.]
        rows=[center+r*vec+d*B[:,2] for r,d in profile]
        assert len(rows)==len(bands)+1
        if first:
            self.at(first[0]).cap(rows[0],first[1],-B[:,2])
        for j,(finish,c) in enumerate(bands):
            def smooth(k):
                s=nn[j]
                if 0<=k<len(nn)and s@nn[k]>.318:
                    s=unit(nn[k]+s)
                return vec*s[0]+B[:,2]*s[1]
            lo,hi=rows[j:j+2]
            u,v=smooth(j-1),smooth(j+1)
            self.at(finish)
            shades=([c]*4 if isinstance(c,str) else [c[0],c[0],c[1],c[1]])
            for a in range(count):
                b=(a+1)%count
                self.face([lo[a],lo[b],hi[b],hi[a]],shades,norm=[u[a],u[b],v[b],v[a]])
        if last:
            self.at(last[0]).cap(rows[-1],last[1],B[:,2],inked=radial)
        return rows
def drum(g):
    l=g.l
    if l==0:
        # A narrow gilded fillet over the rim and an oxidised return
        # before the printed face. No duplicate disk behind the dial.
        points=[(47.42,-22.72),(51.55,-21.69),(54.36,-17.91),
               (54.74,14.71),(54.15,19.19),(51.96,22.74),
               (50.18,23.77),(47.57,23.92),(46.35,22.7),(46.0,FACE)]
        bands=[(STEEL,(BACK,RIND)),(ENAMEL,(RIND,GREEN)),(ENAMEL,GREEN),
               (ENAMEL,(GREEN,'3c8276')),(ENAMEL,GREEN),
               (METAL,(BRASS,GOLD)),(METAL,(LIGHT,GOLD)),(METAL,(GOLD,BRASS)),
               (METAL,(DULL,SHADE))]
    elif l==1:
        points=[(49.1,-22.31),(54.7,-17.2),(54.67,17.94),
                 (51.96,23.34),(46.68,23.76),(46.,FACE)]
        bands=[(STEEL,(BACK,RIND)),(ENAMEL,GREEN),(ENAMEL,GREEN),
              (METAL,(BRASS,LIGHT)),(METAL,(DULL,SHADE))]
    else:
        points=[(53.68,-20.73),(54.91,18.63),(46.,FACE)]
        bands=[(ENAMEL,('1a4e4e','35736b')),(METAL,(GOLD,BRASS))]
    g.stamp(O,Z,points,start(l),bands,first=(STEEL,BACK),last=(PAINT,'ffffff'),radial=True)
def foot(g,sign):
    l=g.l
    a=world(V(23.22*sign,-42.43,9.17))
    b=V(33.16*sign,1.52,16.73)
    pts=[(1.93,a),(2.53,b)] if l else [(2.39,a),
          (2.73,mix(a,b,.525)),(2.134,mix(a,b,.81)),(3.22,b)]
    # Cut the shoe level on the book.
    pts.append((3.23 if not l else 2.53,b-Y*b[1]))
    rim=circle([7,5,3][l],pi/2.)@np.column_stack([X,Z]).T
    color=[DULL,GOLD,BRASS,LIGHT,FELT]if not l else[BRASS,GOLD,DULL]
    for j in range(len(pts)-1):
        lo,hi=pts[j],pts[j+1]
        g.at(METAL)
        q=local(lo[1]+rim*lo[0])
        r=local(hi[1]+rim*hi[0])
        for i in range(len(q)):
            u=[i-1,i]
            normals=rim[u]@TILT
            g.face([*q[u],*r[u[::-1]]],[color[j]]*2+[color[j+1]]*2,
                  side=normals.sum(0),norm=[*normals,*normals[::-1]])
    g.at(PAINT).cap(r,FELT,TILT.T@(-Y))
def stand(g):
    for side in [-1.,1.]:foot(g,side)
    l=g.l
    top=V(.0,-31.,-20.)
    bottom=local(V(0.,1.383,-31.09))
    if l==2:
        # A small flat tang cut on the ground plane.
        n=np.array([V(-2.,.0,-29.),V(2.,.0,-29.),V(.0,.0,-33.)])
        p=local(n)
        b=top+(p-bottom)
        for j in range(3):g.at(STEEL).face([p[j-1],p[j],b[j],b[j-1]],BRASS,side=(p[j-1]+p[j])*.5-bottom)
        g.cap(p,FELT,-Y@TILT)
        return
    g.at(STEEL).cylinder(top,bottom,(2.26,1.57),BRASS,6 if not l else 4,caps=False,smooth=True)
    p=local(V(.0,.0,-31.09))
    g.at(PAINT).cylinder(p,p+Y@TILT*2.7,(3.81,3.22),FELT,7 if not l else 5,smooth=True)
def bellaxis(s):return unit(V(s*.5114,.8593,.0))
def capbell(g,s):
    l=g.l
    pole=bellaxis(s)
    if l==0:
        profile=[(20.76,58.526),(21.44,59.77),(19.28,64.51),
                 (16.06,68.73),(11.44,72.41),(5.31,74.05)]
        bands=[(METAL,(BRASS,LIGHT)),(METAL,(LIGHT,GOLD)),(METAL,GOLD),(METAL,GOLD),(METAL,(GOLD,BRASS))]
        n=14
    elif l==1:
        profile=[(21.11,58.526),(17.27,67.879),(5.11,74.05)]
        bands=[(METAL,(LIGHT,GOLD)),(METAL,(GOLD,BRASS))]
        n=10
    else:
        profile=[(21.564,55.58),(14.122,70.51)]
        bands=[(METAL,(LIGHT,BRASS))]
        n=6
    inward=np.cross(Z,pole)*s
    g.stamp(O,pole,profile,n,bands,first=(METAL,SHADE),last=(METAL,DULL),ref=inward)
    if l<2:
        g.at(METAL).cylinder(53.69*pole,58.526*pole,2.672,DULL,6 if not l else 4,caps=False,smooth=True,ref=inward)
        g.at(METAL).cylinder(74.05*pole,77.83*pole,(3.777,2.673),GOLD,7 if not l else 4,caps=(False,True),smooth=True,ref=inward)
    else:g.at(METAL).cylinder(51.*pole,55.58*pole,4.171,DULL,3,caps=False)
def bail(g):
    l=g.l
    if l==0:
        path=[(-17.45,48.01,-15.61),(-17.93,53.13,-18.75),(-18.07,66.86,-18.63),
              (-17.78,73.89,-16.24),(-16.026,78.425,-12.21),(-12.541,82.27,-8.616),
              (-7.819,84.32,-7.01),(-3.836,84.955,-6.532)]
    elif l==1:path=[(-17.4,47.6,-16.1),(-18.1,68.4,-19.26),(-17.07,78.613,-14.214),(-10.842,83.174,-9.549)]
    else:path=[(-16.,46.,-16.1),(-17.,77.81,-21.1),(-8.,84.,-7.)]
    pts=[V(*p)for p in path]+[V(.0,85.13,-6.619)]+[V(-x,y,z)for x,y,z in path[::-1]]
    g.at(METAL).pipe(pts,[1.89,2.14,2.57][l],GOLD,[6,4,3][l],ref=Z,caps=False,smooth=True)
    if not l:
        for s in (-1,1):
            v=unit(V(s*17.45,48.01,.0))
            u=V(.0,.0,-15.32)
            g.at(METAL).cylinder(u+53.26*v,u+55.481*v,3.51,BRASS,8,smooth=True,caps=(False,True))
def head(g):
    # The hinge and sleeve sit beneath the swing of the striker.
    if g.l<2:g.at(STEEL).cylinder(V(0,50.92,0),V(0,54.95,0),3.42,DULL,7 if not g.l else 5,smooth=True,caps=(False,True))
    for s in [-1.,1.]:capbell(g,s)
    bail(g)
def mallet(g):
    l=g.l
    if l==2:return
    g.at(STEEL).cylinder(STRIKE-.571*Y,STRIKE+Y*6.341,.976,STEELCOLOUR,6 if not l else 4,smooth=True,caps=False)
    g.at(STEEL).cylinder(V(-6.634,63.68,0),V(6.634,63.68,0),3.47,STEELCOLOUR,8 if not l else 5,ref=Y,smooth=True)
STEELCOLOUR='755140'
def wing(g,s):
    # Bow of a little plate key, punched as an open loop.
    outer=[(.0,-1.815),(3.83,-3.41),(7.11,-3.72),(8.91,-2.07),
           (9.27,.61),(7.714,3.23),(5.065,3.962),(2.818,3.182),(.0,1.826)]
    inner=[(2.441,-.98),(4.001,-2.197),(6.427,-2.441),(7.706,-1.424),
            (7.84,.61),(6.892,1.87),(5.25,2.609),(3.481,1.942),(2.387,.851)]
    axis=V(5.204,.037,.0)
    def position(row,r):
        return [V(s*x,y,r)for x,y in row]
    a,b=position(outer,.633),position(outer,-.633)
    c,d=position(inner,.633),position(inner,-.633)
    for j in range(len(a)):
        if j:
            g.face([a[j-1],a[j],b[j],b[j-1]],BRASS,side=(a[j]+a[j-1])*.5-axis*V(s,1,1))
        g.face([d[j-1],d[j],c[j],c[j-1]],DULL,side=axis*V(s,1,1)-(c[j]+c[j-1])*.5)
        g.face([a[j-1],a[j],c[j],c[j-1]],GOLD,side=Z)
        g.face([b[j-1],b[j],d[j],d[j-1]],GOLD,side=-Z)
def winding(g):
    if g.l==2:return
    z=-22.72 if not g.l else -22.31
    for i,(x,y,turn)in enumerate([(-19.42,3.51,6.42),(18.84,3.71,61.3)]):
        p=V(x,y,z)
        if not g.l:g.at(METAL).cylinder(p,p-1.35*Z,(4.133,3.816),DULL,8,smooth=True,caps=(False,True))
        g.at(METAL).cylinder(p-Z*(1.35 if not g.l else 0.),p-Z*6.68,2.234,BRASS,6 if not g.l else 4,smooth=True,caps=False)
        key=Form(g.l)
        if not g.l:
            for s in (-1,1):wing(key,s)
        else:key.at(METAL).box(O,V(16.4,5.66,1.33),GOLD)
        g.put(key,p-Z*7.097,rot(turn,Z))
    if g.l:return
    # A setting knob, the small silent switch, three bright fasteners.
    g.at(METAL).cylinder(Z*z,Z*(z-4.568),2.13,DULL,6,caps=False)
    g.at(METAL).cylinder(Z*(z-4.568),Z*(z-9.135),4.637,GOLD,10,smooth=False)
    g.at(STEEL).box(V(.0,32.7,z-.736),V(16.1,4.497,1.472),BLUE,skip='Z')
    g.at(ENAMEL).box(V(-5.32,32.7,z-3.413),V(4.933,6.04,4.95),RED,skip='Z')
    for a in [36,144,278]:
        p=rot(a,Z)@V(42.92,0,z)
        g.at(METAL).cylinder(p,p-.68*Z,(2.,1.667),BRASS,6,caps=(False,True))
def stem(g):
    # A dark turned boss, a narrow collar between the hands and
    # a polished cap above them. The dial is never transparent.
    if g.l==2:return
    n=10 if not g.l else 6
    g.at(METAL).cylinder(FACE*Z,(HOUR-.364)*Z,(3.09,2.414),BRASS,n,caps=False,smooth=True)
    g.at(METAL).cylinder((HOUR+.364)*Z,(MINUTE-.372)*Z,(2.683,2.512),GOLD,n,caps=False,smooth=True)
    g.at(METAL).cylinder((MINUTE+.372)*Z,(MINUTE+1.617)*Z,(2.233,1.689),LIGHT,n,smooth=True,caps=(False,True))
    if not g.l:
        g.at(STEEL).cylinder(SECS+Z*FACE,SECS+Z*(SMALL-.232),1.558,DULL,7,smooth=True,caps=False)
        g.at(METAL).cylinder(SECS+Z*(SMALL+.232),SECS+Z*(SMALL+.816),(.884,.681),GOLD,7,smooth=True,caps=(False,True))
def slat(g,outer,t,front,edge=None,open_=()):
    # Convex outlines only. The profile runs anticlockwise.
    p=np.array([V(x,y,t)for x,y in outer])
    q=p-2*t*Z
    g.face(p,front,Z);g.face(q,edge or front,-Z)
    centre=p.mean(0)
    for j in range(len(p)):
        if j in open_:continue
        g.face([p[j-1],p[j],q[j],q[j-1]],edge or front,(p[j-1]+p[j])*.5-centre)
def hand(l,i):
    # Each hand is built pointing straight up. Place at its own
    # pinion height after setting the time.
    g=Form(l)
    thick=(.364,.372,.232)[i]
    g.at(STEEL)
    if i==2:
        slat(g,[(-.27,-3.52),(.27,-3.52),(.27,7.08),(.0,8.965),(-.27,7.08)],thick,RED,GARNET)
        return g
    if l:
        if i==0:slat(g,[(-1.9,-5.4),(1.9,-5.4),(2.49,17.72),(0.,25.73),(-2.49,17.72)],thick,PITCH)
        else:slat(g,[(-1.36,-6.3),(1.36,-6.3),(1.21,32.17),(0.,40.83),(-1.21,32.17)],thick,BLUE)
        return g
    # A small spade with a diamond of daylight, and a longer spear.
    left=[(-2.48,-6.54),(-1.18,-2.54),(-1.12,8.619),(-1.223,11.82),(-3.429,16.2),
          (-3.717,18.27),(-2.315,20.71),(-.957,22.47),(-.247,25.26)] if i==0 else [
          (-1.867,-7.71),(-1.171,-4.98),(-.874,17.43),(-1.566,26.57),(-1.776,31.793),(-.173,40.641)]
    face=PITCH if i==0 else BLUE
    for j in range(1,len(left)):
        pair=left[j-1:j+1]
        outer=[*pair,*[(-x,y)for x,y in pair[::-1]]]
        if i==0 and j in (4,5,6):
            height=[11.82,16.2,18.27,20.71]
            width=[.0,1.225,1.15,.0]
            inn=[(width[j-4],height[j-4]),(width[j-3],height[j-3])]
            for s in (-1.,1.):
                side=[(s*abs(x),y)for x,y in pair+inn[::-1]]
                slat(g,side,thick,face,BLACKBODY,(0,2))
        elif i==0 and j in (3,7):
            # Carry the centre vertex of each tip of the pierced eye
            # through the adjacent bar. No T junction at the tips.
            x,y=pair[0];u,v=pair[1]
            tip=V(.0,v if j==3 else y,.0)
            A,B,C,D=[V(p,q,.0)for p,q in outer]
            for part in ([(A,B,tip),(A,tip,D),(tip,C,D)] if j==3
                        else [(A,B,tip),(tip,B,C),(tip,C,D)]):
                vtx=np.array(part)
                g.face(vtx+thick*Z,face,side=Z)
                g.face(vtx-thick*Z,BLACKBODY,side=-Z)
            for a,b,side in [(A,B,-X),(C,D,X)]:
                g.face([a+thick*Z,b+thick*Z,b-thick*Z,a-thick*Z],BLACKBODY,side=side)
        else:
            open_=[0,2]
            if j==1:open_.remove(0)
            if j==len(left)-1:open_.remove(2)
            slat(g,outer,thick,face,BLACKBODY,open_)
    return g
BLACKBODY='151c21'
def fixed(level):
    g=Form(level)
    drum(g)
    head(g)
    winding(g)
    stand(g)
    stem(g)
    return g
