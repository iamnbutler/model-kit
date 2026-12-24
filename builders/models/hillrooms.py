"""Small exterior-only meshes. A single opaque draw per house.
All cuts come from the same painted panels and the same roof section.
The most detailed view has visible returns behind the windows, real
projecting shutters, an iron rail and masonry at the base of each wall.
The far mesh retains the original front line and stack heights."""
from mesh import *
import hillcolour as paint
from build import part
from hillcolour import GATE,SEA,PORTHOLE,LOFT,PALE,SAGE
from finish import Pixels
from dataclasses import dataclass
HEIGHT=2.928
WHITE='ffffff'
DARK='372b25'
TRIM='75412e'
DEFAULT='e5ccb0'
LENTIL='bb9b77'
POT='994126'
@dataclass(frozen=True)
class Cottage:
    width:float
    depth:float
    plans:tuple
    wash:str
    hip:float
    pitch:float
    flue:float
    extension:float=.19
    gable:bool=False
    door:int=0
    @property
    def stories(self):return len(self.plans)
def mesh():
    return Mesh()
def coat(m,l):
    # Only scale a surface on the final copy. Bake a common
    # corner for plain timbers in the same texture.
    g=Mesh(paint=Pixels(paint.sheet_at(l)),rough=.769)
    for p,c,uv,n,d,s in m.faces:
        a=uv.copy()
        if (a==[6.,6.]).all():a[:]=paint.WHITE
        g.faces.append((p,c,a*(.5**l),n,d,s))
    return g
def points(x,y,u,v):return np.array([(x,v),(u,v),(u,y),(x,y)],float)
def panel(i,w,l,shade,door=0):
    m=mesh()
    corner=np.asarray(paint.sheet(i))
    ry=HEIGHT/paint.H
    sx=w/paint.W
    def loc(p,z=.0):
        u,v=p
        return V((u-80.)*sx,HEIGHT-v*ry,z)
    inset=bool(door)and i==GATE
    def uv(a):
        if i==PALE:return np.array(paint.sheet(PORTHOLE))+[.0,100.]+a*[1.,64./164.]
        if inset:return paint.sheet(PALE)+np.array([(door-1)*85.,.0])+(a-[32.,.0])*[75./96.,1.]
        return corner+a
    def tile(a,scale=1.,z=.0):
        a=np.array(a,float)
        m.face([loc(q,z)for q in a],tint(shade,scale),Z,uv(a))
    def tunnel(inner,depth):
        inner=np.asarray(inner)
        for j,b in enumerate(inner):
            a=inner[j-1]
            toward=loc(inner.mean(0))-loc((a+b)*.5)
            # Shadows are painted into the front band. Retain the
            # stone colour for the solid reveal, darkest by the glass.
            m.face([loc(b),loc(a),loc(a,-depth),loc(b,-depth)],
              ['b08a68','b08a68','64422c','64422c'],toward)
    def trim(x,y,u,v,z,c=LENTIL):
        p=loc(((x+u)*.5,(y+v)*.5),z*.5)
        uv0=uv(points(x,y,u,v))
        m.box(p,V((u-x)*sx,(v-y)*ry,z),c,skip='z',tones={'Z':shade,'y':tint(c,.71),'Y':tint(c,1.13)},uvs={'Z':uv0})
    ring=points(0.,0.,160.,164.)
    if inset:
        ring=points(32.,0.,128.,164.)
        for x in (0.,128.):
            t=points(x,.0,x+32.,164.)
            m.face([loc(q)for q in t],shade,Z,t+paint.sheet(GATE))
    if i==GATE and l==0:
        arch=np.array([[80+26*cos(t),69+26*sin(t)]for t in np.linspace(2*pi,pi,11)])
        curve=[(54.,160.),(106.,160.),*arch]
        # The fanlight has the same recess as the door. Surround a
        # segmented crown with short triangles and leave the sill whole.
        tile(points(ring[0,0],0.,54.,164.))
        tile(points(106.,0.,ring[1,0],164.))
        tile(points(54,160.,106.,164.))
        for a,b in zip(arch,arch[1:]):tile([b,a,(a[0],0.),(b[0],0.)])
        tunnel(curve,.126)
        for a,b in zip(arch,arch[1:]):tile([b,a,(80.,69.)],.88,-.126)
        tile(points(54.,69.,106.,160.),.91,-.126)
    elif l==0 and i in (SEA,LOFT,SAGE):
        a,b={SEA:(33,118),LOFT:(30,157),SAGE:(40,116)}[i]
        inner=points(51.,a,109.,b)
        for j in range(4):tile([ring[j-1],ring[j],inner[j],inner[j-1]])
        tunnel(inner,.089)
        tile(inner,.956,-.089)
    else:tile(ring)
    if l!=2:
        if i in (GATE,SEA,SAGE,LOFT,PORTHOLE):
            if i==GATE:trim(41.,160.,119.,164.,.217)
            elif i==PORTHOLE:
                if not l:trim(57.,87.,103.,91.,.123)
            else:
                a,b={SEA:(33,118),LOFT:(30,157),SAGE:(40,116)}[i]
                trim(40.,b,120.,b+5.,.149 if i!=LOFT else .246)
                if l==0:
                    if i in (SEA,LOFT):
                        timber='365341' if i==SEA else '7f3e31'
                        for x in (19.,113.):trim(x,a+2,x+28,b-1,.073,timber)
                    trim(44.,a-4.,116.,a,.066)
                if i==LOFT:balustrade(m,l,w,(164.-b)*ry)
    return m
