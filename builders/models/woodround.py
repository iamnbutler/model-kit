"""The chopping round. Lay on the centre of the foot.
Keep the top 570 mm up at every distance. A stopped wedge to the
right of the pith receives a hatchet. The hollow goes into the mesh.
Outside the cut there is a real flat for turning billets on end.
"""
from mesh import V,X,Y,Z,unit,tint,rgb
import numpy as np
from math import pi,tau,cos,sin
from shapely import Polygon,constrained_delaunay_triangles
from functools import lru_cache
from pollard import blank,H,U,cap,rind
NAME='lb-ash-chopping-round'
DEPTH=19.2
LIP=4.122
TOE=.672
LENGTH=56.41
STEP=(LIP-TOE)/DEPTH
WALL=[24,14,9]
DARK='704735'
def notch(r,y,d):
    return np.array([V(U+x*r,H-y,z*d)for x,z in ((-1,-1),(-1,1),(1,1),(1,-1))])
def opening():return notch(LIP,.0,LENGTH)
def lower():return notch(TOE,DEPTH,LENGTH-.592)
def bands(l):
    n=WALL[l]
    rows=[(.0,.947), (13.5,1.),(98.,.997),(261.,.943),(476.,.968),(547.,.975),(563.,.934),(H,.878)]
    use=[[0,1,2,3,4,5,6,7],[0,2,5,7],[0,5,7]][l]
    result=[]
    for j in use:
        h,s=rows[j]
        p=[]
        for i in range(n):
            a=i/n*tau
            v=h/H
            # A little flattening to one side, a leaning trunk and a
            # patch of torn bark. No identical pairs of radial cuts.
            b=a+.034*cos(a*4.+.127)+.037*sin(2.3*v)*cos(a*3.)
            rho=s*(225.+6.157*cos(a*4.)+3.716*sin(a*7.)+4.17*cos(a*9.+v))
            lobe=21.7*(1.-v)**3.17*max(.0,sin(5.*a-.871))**1.69
            ring=12.3*max(.0,cos(a*3.-.763))**3.73
            r=rho+lobe+ring-2.18*cos(1.931*i+.661*j)
            factor=.0 if j in (0,7)else(5.17 if j in(1,6)else 12.721)
            scuff=6.718*max(.0,cos(a*5.-.393))**3.21
            y=h+factor*cos(a*3.+.628*j)-(scuff if j==6 else .0)
            x=r*sin(b)-8.671*(v-.45)
            z=-r*cos(b)*.927-2.748*sin(v*5.738)
            p.append(V(x,y,z))
        result.append(np.array(p))
    return result
def build(l=0):
    m=blank(l)
    hoops=bands(l)
    n=WALL[l]
    for k,(lo,hi)in enumerate(zip(hoops,hoops[1:])):
        end=k==len(hoops)-2
        stem=not end and k>0
        for j in range(n):
            a=(j+1)%n
            patch=np.array([lo[j],lo[a],hi[a],hi[j]])
            normal=patch.mean(0)
            normal[1]=.0
            rim=tint('b39271' if l==2 else 'fbe6c1',.939+.054*cos(2.758*j))
            c=tint(('74604b'if l==2 else'fffdf8'),.919+.081*cos(1.87*j+.27*k))
            d=tint(c,.83)if k==0 else c
            ink=[d,d,rim if end else c,rim if end else c]
            uv=[rind(i/n,p,l)for p,i in zip(patch,[j,j+1,j+1,j])]
            m.face(patch*.001,ink,normal,uv=uv,smooth='bark'if stem else None)
    for s,p in enumerate([hoops[0],hoops[-1]]):
        border=Polygon(p[:,::2],[opening()[:,::2]]if s else [])
        assert border.is_valid
        col=('c69d71'if l==2 else'fff8ee')if s else ('947557'if l==2 else'dbc7af')
        faces=constrained_delaunay_triangles(border)
        for region in faces.geoms:
            q=[V(x,H*s,z)for x,z in list(region.exterior.coords)[:-1]]
            m.face(np.array(q)*.001,col,Y*(2*s-1),uv=[cap(v,l)for v in q])
    upper=opening()
    bottom=lower()
    for j in range(4):
        k=(j+1)%4
        p=np.array([upper[j],upper[k],bottom[k],bottom[j]])
        toward=V(U,H,.0)-p[:2].mean(0)
        m.face(p*.001,['ce9b68','ce9b68','543628','543628'],toward,uv=[cap(t,l)for t in p])
    m.face(bottom*.001,'43291c',Y,uv=[cap(t,l)for t in bottom])
    return m
def make(add):
    add(NAME[3:],'Ash chopping round','Equipment',
        'wood endgrain block axe chopping stump firewood outdoor garden bark ring split saw',
        'The base is on the ground. The flat top is 570 mm high. A 19.2 mm deep cut runs along Z, 125 mm to the right of centre. Seat a hatchet at X 125 and Y 550.8 mm.',
        build,(34.,35.),summary='A hewn ash block with rings and checks in the work face, lichen along the bark and one deep incision.',
        states=[('room','Room','Same foot and working cut, with a smaller bark map.',lambda:build(1)),
          ('distant','Distance','Vertex colour with a continuous incised top.',lambda:build(2))],
        base=('near','Close'))
