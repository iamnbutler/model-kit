"""Two free curtains and a pole for a high sash. The solver runs off
line. The moving copy needs only glTF morphs and one weight channel.
Trim, threads, repairs and the woven check are on one opaque atlas.
"""
from sashwind import *
from breeze import add_targets,split
from oldpaint import painted,retile,timber
from metalpress import pressing
from finish import Pixels
from build import part
from scipy.spatial import cKDTree
from pavers import cloud
from sixlight import lightwell
from scipy.ndimage import gaussian_filter
WIDE='486e69';TWILL='877e69';LIGHT='d6a85f';FLAX='fff8dc';BLOOM='945742'
def printwork():
    w,h=320,672
    a=Paint(w,h,3,FLAX)
    for i in range(1,8):
        x=i*40
        for k in (-2,0,2):a.line([(x+k,0),(x+k,h)],'d3c6a9',.58)
    for y in range(12,h,38):
        a.line([(0,y),(w,y)],'e4d9bd',.6)
    # Narrow stitched selvage and two woven bands, with a tiny
    # four-pointed marigold on every other warp interval between.
    for i in (3,9,w-10,w-4):a.line([(i,0),(i,h)],WIDE if i in (3,w-4)else LIGHT,1.14)
    for v,sign in ((3.,1.),(h-4.,-1.)):
        for k,c,size in [(1,WIDE,3.72),(7,BLOOM,1.55),(12,LIGHT,2.38),(30,WIDE,1.6),(34,WIDE,1.6),(37,BLOOM,.82)]:
            y=v+k*sign
            a.line([(0,y),(w,y)],c,size)
        for x in range(14,w-8,14):
            y=v+21*sign
            a.poly([(x-5,y),(x,y-6),(x+5,y),(x,y+6)],WIDE)
            a.oval((x-1.4,y-1.4,x+1.4,y+1.4),FLAX)
    for j in range(7):
        y=97+j*79
        for x in range(40+40*(j%2),300,80):
            a.line([(x-2,y-5),(x+1,y+3),(x-1,y+10)],'627a65',1.08)
            a.poly([(x,y+5),(x+3,y+1),(x+9,y-1),(x+6,y+4)],WIDE)
            a.poly([(x+1,y+7),(x-7,y+5),(x-10,y+1),(x-5,y+2)],'88a078')
            for dx,dy in [(-3,0),(1,0),(-1,-2.7),(-1,2.7)]:
                a.oval((x+dx-1.82,y-5+dy-2.13,x+dx+1.82,y-5+dy+2.13),BLOOM if j%3 else LIGHT)
            a.oval((x-2.4,y-6.3,x+.4,y-3.5),LIGHT)
    v,u=np.mgrid[:h,:w]
    rng=np.random.default_rng(5814)
    noise=rng.normal(0.,1.,v.shape)
    change=1.+.016*noise+np.cos(v*pi*.949)*.013+np.cos(u*pi*.914)*.017+gaussian_filter(noise,(6.,.5))*.035
    cloth=np.asarray(a.im.resize((w,h),Image.Resampling.LANCZOS)).astype(float)*change[:,:,None]
    return Image.fromarray(np.clip(cloth,0.,255.).astype('u1'))
@lru_cache
def woven(l):
    p=printwork()
    if l==1:p=p.resize((144,302),Image.Resampling.LANCZOS)
    return p.quantize(108 if not l else 52,dither=Image.Dither.NONE)
class Fine:
    def __init__(self,level,move=False):self.level=level;self.move=move
    def glb(self,name):
        l=self.level
        pts,f,uv=pair(l)
        # The fixed choice is a quieter instant in the same simulation.
        p=pts[0]
        n=normals(p,f)
        a=Mesh(ao=.035 if not l else 0.,rough=.87,both=True,paint=Pixels(woven(l))if l<2 else None)
        c=np.broadcast_to(rgb('fffdf9'if l<2 else 'f4e9c9'),p.shape).copy()
        c*=np.clip((p[:,2:3]-ROD)*.757+.969,.84,1.04)
        if l==2:c[uv[:,1]>.99]*=V(.813,.907,.89)
        scale=(np.asarray(woven(l).size)-1 if l!=2 else 1)
        for face in f:a.face(p[face],c[face],norm=n[face],uv=.5+uv[face]*scale)
        raw=a.glb(name)
        if not self.move:return raw
        g,b=split(raw)
        ac=g['accessors'][g['meshes'][0]['primitives'][0]['attributes']['POSITION']]
        pts0=np.frombuffer(b,dtype='<f',count=ac['count']*3,offset=g['bufferViews'][ac['bufferView']]['byteOffset']).reshape(-1,3)
        d,order=cKDTree(p).query(pts0)
        assert d.max()<1.e-6 and len(np.unique(order))==len(p)==len(pts0)
        # Principal displacements in physical units. A change in normal
        # of one radian costs the same as 36 mm of visible displacement.
        w=.036
        surf=np.stack([normals(x,f) for x in pts])
        changes=np.column_stack([(pts[:,order]-p[order]).reshape(TICKS,-1),
                                 (surf[:,order]-n[order]).reshape(TICKS,-1)*w])
        dim=(8,4)[l]
        k,e=np.linalg.eigh(changes@changes.T)
        U=e[:,-dim:]
        # Canonicalise sign and make the resting weight exactly zero.
        U[0]=0.
        ratio=U[np.argmax(abs(U),axis=0),np.arange(dim)]
        curves=U/ratio
        curves=np.round(curves,7)
        vectors=np.round((U.T@changes)*ratio[:,None],8).reshape(dim,2,len(p),3)
        error=(changes-curves@vectors.reshape(dim,-1)).reshape(TICKS,2,len(p),3)
        maxerr=np.linalg.norm(error,axis=3).max((0,2))
        print('Breeze max error',np.round(maxerr*(1000.,1/w),4),'mm and radians',flush=True)
        assert maxerr[0]<.019
        shapes=[dict(POSITION=x,NORMAL=y/w) for x,y in vectors]
        return add_targets(raw,shapes,np.linspace(0.,FLOW,TICKS+1),np.vstack([curves,curves[0]]),'Through a raised sash')
