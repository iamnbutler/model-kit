"""Close the underside and head of recessed projections in a cut wall."""
from mesh import *
def close(m,pts,y0,y1):
    # A triangular return viewed from the wall's outside can show the
    # exposed interior at eye level if either rail stops at the reveal.
    for i,(y,d) in enumerate([(y0,-1),(y1,1)]):
        top=m.paint.image().size[1]-2
        for (x,z),(u,w) in zip(pts,pts[1:]):
            if z==w==0:continue
            p=[(x,y,z),(u,y,w)]
            if w:p+=[(u,y,0)]
            if z:p+=[(x,y,0)]
            if z*w<0:
                # Split a sign change at the outer face.
                v=x-z/(w-z)*(u-x)
                groups=[[p[0],(v,y,0),p[3]],[(v,y,0),p[1],p[2]]]
            else:groups=[p]
            for a in groups:
                sg=np.sign(a[0][2]+a[1][2])
                m.face(a,'503932',sg*d*Y,uv=[(1,top if d==-1 else 1)]*len(a))
    for x,z,t in [(*pts[0],-1),(*pts[-1],1)]:
        if not z:continue
        m.face([(x,y0,z),(x,y0,0),(x,y1,0),(x,y1,z)],'633726',X*t,uv=[(1,1)]*4)
    return m
