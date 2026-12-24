"""One small key for a warded rim lock. The origin is on the centreline
where the shank passes the outside surface of its escutcheon. The portion
inside a closed door is absent in the seated and turning versions.
"""
from mesh import *
from metalpress import pressing
from revolving import split,join,accessor
from build import part
import shapely

OCHRE='b57c43'
BROWN='7f4e2c'
SHINE='ffe1a2'
WARM='daa350'
GOLD='f7ce7a'
DARK='724831'
COOL='b4bcc2'
SLATE='686971'
BOW=.04072

def toothed(m,level):
    outline=[(-28.91,-2.88),(-28.91,-13.69),(-25.54,-13.69),(-25.54,-10.67),
       (-23.14,-10.67),(-23.14,-12.91),(-20.26,-12.91),(-20.26,-9.25),
       (-17.66,-9.25),(-17.66,-13.91),(-14.43,-13.91),(-14.43,-7.37),
       (-16.25,-7.37),(-16.25,-5.692),(-13.877,-5.692),(-13.877,-2.87)]
    if level:outline=[outline[i] for i in (0,1,6,7,8,9,10,15)]
    contour=shapely.orient_polygons(shapely.Polygon(outline))
    wide=1.792
    def point(p,x):return V(x,p[1],p[0])*.001
    for t in shapely.constrained_delaunay_triangles(contour).geoms:
        for a in (-1,1):
            m.face([point(pt,a*wide) for pt in list(t.exterior.coords)[:3]],COOL,X*a)
    c=np.asarray(contour.exterior.coords)
    for a,b in zip(c,c[1:]):
        d=b-a
        pts=[point(a,wide),point(a,-wide),point(b,-wide),point(b,wide)]
        m.face(pts,'dad0bd' if d[0]>0. else SLATE,V(0.,-d[0],d[1]))

def clover(angles,inflate=0.):
    # The bow is the flattened end of the same turning with three
    # soft lobes. Small ridges carry the specular line around the bend.
    length=13.62+2.679*np.cos(3*angles)+inflate
    return np.c_[np.sin(angles)*length*1.066,np.cos(angles)*length+40.72]
def grip(m,level):
    n=[27,15,10][level]
    a=np.arange(n)*tau/n
    profile=[(-1.746,-1.721,OCHRE),(-.669,-2.234,WARM),(1.103,-2.14,SHINE),
             (1.921,-1.473,GOLD),(2.362,-.478,WARM),(2.315,.971,SHINE),
             (1.36,2.043,GOLD),(-.22,2.163,WARM),(-1.642,1.947,SHINE),
             (-2.234,.689,WARM),(-2.22,-.513,BROWN),(-1.746,-1.721,OCHRE)]
    if level==1:profile=[profile[j] for j in [0,2,4,6,8,9,11]]
    if level==2:profile=[profile[j] for j in [0,2,5,8,11]]
    if not level:
        profile=profile[:2]+[(.114,-2.477,SHINE)]+profile[2:7]+[(.161,2.488,SHINE)]+profile[7:]
    last=None
    for r,h,c in profile:
        loop=clover(a,r)
        row=np.c_[np.full(n,h),loop]*.001
        if last is not None:
            p,b=last
            for j in range(n):
                e=(j+1)%n
                m.face([p[j],row[j],row[e],p[e]],[b,c,c,b],smooth=1)
        last=row,c
