"""The outside of the glazed arcade as one opaque model.

Use the same opening and bearing points as the four fitted bays.
At intermediate distances the five transverse ribs stand proud of
the panes. At street distances the enamel carries the full pattern.
The underside is closed. Keep it above exterior walls.
"""
from lightprint import *
NAME='lb-opal-vault'
STATES=['street','distant','horizon']
def steps(l):
    yield ZMIN,.0
    if l==0:
        for i in range(4):
            q=i*BAY
            yield q+49.,.0
            yield q+63.,41.
            yield q+BAY-63.,41.
            yield q+BAY-49.,.0
    yield ZMAX,.0
def contour(l,d):
    a=[(spring(-1,.0),L)]
    a+=[(arc(j,d),float(j))for j in range(0,SECTIONS+1,2 if l==2 else 1)]
    a.append((spring(1,.0),U))
    return a
def build(l=0):
    m=Mesh(rough=.488,metal=.173,paint=Pixels(chart(l)))
    ratio=SIZES[l][0]/512.
    old=None
    for z,d in steps(l):
        q=contour(l,d)
        ring=np.array([point(p,z)for p,k in q])
        uv=np.array([overhead((k,z))for p,k in q])*ratio
        if old is None or z==ZMAX:
            # A fan from one corner stays within the convex light.
            cap=np.array([front(p)for p,k in q])*ratio
            m.face(ring,'ffffff',-Z if z<.0 else Z,uv=cap)
        if old is not None:
            prev,u,a=old
            for j in range(len(q)-1):
                next0=j+1
                p=[prev[j],prev[next0],ring[next0],ring[j]]
                t=np.array([u[j],u[next0],uv[next0],uv[j]])
                edge=prev[next0]-prev[j]
                out=V(-edge[1],edge[0],.0)
                if j in (0,len(q)-2):
                    # Only these two returns can twist. The flat
                    # bearing is fixed while the outer sheet rises.
                    for f in ([0,1,2],[0,2,3]):
                        m.face(np.array(p)[f],'ffffff',out,uv=t[f])
                else:m.face(p,'ffffff',out,uv=t)
            # A ribbon on the underside, between the feet.
            p=[prev[0],prev[-1],ring[-1],ring[0]]
            t=ratio*np.array([V(8.,143.+(v-ZMIN)*.0009)+X[:2]*w for w,v in [(0,a),(486,a),(486,z),(0,z)]])
            m.face(p,'455654',-Y,uv=t)
        old=ring,uv,z
    return m
def make(add):
    add('opal-vault','Opal vault','Architecture',
        'roof glass iron arcade greenhouse glasshouse vault atrium barrel arch distance skyline building',
        'A closed four-bay glass roof for exterior views. Span 8.784 m between 244 mm walls. The pivot is at the inner face of the first end wall. The ridge runs along positive Z.',
        build,(23.,18.),summary='One colour map and one material. Five raised ribs and the same bearing points as the winter arcade.',
        base=('street','Street'),states=[
          ('distant','Distance','Five dark bars across the two banks of glass. Smooth outer surface.',lambda:build(1)),
          ('horizon','Horizon','An eight-sided arch and a small colour chart.',lambda:build(2))])
