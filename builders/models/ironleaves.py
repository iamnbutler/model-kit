"""A low tree grate for a narrow street.

Twenty rain slots radiate from the open ring. They are real openings
with inside walls. A shallow arris catches the light at each corner,
and four bronze square dogs secure the casting. One material, no alpha.
"""
from mesh import Mesh,V,Y,unit,tint,rgb
from build import part
from math import cos,sin,pi,tau
import numpy as np
import shapely
NAME='lime-grille'
IRON=rgb('485651')
RIM=rgb('899186')
LOW=rgb('26302e')
H=.0089
OUT=.255
IN=.154
def circle(radius,count):
    return [np.array([cos(i*tau/count),sin(i*tau/count)])*radius for i in range(count)]
def square(a,b):
    return [np.array(p) for p in ((a,b),(b,a),(-b,a),(-a,b),(-a,-b),(-b,-a),(b,-a),(a,-b))]
def rotate(p,j):return p if j==0 else np.roll(p,1)*[-1.,1.]if j==1 else -p if j==2 else np.roll(p,1)*[1.,-1.]
def rain(l):
    """Coordinates in XZ. The wider shoulders of each slot sit
    close to the trunk. Each one tapers to a point at the rim."""
    for side in range(4):
        # Slots fan out towards the four corners. The two longest
        # follow a different radial pitch to leave room for the dogs.
        for k in ((-2,-1,0,1,2)if not l else(-1,1)):
            a=k*(.299 if not l else .402)
            v=np.array([cos(a),sin(a)])
            u=np.array([-sin(a),cos(a)])
            start=.172+(abs(k)%2)*.0035
            stop=(.226+.0052*(abs(k)==1))/cos(a)
            width=.0142 if not l else .0184
            shape=[(.0,.0),(.193,-.963),(1.,.0),(.193,.963)]if not l else[(.0,.0),(.37,-1.),(1.,.0),(.37,1.)]
            if not l and not k:shape=[(.0,.0),(.171,-.831),(.434,-.894),(1.,.0),(.434,.894),(.171,.831)]
            yield [rotate(v*(start+s*(stop-start))+u*(x*width),side)for s,x in shape]
def at(p,h):return V(p[0],h,p[1])
def strip(m,a,y,b,h,shade,side=1.):
    assert len(a)==len(b)
    for i in range(len(a)):
        j=(i+1)%len(a)
        p,q=a[i],a[j]
        d=unit(at(.5*(p+q),0.))
        # Ring order is constant. Declare the outward direction for
        # the casting, then reverse it for the wall of an opening.
        m.face([at(p,y),at(q,y),at(b[j],h),at(b[i],h)],shade,side=side*d)
def wall(m,shape):
    for j,q in enumerate(shape):
        p=shape[j-1]
        line=q-p
        n=unit(V(-line[1],.0,line[0]))
        m.face([at(p,H),at(q,H),at(q,0.),at(p,0.)],
                [tint(IRON,.75),tint(IRON,.83),LOW*.739,LOW*.739],side=n)
def flat(m,region,y,base):
    assert region.is_valid and not region.is_empty
    triangulated=shapely.constrained_delaunay_triangles(region)
    faces=[]
    for tri in shapely.get_parts(triangulated):
        assert tri.area>1.e-10
        points=np.array(tri.exterior.coords)[:3]
        # Consistent vertex order in the GLB irrespective of GEOS
        # traversal order. Normals are flat on the machined face.
        r=tuple(sorted(map(tuple,points)))
        faces.append(r)
    assert abs(triangulated.area-region.area)<1.e-11
    for p in sorted(faces):
        def paint(q):
            x,z=q
            u=.899+.085*cos((x+z)*61.)+.078*sin((x-z)*42.)+.057*sin(21.*x+.6)
            if abs(x)>.239 or abs(z)>.239:u+=.156
            if x*x+z*z<.028:u+=.077
            return np.minimum(base*u,255.)
        m.face([at(q,y)for q in p],[paint(q)for q in p],side=Y)
def dog(m,j):
    size=.01267
    c=rotate(np.array([.207,.207]),j)
    profile=[(.0,H,'836540'),(.0028,.0138,'bc9654')]
    for k,(inset,y,tone)in enumerate(profile):
        rim=[c+pt for pt in circle(size-inset,4)]
        if k:
            for i,p in enumerate(last):
                q=last[i-1]
                a=at((q+p)*.5-c,0.)
                m.face([at(q,h),at(p,h),at(rim[i],y),at(rim[i-1],y)],tone,side=a)
        last,h=rim,y
    m.face([at(p,h)for p in rim],'b99157',side=Y)
def grille(l=0):
    assert l in (0,1,2)
    m=Mesh(rough=.668,metal=.415)
    n=(20,12,8)[l]
    outer=square(OUT,OUT-.0171)
    inner=circle(IN/cos(pi/n),n)
    apertures=list(rain(l))if l<2 else[]
    if not l:
        edge=square(OUT-.005,OUT-.019)
        throat=circle(IN/cos(pi/n)+.004,n)
        strip(m,outer,.0,edge,H,'738076')
        strip(m,inner,.0,throat,H,'83948a',-1.)
    else:
        edge=outer;throat=inner
        strip(m,outer,.0,edge,H,LOW)
        if l==1:strip(m,inner,.0,throat,H,LOW,-1.)
    for hole in apertures:wall(m,hole)
    flat(m,shapely.Polygon(edge,[throat,*apertures]),H,IRON)
    # This is a ground fitting. Faces underneath the paving are omitted.
    if not l:
        for i in range(4):dog(m,i)

    return m
def plant(l=0):
    state=[None,'room','distant'][l]
    return [part(k,state=state)for k in ('pleached-lime',NAME)]
def make(add):
    add(NAME,'Linden grate','Architecture','tree grille grate casting iron bronze root guard pit footway sidewalk raised curb well street rain',
        'A ground-mounted, open-backed iron casting with a 308 mm open centre for a small trunk. Align the pivot with a street tree at pavement level. The outer square is 510 mm across.',
        grille,(29.,49.),base=('near','Cast iron'),
        summary='Twenty pierced rain slots and four small square dogs in a single opaque draw. Exterior pivot on the paving at the centre of the opening.',
        states=[('room','Across the walk','Eight wider slots on a simpler frame.',lambda:grille(1)),
                ('distant','Down the street','A single dark rim with an open centre.',lambda:grille(2))])
    add('planted-lime', 'The tree by the kerb', 'Nature',
        'tree summer lime linden street planting avenue footway grate nature narrow road sidewalk low-poly',
        'A pleached lime and an iron grate on the same pavement mark. Face the road along +X. Allow at least three metres between trees along Z.',
        plant(0), (61.0, 8.0),
        summary='A slim summer canopy above a cast-iron grate. Both components remain independently placeable.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A pleached lime and an iron grate on the same pavement mark. Face the road along +X. Allow at least three metres between trees along Z.'),
            ('room', 'Street', 'Lighter parts at the same placements, for the far side of a room.', plant(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', plant(2)),
        ])
