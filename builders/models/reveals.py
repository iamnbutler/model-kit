"""Honey lime instead of a flat wall. A through aperture is defined
by its clear opening. Both faces are turned in at the corners. The sill
and threshold still meet a true level bearing surface.
"""
from ochre import sandstone,PITCH
from mesh import *
from build import part
from casement import WIDTH,HIGH
BLOCK=1.464
SPAN=2*BLOCK
H=2.928
THICK=.244
WELLS={'light':(-WIDTH*.5,.328,WIDTH*.5,.328+HIGH),
       'entry':(-1.293,0,-.077,2.368),
       'sidelight':(.416,.674,1.252,2.204)}
def grid(lo,hi,n,axes):
    marks=sorted(set([lo,hi]+[k for k in axes if lo<k<hi]))
    if not n:return np.array(marks)
    p=[lo]
    for a,b in zip(marks,marks[1:]):
        slices=max(1,int(round((b-a)/n)))
        for k in range(1,slices):p.append(a+(b-a)*k/slices)
        p.append(b)
    return np.array(p)
def style(x,y,z,colour=1.,inner=True):
    v=.917+.026*cos(x*3.18+y*5.74)+.018*cos(x*13.117+y*7.34)+.017*sin(z*10.34-y*11.25)
    v-=.128*np.exp(-y*4.39)+.069*np.exp(-max(H-y,0.)*6.41)
    # Dry plaster on the room side, with rain and slight staining outside.
    if not inner:v-=.036+.037*sin(23.19*x+.22*sin(y*11.31))
    return tint('faefe1' if inner else 'e6daca',v*colour)
def near(a,b):return abs(a-b)<1e-7
def same(p,q):return np.max(abs(p-q))<1e-8
def core(w=SPAN,h=H,deep=THICK,holes=(),lev=0):
    m=sandstone(lev)
    tex=m.tile
    spacing=[.395,1.142,0][lev]
    Xs=grid(-w/2.,w/2.,spacing,[i for cut in holes for i in cut[::2]])
    Ys=grid(0,h,spacing,[i for cut in holes for i in cut[1::2]])
    assert 0.<deep<1.
    def node(pt):
        i,j=pt
        return V(Xs[i],Ys[j],0)
    def isair(x,y):
        return any(l<x<r and b<y<t for l,b,r,t in holes)
    def offset(p):
        x,y,z=p
        dx=dy=0
        if lev<2:
            for l,b,r,t in holes:
                if not (l-1.e-6<=x<=r+1.e-6 and b-1.e-6<=y<=t+1.e-6):continue
                dx=-1 if near(x,l) else 1 if near(x,r) else 0
                dy=-1 if near(y,b) and b else 1 if near(y,t) and t<h else 0
        return V(dx,dy,0)*(.0108+.00183*cos(y*23.183+x*15.77))
    def end(p,s):
        return p+offset(p)+(.0 if s==1 else -deep)*Z
    # Carry all four edges through from the room to the exterior. Removing
    # paired edges leaves just the outer boundary and the openings.
    outside={}
    for i in range(len(Xs)-1):
        for j in range(len(Ys)-1):
            x=.5*(Xs[i]+Xs[i+1]);y=.5*(Ys[j]+Ys[j+1])
            if isair(x,y):continue
            coords=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for a,b in zip(coords,coords[1:]+coords[:1]):
                if (b,a) in outside:del outside[(b,a)]
                else:outside[(a,b)]=True
            for s in [-1,1]:
                shape=[end(node(a),s) for a in coords]
                tone=[style(*p,inner=s>0) for p in shape]
                uv=[tex*(V(a,-b)+(.32,.78)) for a,b,c in shape]
                m.face(shape,tone,s*Z,uv=uv)
    for a,b in outside:
        u,v=node(a),node(b)
        delta=v-u
        normal=unit(np.cross(delta,Z))
        # A bevel with one end zero is a triangle. Use the same endpoints
        # on every adjacent face, including the feet of a doorway.
        between=lev<2 and (np.linalg.norm(offset(u))+np.linalg.norm(offset(v)))>.001
        def path(p):
            if not between:return [end(p,1),end(p,-1)]
            d=.011 if np.linalg.norm(offset(p))>1.e-6 else 0.
            return [end(p,1),p-d*Z,p+(-deep+d)*Z,end(p,-1)]
        U=path(u);V0=path(v)
        for i in range(len(U)-1):
            poly=[U[i],U[i+1],V0[i+1],V0[i]]
            poly=[p for j,p in enumerate(poly) if not same(p,poly[j-1])]
            if len(poly)<3:continue
            uv=[V(p[0] if abs(delta[0])>.001 else -p[1],-p[2])*tex for p in poly]
            tone=[style(*p,colour=.794 if between and i==1 else .974 if between else .916,
                        inner=p[2]>-deep*.5) for p in poly]
            m.face(poly,tone,normal,uv=uv)
    return m
def pane(lev=0):
    return core(holes=[WELLS['light']],lev=lev)
def front(lev=0):
    return core(holes=[WELLS['entry'],WELLS['sidelight']],lev=lev)
def blank(lev=0):
    return core(lev=lev)
def angle(lev=0):
    return core(w=THICK,lev=lev)
def make(add):
    for k,t,f,words,description in [
        ('lime-casement','Lime wall for a casement',pane,'window casement aperture inset',
            'A 1.824 by 1.896 m opening with its sill at 328 mm. Set the oak casement 110 mm back from the inside face.'),
        ('lime-entrance','Lime shop wall',front,'shop door entry opening front side window',
            'The entry is 1.216 by 2.368 m, centred on X -685 mm. A smaller opening to the right is 836 by 1530 mm at X 834 mm, beginning 674 mm above the floor.'),
        ('lime-wall','Honey lime wall',blank,'wall plaster module room solid',
            'A full bay in lime plaster. Soft variation in the colour of the wash continues around the ends.'),
        ('lime-pier','Lime corner pier',angle,'post wall pier corner porch',
            'A square corner pier 244 mm on each side and 2.928 m high. Closes the ends of two adjacent lime walls.')]:
        add(k,t,'Architecture','lime yellow ochre stucco plaster honey wall masonry building modular '+words,
            description+(' Each bay is 2.928 m square and 244 mm thick. ' if f!=angle else ' ')+'Pivot centred at floor level on the inside face. Room on +Z.',
            f,(27,16),base=('near','Close'),states=[
                ('room','Room','With the same opening and corner profile. Lighter finish.',lambda f=f:f(1)),
                ('distant','Distant','Side returns and level seats retained. Unbevelled edges.',lambda f=f:f(2))],
            summary='Solid masonry with a continuous mineral wash across interior and street sides. One opaque draw.')