def skirting(width,l,ignore):
    if l==2:return mesh()
    m=mesh()
    a=-width*.5
    def course(x,u):
        d=u-x
        assert d>.02
        h=.314
        v=min(117.,d/.0114)
        x0,y0=paint.PLINTH[:2]
        uv=[(x0,y0+v),(x0,y0),(x0+40,y0),(x0+40,y0+v)]
        m.box(V((x+u)*.5,h*.5,.022),V(d,h,.044),LENTIL,skip='zy',tones=dict(Z=WHITE),uvs=dict(Z=uv))
    if ignore:
        x,u=ignore
        # The door has its own footstone. Leave the stone below each
        # jamb and the raised limestone cap visible.
        course(a,x)
        course(u,-a)
    else:course(a,-a)
    return m
def balustrade(m,l,w,y):
    # Front and sides of a shallow Juliet rail. Rear ends of both
    # returns die into the lime just outside the shutter line.
    a=w*(31./160.)
    b=.22
    c='48332b'
    f='6d4733'
    size=.042
    h=.87
    m.box(V(.0,y+h,b),V(2*a+size,size,size),f)
    for s in [-1,1]:
        m.box(V(s*a,y+h,b*.5-size*.25),V(size,size,b-size*.5),c,skip='zZ')
    for i in range(-4,5,2 if l else 1):
        x=i*.25*a
        t=.024 if abs(i)<4 else .037
        m.box(V(x,y+(h-size*.5)*.5,b),V(t,h-size*.5,t),c,skip='yY')
def runside(plans,l,side,a,d,shade,door):
    m=mesh()
    space=None
    for j,k in enumerate(plans):
        faces=k[side]
        w=a/len(faces)
        for t,key in enumerate(faces):
            x=-a*.5+(t+.5)*w
            if key==GATE:
                assert not j and space is None
                space=(x-39*w/160,x+39*w/160)
            m.put(panel(key,w,l,shade,door),V(x,j*HEIGHT,.0))
    m.put(skirting(a,l,space))
    return mesh().put(m,V(.0,.0,.5*d))
def cap(m,center,size,y,d):
    # Aligned caps with four visible return strips on the underside.
    a,b=size*.5,d*.5
    x,z=center
    c='ab7451'
    m.box(V(x,y+.058,z),V(size,.116,size),c,skip='y')
    for i in range(4):
        ring=[V(-a,.0,a),V(a,.0,a),V(b,.0,b),V(-b,.0,b)]
        m.face(np.asarray(ring)@rot(i*90.).T+V(x,y,z),'714832',-Y)