def key(level=0,seated=False):
    m=Mesh(rough=.344,metal=.781,ao=.0059)
    steel=[(0,-16.,SLATE),(1.829,-16.,SLATE),(1.816,-31.287,SLATE),(2.367,-31.66,COOL),
            (3.382,-31.621,'efd2a3'),(3.79,-30.997,COOL),(3.79,-9.031,COOL),(3.8,.737,COOL)]
    collar=[(4.122,1.418,OCHRE),(5.414,1.712,WARM),(5.41,3.621,GOLD),(4.672,4.228,OCHRE),
            (4.46,5.271,WARM),(4.3,18.61,SHINE),(4.461,20.055,OCHRE),(6.561,21.111,GOLD),
            (7.112,21.623,SHINE),(6.978,23.014,WARM),(5.836,23.649,DARK),(6.331,24.143,GOLD),
            (5.289,26.211,WARM),(3.416,28.198,SHINE),(2.309,29.521,OCHRE),(0.,29.521,WARM)]
    if level:
        steel=[steel[i] for i in ([0,2,4,5,7] if level==1 else [0,2,5,7])]
        collar=[collar[i] for i in ([1,2,4,5,7,9,11,13,15] if level==1 else [1,2,5,9,13,15])]
    if seated:steel=[(0.,0.,SLATE),(3.8,0.,COOL),(3.8,.737,COOL)]
    if not level:
        collar=[collar[i] for i in [0,1,2,3,4,5,6,7,8,9,11,13,14,15]]
    pressing(m,steel+collar,[10,8,6][level],axis=Z,ref=X,crease=.673)
    if not seated:toothed(m,level)
    grip(m,level)
    return m
def loose(level=0):
    m=Mesh(rough=.328,metal=.781,ao=.006)
    a=key(level)
    # Find the shallowest stable triangle on the underside. The
    # shaft and the lower collar alone give a line with no width.
    from scipy.spatial import ConvexHull
    import trimesh
    v,_,_,_,f=a.arrays()
    c=trimesh.Trimesh(v,f).center_mass
    r=rot(90)@rot(-90,Z)
    u=v@r.T
    h=ConvexHull(u)
    candidates=[]
    for ids,plane in zip(h.simplices,h.equations):
        if plane[1]>-.86:continue
        n=plane[:3]
        j,k,z=u[ids]
        q=c@r.T
        w=np.linalg.solve(np.column_stack([k-j,z-j,n]),q-j)
        if min(w[:2])>-.000001 and w[0]+w[1]<1.000001:
            candidates.append((plane[1],tuple(n)))
    _,normal=min(candidates)
    tilt=Rotation.align_vectors([-Y],[normal])[0].as_matrix()
    q=tilt@r
    m.put(a,-Y*np.min(v@q[1]),q)
    return m
class Turn:
    def glb(self,name):return turned(name)
def turned(name):
    g,b=split(key(seated=True).glb(name))
    angles=[]
    for a,d,start,travel in [(0.,.266,0.,0.),(.266,.621,0.,182.),(.887,.292,182.,0.),
                    (1.179,.636,182.,178.),(1.815,.308,360.,0.)]:
        for u in np.arange(12)/12:
            angles.append((a+u*d,-(start+travel*(3.-2.*u)*u*u)))
    angles.append((2.123,-360.))
    t,q=np.asarray(angles).T
    at=accessor(g,b,t,'SCALAR',min=[0.],max=[float(np.float32(t[-1]))])
    aq=accessor(g,b,Rotation.from_euler('Z',q[:,None],degrees=True).as_quat(),'VEC4')
    g['animations']=[dict(name='One turn',samplers=[dict(input=at,output=aq,interpolation='LINEAR')],
        channels=[dict(sampler=0,target=dict(node=0,path='rotation'))])]
    return join(g,b)
def make(add):
    add('trefoil-key','Trefoil door key','Hardware',
        'key brass iron steel trefoil lock shop warded hollow pipe bore stem turn lever pocket',
        'A small key with a hollow steel pipe, stepped bit and brass bow. The nose points down −Z. Origin at the outside face of the lock, 31.66 mm from the nose.',
        key,(56,26),base=('loose','Full key'),states=[
          ('table','On a table','Resting on its left side with the bow to the right.',loose),
          ('seated','In the lock','At the stop. The hidden length inside the lock is omitted.',lambda:key(seated=True)),
          ('turn','Turn','Seated shaft. One full turn, with a pause to change grip.',Turn),
          ('room','Room','Fewer teeth and a lighter bow.',lambda:key(1)),
          ('distant','Distant','The pipe, bit and bow in a simpler outline.',lambda:key(2))],
        summary='Bow centre 40.72 mm along +Z. Blade projects down along −Y. Seated and turning versions start at the same stop.')
