"""A rebated threshold for a four-panel door with stops.

Two returns in the timber fit around the stops. Keep them through
every distance change. The brass edges are let flush at the bevel.
Grain, punch marks and screw heads are on the same small sheet.
"""
from build import part
from mesh import Mesh,V,Y,X,Z,unit
from finish import Surface,Pixels,matte,normals
from functools import lru_cache
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np
from shapely import Polygon,constrained_delaunay_triangles
NAME='lb-notched-oak'
STATES=['near','room','distant']
RADIUS=503.
INNER=485.28
HIGH=7.1
A=57.27
B=91.73
H=136.5
EDGE=118.5
SIZE=(512,152)
def comp(x):
    v=np.clip(x,0.,1.)
    return v*v*(3.-2.*v)
def tone(s):return np.frombuffer(bytes.fromhex(s),dtype='u1').astype(float)
def polish(c):return Image.fromarray(np.rint(c).clip(0,255).astype('u1')).quantize(126,dither=Image.Dither.NONE)
@lru_cache
def sample():
    w,h=SIZE
    y,x=np.mgrid[:h,:w]+.5
    u=x*2.-512.
    v=y*2.-152.
    rng=np.random.default_rng(62731)
    def wash(a,b):
        z=gaussian_filter(rng.standard_normal((h,w)),(a,b))
        return z/z.std()
    ground=wash(.39,11.)
    threads=wash(.61,7.151)
    pale=wash(4.,26.3)
    small=wash(.273,1.372)
    smudge=wash(9.,8.)
    vein=v+1.761*np.cos(.016*u)+2.93*np.sin(.00819*u+.046*v)+.396*threads
    knot=np.exp(-((u+228.)/63.)**2-((v-17.)/15.)**2)
    vein+=knot*(v-17.)*1.7
    line=(.5+.5*np.cos(vein*.77+pale*1.57))**5
    # A warm polish down the middle, and two cooler, pitted margins.
    wear=np.exp(-((u+31.)/298.)**2-.29*(v/109.)**2)
    loss=comp(.519*wear-.18+.087*small-.116*ground+.118*smudge)
    c=tone('a16336')+(tone('dfab68')-tone('a16336'))*loss[:,:,None]
    c+=((5.71*ground+4.1*threads+5.4*pale-13.1*line-42.*knot+1.716*small)[:,:,None])
    reflection=np.clip(.557-.189*wear+.038*pale-.013*ground,.21,.719)
    metal=np.zeros_like(u)
    raised=.029*threads+.023*ground-.106*line+.071*pale
    for s in [-1.,1.]:
        d=abs(v-s*109.)
        border=comp((7.51-d)/1.7)
        amber=tone('d2a254')+(7.*small+8.*pale+12.*smudge+16.*wear)[:,:,None]
        cut=comp((.78-abs(d-3.94))/.71)
        c+=(amber-c)*border[:,:,None]
        c-=((cut+np.exp(-((d-7.8)/1.34)**2))*52.)[:,:,None]
        raised+=.337*border-.161*cut
        reflection+=(np.clip(.398+.044*pale-.119*wear,.158,.54)-reflection)*border
        metal+=border*(.877-.113*comp(.5-.3*small))
        for j,xx in enumerate([-433.,-219.,.0,219.,433.]):
            a,b=u-xx,v-s*109.
            r=np.hypot(a,b)
            edge=np.exp(-((r-4.926)/.744)**2)
            phi=.6137*(j*2.+s)
            slot=comp((1.31-abs(a*np.cos(phi)+b*np.sin(phi)))/1.07)*comp((4.56-r)/1.73)
            raised+=.263*comp((4.12-r)/3.)-.38*edge-.318*slot
            c+=((31.*comp((4.91-r)/.93)-71.*edge-92.*slot)[:,:,None])
    return polish(c),normals(raised,2.,.37,wrap=False),matte(reflection,metal=metal)
def coordinates(p):
    return np.column_stack(((p[:,0]+512.)*.5,(p[:,2]+152.)*.5))
