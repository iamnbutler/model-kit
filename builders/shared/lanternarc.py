"""Daylight over a gallery, arcade or winter garden.
One transverse section is the dimensional reference for all pieces.
X along the span, Z along the ridge. The bearing is the centre of
the opening on the wall plate. Author in mm, export in metres.
"""
from math import pi,tau,sin,cos,atan
from mesh import X,Y,Z,V,Mesh,unit,tint,blend,rgb
from finishset import Finishes,clear
from build import part
from functools import lru_cache
from shapely import Polygon,LineString,Point,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import numpy as np
BAY=1464.
OPEN=BAY*3.
WALL=244.
HEEL=OPEN+12.
OUTER=OPEN+WALL-12.
A=4609.
RISING=2044.
EAVE=356.
SECTIONS=16
R=(A*A+RISING*RISING)/(2.*RISING)
PHI=2.*atan(RISING/A)
C=V(0.,EAVE+RISING-R)
STEP=2.*PHI/SECTIONS
DEPTH=226.
HALF=56.
RUN=BAY*.5-HALF
GABLE=WALL-HALF
STATES=['near','room','distant']
TRACES=[None,'room','distant']
# Graphite green joinery, pale oxide in the weather, a bright line
# on the rolled edge and a worn band of gilding in the springing.
GRAPHITE='1f383a'
DEEP='213b3b'
IRON='30504b'
COPPER='447062'
LEAD='526964'
GREY='60827a'
LIGHT='729086'
VERDE='639483'
ALGAE='3c6659'
PEARL='85978b'
BAND='bb854a'
GILT='ebbf75'
GOLD='daa258'
MOSS='405a50'
BRONZE='785135'
CREAM='e7d6b1'
ENAMEL='15423f'
MATT='314645'
MILK='efefdc'
def tangent(a):return V(cos(a),-sin(a))
def spoke(a):return V(sin(a),cos(a))
def angle(j):return (j-SECTIONS*.5)*STEP
def arc(j,d=.0):return C+(R-d)*spoke(angle(j))
def rim(d=.0):return np.array([arc(i,d)for i in range(SECTIONS+1)])
def spring(sign,d=.0,h=.0):
    end=arc(SECTIONS if sign>0 else 0,d)
    foot=V(sign*(OUTER+(HEEL-OUTER)*d/DEPTH),.0)
    return foot+(end-foot)*(h/end[1])
def skin(j,d):
    if j in (-1,SECTIONS+1):return spring(-1 if j<0 else 1,d)
    return arc(j,d)
def vault(d=.0):return np.array([skin(j,d)for j in range(-1,SECTIONS+2)])
def sill(h):return float(spring(1,DEPTH,h)[0])
def track(x,d=DEPTH):
    row=rim(d)
    assert abs(x)<row[-1,0]+.000001
    return float(np.interp(x,row[:,0],row[:,1]))
def chord(j,t,d=.0):
    # Distance measured along the outer line. Keeping the fraction
    # fixes the mitre at each end through a change of radial depth.
    h=arc(j,d)
    w=arc(j+1,d)
    a=t/(2.*R*sin(STEP*.5))
    return h+a*(w-h)
def point(q,z):return V(q[0],q[1],z)*.001
def shell(glass=False):
    metal=dict(name='Painted iron',pbrMetallicRoughness=dict(metallicFactor=.236,roughnessFactor=.483))
    if glass:return Finishes(metal,rough=.492,metal=.226)
    return Mesh(rough=.492,metal=.226)
def solid(q,eps=.000009):
    if q.geom_type in ('MultiPolygon','GeometryCollection'):
        for item in q.geoms:yield from solid(item,eps)
    elif q.geom_type=='Polygon'and q.area>eps:yield orient(q,1.)
def face(m,shape,z,c,sign=1.,lift=point):
    for a in solid(shape):
        for b in constrained_delaunay_triangles(a).geoms:
            t=[lift(p,z)for p in list(b.exterior.coords)[:-1]]
            m.face(t,c,Z*sign)
def course(m,shape,lo,hi,tone,dark=None,pale=None,side=None):
    # The rings come wound so the solid always stays to the left.
    # Flat and pierced parts use the same closed return.
    assert hi>lo and shape.is_valid
    if not dark:dark=tone
    if not pale:pale=tone
    for a in solid(shape):
        face(m,a,lo,tone,-1.)
        face(m,a,hi,tone)
        for loop in [a.exterior,*a.interiors]:
            line=np.array(loop.coords)
            for p,q in zip(line,line[1:]):
                dx,dy=q-p
                direction=unit(V(dy,-dx,.0))
                base=side if side else dark if dx>0. else pale
                m.face([point(p,lo),point(q,lo),point(q,hi),point(p,hi)],base,direction)
def bead(m,x,y,z,r,z1,tones,n=8):
    # Two sloped shoulders leave a small octagonal bright centre.
    base,side,cap=tones
    a=tau*(np.arange(n)+.5)/n
    def ring(w,d):return np.array([V(x+w*sin(t),y+w*cos(t),d)*.001 for t in a])
    lo=ring(r,z)
    h=ring(r*.88,z+.511*(z1-z))
    p=ring(r*.492,z1)
    d=1. if z1>z else -1.
    m.face(lo,base,-Z*d)
    for j,k,colour in [(lo,h,base),(h,p,side)]:
        for i in range(n):
            w=(i+1)%n
            toward=np.array([j[i,0]+j[w,0]-x*.002,j[i,1]+j[w,1]-y*.002,.0])
            m.face([j[i],j[w],k[w],k[i]],colour,toward)
    m.face(p,cap,Z*d)
def crystal(m,amount=.935,frost=.124):
    m.next_material(clear('Wavy glass',1.511,frost,amount,.0046,(.681,.882,.872),.087))
def rimlight():
    return dict(name='Opal',pbrMetallicRoughness=dict(roughnessFactor=.341,metallicFactor=.0),
           emissiveFactor=[.483,.399,.262])
def cm(x):return float(x*.001)
