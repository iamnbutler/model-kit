"""Transverse cast-iron rib. A rolled outer lip, a hollow backed
moulding and a narrow line of old brass. The whole section sweeps
down onto the two wall plates, closing on the horizontal at each foot.
"""
from lanternarc import *
NAME='lb-gallery-rib'
def cross(l):
    if l==2:return [(.0,HALF,ALGAE),(DEPTH,HALF,IRON)]
    if l==1:return [(.0,HALF,COPPER),(51.,HALF,ALGAE),(54.,39.,GRAPHITE),
                     (168.,39.,IRON),(174.,HALF,MOSS),(DEPTH,HALF,COPPER)]
    return [(.0,51.,COPPER),(5.,HALF,GREY),(17.,HALF,COPPER),
      (19.,48.,GRAPHITE),(31.,48.,LEAD),(34.,HALF,GREY),
      (46.,HALF,IRON),(51.,33.,DEEP),(57.,25.,GRAPHITE),
      (73.,25.,IRON),(78.,16.,MOSS),(151.,16.,COPPER),
      (156.,23.,GRAPHITE),(162.,23.,GOLD),(166.,26.,GILT),
      (176.,26.,ALGAE),(181.,34.,DEEP),(185.,48.,IRON),
      (193.,HALF,LEAD),(207.,HALF,COPPER),(210.,51.,BAND),
      (216.,51.,GILT),(219.,HALF,GREY),(222.,HALF,ALGAE),(DEPTH,52.,LIGHT)]
def contour(l):
    p=cross(l)
    steps=p+[(r,-z,c)for r,z,c in reversed(p)]
    q=Polygon([v[:2]for v in steps])
    assert q.is_valid
    return steps,q
def build(l=0):
    m=shell()
    steps,cap=contour(l)
    for sign in [-1.,1.]:
        for tri in constrained_delaunay_triangles(cap).geoms:
            p=[point(spring(sign,r),z)for r,z in list(tri.exterior.coords)[:-1]]
            m.face(p,GRAPHITE,-Y)
    prev=None
    for k in range(-1,SECTIONS+2):
        nxt=np.array([point(skin(k,r),z)for r,z,ink in steps])
        if prev is not None:
            travel=unit(skin(k,DEPTH*.5)-skin(k-1,DEPTH*.5))
            inside=V(travel[1],-travel[0],.0)
            for a,(r,z,col)in enumerate(steps):
                b=(a+1)%len(steps)
                h,t,ink=steps[b]
                # Clockwise around the section (radial depth, Z).
                out=inside*(z-t)+Z*(h-r)
                if z==t:shade=(col if r>h else ink)
                elif r==h:shade=GRAPHITE if h else LEAD
                else:shade=ink if h>r else col
                m.face([prev[a],nxt[a],nxt[b],prev[b]],shade,out)
        prev=nxt
    return m
def make(add):
    add('gallery-rib','Gallery rib','Architecture',
       'gallery iron arch vault roof span glasshouse truss beam hall rib archway glazed steel',
       'A segmental iron rib for an 8.784 m clear opening. The origin lies between the two feet on top of the walls. The next rib stands 1.464 m along Z.',
       build,(19.,12.),summary='Two rolled flanges on a continuous web. The raised bands catch the light around the whole span.',
       base=('near','Close'),states=[('room','Room','Both lips on a solid web.',lambda:build(1)),
       ('distant','Distance','A four-sided section on the same bearings.',lambda:build(2))])