def bevel(x,z,l):
    if l==2:return HIGH
    slope=max(.0,abs(z)-EDGE)/(H-EDGE)
    if l:return HIGH-4.89*slope
    worn=np.exp(-((x+23.)/213.)**2)*.84
    fall=4.865*slope**1.39
    return HIGH-worn-fall
def shape(l):
    xs=[[-RADIUS,-INNER,-202.,-35.,161.,INNER,RADIUS],[-RADIUS,-INNER,INNER,RADIUS]][int(l>0)]
    zs=[[-H,-126.,-EDGE,A,B,EDGE,126.,H],[-H,-EDGE,A,B,EDGE,H]][int(l>0)]
    # Split the horizontal runs just where the width changes.
    # The final shell can use the plain twelve-corner extrusion.
    faces=[]
    seam={}
    for j in range(len(zs)-1):
        for i in range(len(xs)-1):
            if zs[j]==A and i in (0,len(xs)-2):continue
            p=[(xs[i],zs[j]),(xs[i],zs[j+1]),(xs[i+1],zs[j+1]),(xs[i+1],zs[j])]
            for a,b in zip(p,p[1:]+p[:1]):
                if (b,a)in seam:del seam[b,a]
                else:seam[a,b]=1
            faces.append(p)
    line=dict(seam.keys())
    a=min(line)
    path=[a]
    while line[a]!=path[0]:
        a=line[a]
        path.append(a)
        assert len(path)<=len(line)
    assert len(path)==len(line)
    if l==2:
        def corner(a,b,c):
            p,q=np.subtract(b,a),np.subtract(c,b)
            return p[0]*q[1]!=p[1]*q[0]
        path=[p for i,p in enumerate(path)if corner(path[i-1],p,path[(i+1)%len(path)])]
        assert len(path)==12
    return path,faces
def build(l=0):
    if l<2:
        im,d,orm=sample()
        if l:im=im.convert('RGB').resize((192,57),Image.Resampling.LANCZOS)
        m=Surface(paint=Pixels(im),normal=d if not l else None,orm=orm if not l else None,
                  relief=1.,rough=.441,repeat=False)
    else:m=Mesh(rough=.473)
    size=1. if not l else .375
    path,faces=shape(l)
    planar=Polygon(path)
    assert planar.is_valid
    bottom=constrained_delaunay_triangles(planar).geoms
    def pos(p,up=True):return V(p[0],bevel(*p,l) if up else .0,p[1])
    def floor(f,up):
        p=np.array([pos(q,up)for q in f])
        ink=('ffffff'if up else 'd2b89f')if l<2 else'b87f47'
        m.face(p*.001,ink,Y if up else -Y,uv=coordinates(p)*size if l<2 else None,smooth='wear' if up else None)
    for q in bottom:
        f=list(q.exterior.coords)[:-1]
        floor(f,False)
        if l==2:floor(f,True)
    if l<2:
        for q in faces:floor(q,True)
    for a,b in zip(path,path[1:]+path[:1]):
        p=np.array([pos(a),pos(a,False),pos(b,False),pos(b)])
        w=np.linalg.norm(p[2]-p[1])
        direction=np.cross(p[2]-p[1],Y)
        # The perimeter is clockwise as seen on the drawing, which
        # is positive winding when looked at from above in the scene.
        h=np.column_stack(([7.,7.,7.+w*.483,7.+w*.483],47.+1.391*p[:,1]))
        m.face(p*.001,'cbab8e' if l<2 else '875534',direction,uv=h*size if l<2 else None)
    return m
def make(add):
    add(NAME[3:],'Notched oak threshold','Architecture',
      'passage oak plank sill threshold door lining four panel brass stop timber interior wood floor',
      'Notched for the stops on the green four-panel door. The brass is inlaid flush with the worn oak. Floor pivot at the centre of the jambs, notches on the +Z side. Fits the 1.008 m casing.',
      build,(24.,43.),base=('near','Polished'),
      states=[('room','Room','Shorter bevels and a small colour sheet.',lambda:build(1)),
              ('distant','Distance','One simple section with the stop clearances.',lambda:build(2))],
      summary='One draw. The 7.1 mm crown leaves space for the door through its full turn.')
