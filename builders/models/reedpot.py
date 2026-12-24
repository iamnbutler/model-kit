"""A glazed jardinière on a stem, made as a single indexed skin.
The soil and empty states have a common upper lip. In the planted
versions the soil closes the vessel just below the lip. There is
no second volume, cap below the compost, or hidden inner vessel.
"""
import greenwash as glaze
from greenwash import RIM,COPPER,INK,BISCUIT,BRASS,PEACOCK
from mesh import V,Y,cos,sin,tau,tint,blend
from functools import lru_cache
import numpy as np
NAME='lb-reed-jardiniere'
STATES=['soil','room','lane','distant','empty']
SOIL=.515
HEIGHT=.561
INSIDE=183.7
SEGMENTS=[24,16,16,8]
# y, outer radius, modulation, surface on the strip above this line,
# smooth run above this line, visible up to distance level
OUTER=[
    (.0,128.,.0,BISCUIT,0,3),
    (7.1,147.,.0,COPPER,1,1),
    (19.,151.,.0,INK,1,2),
    (28.,145.,.0,BRASS,0,0),
    (32.,137.,.0,None,2,2),
    (54.,129.,3.,None,2,0),
    (92.,88.,7.,None,2,1),
    (116.,71.,4.,None,2,0),
    (142.,68.,.0,RIM,0,3),
    (146.,82.,.0,COPPER,3,0),
    (158.,87.,.0,BRASS,3,1),
    (166.,84.,.0,COPPER,3,0),
    (173.,68.,.0,None,4,1),
    (218.,78.,4.,None,4,0),
    (243.,98.,5.7,None,4,2),
    (267.,136.,6.,None,4,1),
    (279.,148.,1.,INK,0,0),
    (287.,154.,.0,BRASS,0,1),
    (292.,154.,.0,None,0,2),
    (297.,146.,1.,None,5,0),
    (331.,169.,3.8,None,5,3),
    (368.,192.,5.1,None,5,1),
    (428.,217.,5.9,None,5,0),
    (464.,219.,5.1,None,5,2),
    (487.,213.,3.,None,5,1),
    (514.,198.,.0,INK,0,3),
    (523.,198.,.0,BRASS,0,1),
    (529.,214.,.0,PEACOCK,6,1),
    (537.,226.,.0,PEACOCK,6,0),
    (549.,226.,.0,COPPER,6,2),
    (555.,217.,.0,BRASS,6,0),
    (561.,208.,.0,COPPER,0,3),
    (561.,193.,.0,INK,0,1),
    (553.,INSIDE,.0,PEACOCK,7,2),
    (533.,180.6,.0,PEACOCK,7,0),
    (515.,182.,.0,PEACOCK,7,3)]
EMPTY=[
   (479.,194.2,.0,PEACOCK,7,0),(445.,199.71,2.2,PEACOCK,7,0),
   (402.,189.2,3.,PEACOCK,7,0),(358.,166.1,1.3,PEACOCK,7,0),
   (334.,149.6,.0,PEACOCK,7,0),(319.,128.1,.0,PEACOCK,7,0)]
def outline(n,y,r,m):
    a=tau*np.arange(n)/n
    g=r-m*np.cos(a*8.)
    return np.column_stack([np.sin(a)*g,np.full(n,y),np.cos(a)*g])
def strip(m,l,a,b,n,pr,step,scale):
    y,r,delta,label,smooth,end=a
    w,r2,delta2=b[:3]
    # Distant strips that span more than one moulding have the
    # same stoneware finish as the rest of their body.
    if l>=1 and w-y>27.:label=None
    if l>=2 and label is not None and w-y>13. and w<533.:label=None
    if l>=2 and (w==561. or w==19.):label=COPPER
    if l==3 and y==514.:label=RIM
    if l==3 and y==428.:label=None
    if l>=2 and w==515.:label=PEACOCK
    for i in range(n):
        j=(i+1)%n
        p=np.array([pr[i],pr[j],step[j],step[i]])*.001
        k=n//8
        t=(i%k)/k
        u=t+1./k
        if label is None:
            uv=[glaze.panel(v,h)for v,h in [(t,y),(u,y),(u,w),(t,w)]]
        else:uv=[glaze.swatch(label,v,h)for v,h in [(t,.0),(u,.0),(u,1.),(t,1.)]]
        bias=.965+.026*cos((i//k)*1.737+.613)+.008*sin(.126*y)
        if l>=2 and label==BRASS:bias=1.144
        if y>=515. and w<515.:bias*=.863
        m.face(p,tint('fffef7',bias),uv=uv*scale,smooth=('pot',smooth)if smooth else None)
def cap(m,l,ring,up,soil,scale):
    r=np.linalg.norm(ring[0,::2])
    d=ring[:,::2]/r
    v=PEACOCK if up else BISCUIT
    uv=[glaze.earth(x,z) if soil else glaze.swatch(v,.5+.424*x,.5+.415*z)for x,z in d]
    m.face(ring*.001,'fff8f2'if soil else 'fbf6ee',Y if up else -Y,uv=uv*scale)
@lru_cache
def build(l=0,empty=False):
    assert not empty or l==0
    m=glaze.vessel(l)
    visible=[
       [0,1,2,4,6,8,9,10,12,14,15,16,17,18,19,20,21,22,23,24,25,26,27,29,30,31,32,33,35],
       [0,2,4,6,8,10,12,15,17,20,22,23,25,27,29,31,33,35],
       [0,2,8,15,22,23,25,29,31,35],
       [0,2,8,15,22,25,31,35]][l]
    seq=[OUTER[j]for j in visible]+(EMPTY if empty else [])
    n=SEGMENTS[l]
    scale=np.array(glaze.SIZES[l])/glaze.SIZE
    loop=[outline(n,*q[:3])for q in seq]
    for a,b,p,q in zip(seq,seq[1:],loop,loop[1:]):
        strip(m,l,a,b,n,p,q,scale)
    cap(m,l,loop[0],False,False,scale)
    cap(m,l,loop[-1],True,not empty,scale)
    return m
def make(add):
    add(NAME[3:],'Reed jardinière','Garden',
      'jardiniere planter glaze green pot garden houseplant standing bowl stoneware ceramic soil pedestal leaf reed',
      'A tall stoneware plant bowl with an impressed reed motif and a rolled lip. Origin under the pedestal. Set the roots at 515 mm. The open throat is 361 mm wide.',
      lambda:build(0),(18.,16.),summary='A deep green glaze with amber slip. Choose filled for planting or empty to work inside the bowl.',
      base=('soil','Soil'),
      states=[('room','Room','Soil and a slimmed-down foot.',lambda:build(1)),
              ('lane','Lane','Fewer sides and a small colour chart.',lambda:build(2)),
              ('distant','Distance','One sector per reed.',lambda:build(3)),
              ('empty','Empty','Fired and glazed down to the bottom.',lambda:build(0,True))])