def stock(m,deck,l,shift,at,level):
    # Plane through the four points of a real opening on the back
    # slope. The stack does not emerge through hidden roof triangles.
    base=np.asarray(deck)
    up=base.copy()
    up[:,1]=level
    for i in range(4):
        a,b=i-1,i
        normal=(base[a]+base[b])*.5-V(shift,0.,at)
        m.face([base[a],base[b],up[b],up[a]],['653822','653822','be7959','be7959'],normal*[1,0,1])
    size=np.ptp(up[:,0])
    if l==2:
        m.face(up,'7a4b37',Y)
        return
    cap(m,(shift,at),size+.095,level,size)
    if l==0:
        m.lathe(V(shift,level+.116,at),[(.116,.0,POT),(.091,.192,'bb5b39'),(.116,.207,'bc6b49'),
             (.116,.253,'ad4a31'),(.071,.253,'7b412a'),(.071,.149,'432a1f')],8,TRIM,caps=False)
        disk=[V(shift+.071*cos(t),level+.265,at+.071*sin(t))for t in np.arange(8)*pi*.25]
        m.face(disk,'3b2118',Y)
    else:
        m.box(V(shift,level+.116+.1265,at),V(.195,.253,.195),POT,skip='y',tones={'Y':'40251d'})
def crown(m,a,b,h,l):
    # The underside is hidden above the gable. End returns stop
    # at the fascia. Keep the thickness of the lip at all grades.
    inner=rect(2*(a-h),2*(b-h))
    outer=rect(2*a,2*b)
    for j in range(4):
        p,q=outer[j-1],outer[j]
        x,z=inner[j-1],inner[j]
        pts=[V(*[u,.0,v]) for u,v in (p,q,z,x)]
        m.face(pts,'5b372a',-Y)
        p,q=pts[:2]
        m.face([p,q,q+.125*Y,p+.125*Y],['552c20','552c20','875240','875240'],p+q)
def roof(f,l):
    m=mesh()
    a=.5*(f.depth if f.gable else f.width)+f.extension
    b=.5*(f.width if f.gable else f.depth)+f.extension
    crown(m,a,b,f.extension,l)
    pitch=f.pitch
    c=a-f.hip*b
    assert c>.26
    peak=b*pitch+.125
    def top(x,z):return V(x,peak-pitch*abs(z),z)
    def tex(x,z):
        u,v,w,h=paint.ROOF
        return (u+w*(.5+x/(2*a)),v+abs(z)/b*h)
    def course(points):
        m.face([top(*p)for p in points],WHITE,Y,[tex(*p)for p in points])
    left,right=-c,c
    course([(-a,b),(a,b),(c,.0),(-c,.0)])
    if abs(f.flue)>0.:
        d=.452
        x=f.flue
        z=-b*.52
        lo=x-d*.5
        hi=x+d*.5
        # Keep the small opening aligned with the deck even on a hip.
        assert abs(x)+d*.5<c
        out=np.array([[-a,-b],[a,-b],[c,.0],[-c,.0]])
        gut=np.array([[lo,z-d*.5],[hi,z-d*.5],[hi,z+d*.5],[lo,z+d*.5]])
        for j in range(4):course([out[j-1],out[j],gut[j],gut[j-1]])
        stock(m,np.array([top(*p)for p in gut]),l,x,z,peak+(.711 if l==2 else .342))
    else:course([(-a,-b),(a,-b),(c,.0),(-c,.0)])
    for s in (-1.,1.):
        if f.hip:
            m.face([top(s*a,-b),top(s*a,b),top(s*c,.0)],WHITE,Y,
                  [tex(-min(a,b),b),tex(min(a,b),b),tex(.0,.0)])
        else:
            m.face([top(s*a,-b),top(s*a,b),top(s*a,.0)],tint(f.wash,.865),s*X,
                   [np.asarray(paint.sheet(PORTHOLE))+q for q in [(0,163),(160,163),(80,102)]])
            if not l:barge(m,s*a,b,top)
    return m
def barge(m,x,b,top):
    # Gable bargeboards follow the pitch. A mitre at the ridge hides
    # the joint and leaves one strong, legible line against the sky.
    d=.088*np.sign(x)*X
    h=.109*Y
    for j in (-1,1):
        a,b0=top(x,j*b),top(x,.0)
        m.face([a-h,b0-h,b0-h+d,a-h+d],'472e26',-Y)
        m.face([a,b0,b0+d,a+d],'935443',Y)
        m.face([a+d,b0+d,b0-h+d,a-h+d],TRIM,d)
        m.face([a,a+d,a+d-h,a-h],DARK,j*Z)
