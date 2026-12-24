"""Winter bed. A single solid includes the loam. The working
plane at 216 mm above the ground reaches to the inside arris at
every distance. The lower brickwork steps back from the top course.
"""
from mesh import V,X,Y,Z,rect,tint,rgb,unit
from silt import colored,TOP,RATIO,BW,W,H
from functools import lru_cache
import numpy as np
WIDTH=2.912
DEPTH=.416
INNER=.067
CAP=.264
SOIL=.216
NAME='lb-brick-raised-bed'
def path(l):
    if l==2:return [(.0,.0,'855543'),(.0,CAP,'975844'),(INNER,CAP,'ba8061'),(INNER,SOIL,'694534')]
    if l==1:return [(.004,.0,'bbb4ab'),(.004,.194,'ffffff'),
       (.0,.198,'c5c4c2'),(.0,CAP,'ffffff'),(INNER,CAP,'faf3e8'),(INNER,SOIL,'c1b7a7')]
    return [(.007,.0,'b9b29f'),(.007,.191,'ffffff'),(.006,.194,'e0d2cb'),
       (.001,.195,'a9988a'),(.0,.199,'faf2ee'),(.0,.258,'fffafb'),
       (.003,CAP-.002,'ffffff'),(.006,CAP,'fff7e4'),
       (INNER-.005,CAP,'fff6e4'),(INNER,CAP-.006,'ffffff'),(INNER,SOIL,'a19688')]
def loop(d,y):
    return np.array([(x,y,z)for x,z in rect(WIDTH-2*d,DEPTH-2*d)])
def build(l=0):
    m=colored(l)
    ratio=320/W if l==1 else 1.
    section=path(l)
    def uv(x,y):return V(x,y)*ratio if l<2 else None
    def cap(top=True):
        ps=loop(INNER if top else section[0][0],SOIL if top else .0)
        col=('ffffff'if l<2 else '503e2e')if top else '594337'
        m.face(ps,col,Y if top else -Y,uv=[uv(x*RATIO+W*.5,192.-z*RATIO)for x,y,z in ps]if l<2 else None)
    cap()
    cap(False)
    for (a,h,c),(b,j,d)in zip(section,section[1:]):
        p=loop(a,h)
        q=loop(b,j)
        for n,N in enumerate([-Z,X,Z,-X]):
            u=(n+1)%4
            ps=np.array([p[n],p[u],q[u],q[n]])
            # Top faces use the same joint line as the outside.
            # Pick width from the end of the stretchers for the return.
            coords=None
            if l<2:
                panel=h>=.258 and j>=.258
                inside=a>=INNER-1.e-7 and b>=INNER-1.e-7
                def coord(s,t,k):
                    if panel:y=TOP-(s-(.006 if h<.262 else .0))*RATIO
                    elif inside:y=TOP+(CAP-t)*RATIO
                    else:y=TOP+(CAP-t)*RATIO+(.689 if k in (0,1) and t==j else .0)
                    return uv(W*.5+RATIO*ps[k,2 if n%2 else 0]+([BW,-3*BW][n//2]*RATIO if n%2 else 0.),y)
                coords=[coord(a,h,0),coord(a,h,1),coord(b,j,2),coord(b,j,3)]
            m.face(ps,[c,c,d,d],(j-h)*N+(b-a)*Y,uv=coords)
    return m
def make(add):
    add('brick-raised-bed','Low raised bed of clay brick','Architecture',
       'garden raised bed brick masonry planter vegetables soil garden brickwork ground wall planting',
       'Four courses of clay brick with a rolled coping and winter loam. Set on ground level. Plant 216 mm above the pivot in a 2.778 m by 282 mm bed.',
       build,(23.,26.),summary='A narrow run of brick with a band of damp soil below the rounded coping. The 216 mm planting height stays fixed.',
       states=[('room','Bundled brickwork','Small facing sheet and three ledges.',lambda:build(1)),
               ('distant','Across the lane','Clay and soil in one silhouette.',lambda:build(2))])
