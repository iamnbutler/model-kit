"""Distance mesh for the whole stack of cut ash, without a frame.

Project all six sides of the individual splits into one atlas.
Fit a common upper edge to the front, back and top. The support
planes stay fixed. No scene shadows, rack or sky on the timber.
"""
from mesh import Mesh,EmbreeScene,TriangleMesh,rot,V,X,Y,Z,unit,O
from finish import Pixels
from PIL import Image
from projectors import project
from functools import lru_cache
import numpy as np
from shapely import Polygon,MultiPoint,LineString
from shapely.ops import unary_union
from billet import billet,g
from rickload import fixed,OUTLINE
from loghouse import WIDTH

NAME='lb-'+OUTLINE
W=.001*WIDTH*.5
H=.743
D=.214
RATIO=1.
PANELS=[
 (X,Y,Z,W,H,6.,6.,168.,118.),
 (-X,Y,-Z,W,H,6.,136.,168.,118.),
 (-Z,Y,X,D,H,186.,6.,64.,118.),
 (Z,Y,-X,D,H,186.,136.,64.,118.),
 (X,-Z,Y,W,D,6.,266.,116.,48.),
 (X,Z,-Y,W,D,134.,266.,116.,48.)]
@lru_cache
def material():
    return [billet(i)for i in range(3)]
@lru_cache
def sheets():
    atlas=Image.new('RGB',(3*512,512))
    for i in range(3):
        atlas.paste(g.sheet(i,0)[0].convert('RGB'),(i*512,0))
    return Pixels(atlas)
def pile(rows):
    m=Mesh(paint=sheets())
    for i,x,y,z,a in rows:
        part=Mesh().put(material()[i],V(x,y,z)*.001,rot(a,Z))
        for p,c,u,n,t,s in part.faces:
            m.faces.append((p,c,u+V(i*512.,.0),n,t,s))
    return m
def coat(rows):
    m=pile(rows)
    atlas=Image.new('RGB',(256,320),'#493225')
    for i,(x,y,z,r,h,a,b,w,t) in enumerate(PANELS):
        view=Mesh(paint=m.paint).put(m,R=np.stack([x,y,z]))
        q=project(view,(-r,.0 if i<4 else -h,r,h),res=(int(w),int(t)),fill='513927',q=3,relief=.142)
        px=np.asarray(q.image().convert('RGB'))
        padded=np.pad(px,[(6,6),(6,6),(0,0)],mode='edge')
        atlas.paste(Image.fromarray(padded),(int(a-6),int(b-6)))
    return atlas.quantize(94,dither=Image.Dither.NONE)
def skyline(rows):
    clouds=[]
    for i,x,y,z,a in rows:
        p=material()[i].arrays()[0]@rot(a,Z).T+V(x,y,z)*.001
        clouds.append(MultiPoint(p[:,:2]).convex_hull)
    body=unary_union(clouds)
    # The bearing surface of each post and the last log touching
    # it give the two ends. Fit a small number of straight ridges.
    source=np.linspace(-W+.00001,W-.00001,269)
    y=np.array([body.intersection(LineString([(x,-.01),(x,H+.08)])).bounds[3]for x in source])
    ok=np.flatnonzero(np.isfinite(y))
    y=np.interp(np.arange(len(y)),ok,y[ok])
    from scipy.ndimage import gaussian_filter1d
    goal=gaussian_filter1d(y,3.167)
    goal=np.maximum(goal,.109)
    nodes=[0,len(source)-1]
    for k in range(7):
        u=np.interp(source,source[nodes],goal[nodes])
        d=abs(u-goal)
        q=int(np.argmax(d))
        if d[q]<.018:break
        nodes.append(q)
        nodes.sort()
    source[0]=-W+.000005;source[-1]=W-.000005
    next=np.interp(source,source[nodes],goal[nodes])
    print('skyline',len(nodes),'dev mm',np.round(np.quantile(abs(next-y),[.5,.9,.99,1.])*1.e3,3))
    assert np.all(goal[nodes]<H)
    return np.column_stack([source[nodes],goal[nodes]])
def makebody(rows):
    out=Mesh(rough=.789,paint=Pixels(coat(rows)))
    line=skyline(rows)
    def face(pts,i):
        x,y,z,r,h,a,b,w,t=PANELS[i]
        p=np.array(pts)
        u=(.5+.5*(p@x/r))
        v=(1.-p@y/h)*(1. if i<4 else .5)
        out.face(p,'ffffff',z,uv=np.column_stack([a+w*u,b+t*v]))
    def rail(row):return np.array([V(row[0],y,z)for z,y in [(D,.0),(D,row[1]),(-D,row[1]),(-D,.0)]])
    last=rail(line[0])
    face(last,3)
    for row in line[1:]:
        high=rail(row)
        for j,k in enumerate([0,4,1,5]):
            u=(j+1)%4
            face([last[j],high[j],high[u],last[u]],k)
        last=high
    face(last,2)
    return out
def flat():return makebody(fixed())
def make(add):
    add(OUTLINE,'Banked ash','Materials',
       'stacked ash silhouette firewood log fire fuel woodpile rick wood stack winter distance',
       'A row of split ash on a single solid bearer. Width 1.088 m. Stand the centred pivot on the floor of a rack, with either cut face towards the lane.',
       flat,(35.,22.),summary='A light mesh for a whole stack in the distance. A broken ridge follows the top logs. A small atlas carries the grain on all six sides.')