def shape(c,l):
    m=mesh()
    for q in range(4):
        a,b=(c.depth,c.width)if q%2 else (c.width,c.depth)
        r=runside(c.plans,l,q,a,b,c.wash,c.door)
        m.put(r,R=rot(90.*q))
    m.put(roof(c,l),V(.0,c.stories*HEIGHT,.0),R=rot(90. if c.gable else .0))
    return coat(m,l)
# All doors face local +Z. The outer footprint includes the eaves.
COOL=Cottage(5.368,3.904,(
    ((SEA,GATE),(PALE,PORTHOLE),(SAGE,PALE),(SAGE,PALE)),),
    'fff6e9',.976,.514,-.436)
RED=Cottage(4.88,3.66,(
    ((GATE,SAGE),(PORTHOLE,PALE),(SEA,PALE),(PALE,SAGE)),
    ((SAGE,LOFT),(PALE,SAGE),(SAGE,PALE),(SEA,PALE))),
    'ffdbc9',.0,.435,-1.746,door=2)
SLIM=Cottage(2.928,3.904,(
    ((GATE,),(PALE,SAGE),(PALE,),(SAGE,PALE)),
    ((SEA,),(PORTHOLE,PALE),(SAGE,),(PALE,SEA))),
    'faf9f2',.0,.676,1.212,extension=.159,gable=True,door=1)
def cottage(l=0):return shape(COOL,l)
def upstairs(l=0):return shape(RED,l)
def narrow(l=0):return shape(SLIM,l)
STOCK={
    'lime-cottage':(cottage,COOL,'Cottage with sea-green shutters','Warm limestone, an arched oak door and a low hipped pantile roof.','cottage small green single-storey hip'),
    'upper-rooms':(upstairs,RED,'The rooms with the iron rail','A double bay in old rose stucco. A Juliet rail crosses the tall upper window.','house upper lodging balcony terracotta red iron gable'),
    'narrow-gable':(narrow,SLIM,'The narrow gable','A pale attic house just one bay wide with a steep front gable and a green upper window.','narrow house green white gable attic')}
def make(add):
    for j,(key,(build,c,name,text,tags))in enumerate(STOCK.items()):
        add(key,name,'Buildings',tags+' street exterior lowpoly village distant shutter painted plaster mediterranean hill town day roof pantile',
            text+' Exterior only. Set the origin on the pavement beneath the centre. The closed street door faces +Z. Wall footprint %g × %g m. Allow space for eaves on all sides.'%(c.width,c.depth),
            build,[(26,18),(-27,18),(29,17)][j],
            summary='An opaque single-draw exterior with a common wall and roof atlas. The close state adds recessed lights, projecting sills and hollow chimney pots.',
            states=[('room','Across the street','Simpler masonry and windows. Matching 256 px paint sheet.',lambda:build(1)),
                    ('distant','Over the roofs','Retains the roof profile and the chimney. The complete surface uses one 128 px sheet.',lambda:build(2))])

    add('three-doorways', 'Three doorways', 'Buildings',
        'row street town house village lane cottage exterior terrace shutters tile pitch low-poly',
        'Three independently placeable houses in one narrow street. Set the row on level ground facing +Z. Pitch along X at 15.616 m to extend the line. Clear depth 5.368 m.',
        row(0), (-24, 16),
        summary='The low cottage, iron rail and attic house share one painted sheet at each distance.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Three independently placeable houses in one narrow street. Set the row on level ground facing +Z. Pitch along X at 15.616 m to extend the line. Clear depth 5.368 m.'),
            ('room', 'Street', 'Lighter parts at the same placements, for the far side of a room.', row(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', row(2)),
        ])
def row(l=0):
    return [part(k,x,.0,z,state=(None,'room','distant')[l]) for k,(x,z)in zip(STOCK,
        [(-4.88,.244),(.976,.0),(5.856,-.366)])]