def pole(level=0):
    m=painted(level)
    n=(12,8,6)[level]
    if level:m.both=True
    brown='8b4e2e';bright='bd7945';flash='eaba78'
    k=len(m.faces)
    m.cylinder(V(-.997,0,ROD),V(.997,0.,ROD),.012,brown,n=n,smooth=True,caps=False,uv=(0.,8.*m.tile))
    retile(m,k)
    for s in [-1,1]:
        at=V(.965*s,0.,0.)
        # Wall washer, extension and bearing. The back face is at zero.
        start=len(m.faces)
        pressing(m,[(0.,0.,brown),(34.,0.,brown),(34.,9.,bright),(24.,12.,brown),(9.,14.,brown),
                   (9.,204.,brown),(0.,214.,bright)]if not level else
                [(0.,0.,brown),(24.,0.,brown),(15.,11.,bright),(11.,207.,brown),(0.,210.,bright)],n,axis=Z,at=at)
        end=V(.997*s,0.,ROD)
        path=[(12,0,brown),(18,5,bright),(15,11,flash),(9,14,brown),(21,20,bright),(28,31,brown),(27,42,bright),(18,52,brown),(0,58,flash)]
        if level:path=[path[i]for i in (0,2,5,7,8)]
        pressing(m,path,n,axis=s*X,at=end)
        for k,(_,_,uv,*_) in enumerate(m.faces[start:]):
            if level!=2 and k%17!=8:uv[:]=(.25*m.tile,.61*m.tile)
        for x in mounts(s) if level<2 else mounts(s)[::2]:
            # A loop passes over the pole. The stem below it is
            # gathered at a crossing of the top seam.
            a=V(x,0.,ROD)
            if level==2:
                m.plane(a-.026*Y,.017,.036,'dfc393')
                continue
            count=8 if not level else 6
            mid=a-.003*Y
            inner=.015/cos(pi/count)
            section=[(inner,-.0041),(inner+.0035,0.),(inner,.0041),(inner,-.0041)] if not level else [(inner,-.0041),(inner,.0041)]
            m.lathe(mid,section,count,'dca358',axis=X,phase=pi/count,ref=Y,caps=False)
            if level:m.plane(a-.0304*Y,.012,.0256,'e6b773')
            else:m.box(a-.031*Y,(.012,.024,.0021),'e6b773')
    return m
def ready(l=0,move=False):
    st=[None,'room','distant'][l]
    cloth=['air','room-air'][l] if move else st
    return [part('sash-pole',0.,BROW,state=st),part('marigold-curtains',0.,BROW,state=cloth)]
def make(add):
    add('sash-pole','Beech pole and brass loops','Hardware','curtain rail pole brass eye hooks rings wall window rod',
        'Mount against a wall with the axis 203 mm into the room. Nine hanging points on each side of a 1.336 m high-sill opening.',
        pole,(23,13),base=('near','Near'),states=[
         ('room','Room','Simpler finials and rings.',lambda:pole(1)),
         ('distant','Distant','Pole with short support tabs.',lambda:pole(2))])
    add('marigold-curtains','Marigold curtains','Textiles','cloth curtain window linen pleats cotton woven stripe flower breeze wind opening morph',
        'Two gathered panels of linen with embroidered borders and marigold sprigs. Match the wall and axis of the beech pole.',
        lambda:Fine(0),(27,13),base=('near','Gathered'),states=[
        ('room','Room','Simplified folds. Keep the same suspension points.',lambda:Fine(1)),
        ('distant','Distant','Light colour along a few pleats.',lambda:Fine(2)),
        ('air','Light breeze','A passing current lifts the hems.',lambda:Fine(0,True)),
        ('room-air','Breeze across the room','Four shape keys follow the motion.',lambda:Fine(1,True))],
        summary='The rod is at Y 2.527 m for the high sash. The root is against the wall at the level of the pole. A single two-sided material.')
    add('dressed-sash', 'Marigold window', 'Architecture',
        'sash window opening air raised curtains pleats drapery linen view lime plaster low-poly',
        'A pair of light summer curtains at a raised sash. The placement origin is on the floor against the inner wall.',
        [*lightwell(0, True), *ready(0, False)], (17, 11),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A pair of light summer curtains at a raised sash. The placement origin is on the floor against the inner wall.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', [*lightwell(1, True), *ready(1, False)]),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', [*lightwell(2, True), *ready(2, False)]),
            ('breeze', 'Breeze', 'Open sash with a breeze.', [*lightwell(0, True), *ready(0, True)]),
            ('breeze-room', 'Breeze, room', 'Lighter parts at the same placements, for the far side of a room.', [*lightwell(1, True), *ready(1, True)]),
        ])
