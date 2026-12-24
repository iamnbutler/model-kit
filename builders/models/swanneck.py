"""A bridge tap with two porcelain buttons. Swells and tapers in the
casting are parts of one turned section. Nickel ferrules, integral mouth
and crossheads. One material. The room and distant shapes use only vertex colours.
"""
from fireclay import *
from butlers import BIB
from metalpress import pressing
from brassing import casting
from finish import Surface,Pixels
STEP=.152
POST=-.094
REACH=.239
OUTLET=V(0,.253,POST+REACH)
BRASS='d89a52';COPPER='b67732';FLASH='f6c584';PATINA='82522f';OCHRE='af672c';INK='302321';WHITE='f5e8cb'
def patina():
    c,n,o=casting()
    # A small island for the ceramic buttons. Keep the old brass UVs
    # away from the low edge of the field.
    def reserve(img,col,size):
        p=img.convert('RGB')
        w=int(p.width*size)
        p.paste(col,(0,0,w,w))
        return p.quantize(128,dither=Image.Dither.NONE)
    return Surface(paint=Pixels(reserve(c,(255,255,255),.161)),normal=reserve(n,(128,128,255),.173),
              orm=reserve(o,(255,72,0),.163),ao=.022,metal=.71,rough=.371,repeat=True)
def coat(m,start,china=False):
    for p,c,uv,*_ in m.faces[start:]:
        if china:continue
        d=abs(np.cross(p[1]-p[0],p[-1]-p[0])).argmax()
        t=(p+V(.2,0.,.142))*V(235.,215.,301.)
        uv[:,:]=25.+t[:,[(d+1)%3,(d+2)%3]]
def pillar(m,side,l):
    a=V(STEP*side,0.,POST)
    p=[(0,0,PATINA),(34,0,PATINA),(35,4,BRASS),(32,8,FLASH),(24,10,BRASS),
       (20,16,BRASS),(17,25,OCHRE),(16,39,PATINA),(16,102,BRASS),
       (22,109,FLASH),(22,131,BRASS),(18,137,PATINA),(21,139,BRASS),
       (21,145,FLASH),(14,147,OCHRE),(12,149,COPPER),(11,162,BRASS),
       (12,164,BRASS),(8,172,PATINA),(8,192,BRASS),(0,192,COPPER)]
    if not l:p=[p[k] for k in (0,1,2,3,5,6,8,9,10,11,13,15,16,18,19,20)]
    if l==1:p=[p[k] for k in (0,1,3,5,7,8,9,11,13,15,18,19,20)]
    if l==2:p=[p[k] for k in (0,1,5,9,11,19,20)]
    pressing(m,p,[9,7,5][l],at=a)
    c=a+.194*Y
    if l==2:
        m.cylinder(c-.045*X,c+.045*X,.008,BRASS,4)
        m.cylinder(c-.045*Z,c+.045*Z,.008,BRASS,4)
        return
    p=[(0,-4,PATINA),(13,-4,BRASS),(15,0,BRASS),(14,10,FLASH),(11,12,BRASS),(0,12,BRASS)]
    pressing(m,p if not l else [p[k] for k in (0,2,4,5)],8-2*l,at=c)
    for k in range(4):
        arm=rot(k*90+17.*side)@X
        p=[(6.,8,BRASS),(4.,24,COPPER),(5.1,32,BRASS),(8.,38,FLASH),
           (7.1,44,BRASS),(4.3,47,COPPER),(0.,47.5,PATINA)]
        p=[p[0],p[-3],p[-1]] if l else [p[k] for k in (0,1,3,4,6)]
        pressing(m,p,5,at=c,axis=arm)
def cap(m,side,l):
    c=V(STEP*side,.206,POST)
    q='324777' if side==1 else '9a3426'
    p=[(10.5,0.,WHITE),(11,1,WHITE),(9.,3.5,WHITE),(4.5,4.,WHITE),(3.6,4.,q),(0.,4.,q)]
    if l:p=[p[k] for k in (0,2,5)]
    pressing(m,p,8-2*l,at=c)
def bridge(m,l):
    # One horizontal waterway with a central compression fitting.
    a=V(0.,.117,POST)
    p=[(12,-145,COPPER),(11,-127,BRASS),(11,-30,BRASS),(18,-26,FLASH),
       (19,-18,COPPER),(19,18,COPPER),(18,26,FLASH),(11,30,BRASS),(11,127,BRASS),(12,145,COPPER)]
    pressing(m,p if not l else [p[0],p[-1]],8-2*bool(l),axis=X,at=a)
    p=[(0,-27,PATINA),(14,-27,COPPER),(22,-20,BRASS),(23,18,BRASS),(18,22,COPPER),
      (18,31,BRASS),(20,32,FLASH),(20,39,COPPER),(14,40,PATINA),(14,46,BRASS),(0,46,OCHRE)]
    if l:p=[p[k] for k in (0,2,3,4,7,9,10)] if l==1 else [p[k] for k in (0,2,7,9,10)]
    pressing(m,p,9-2*l,at=a)
    curve=[V(0.,.160,POST)]
    R=REACH/2
    for t in np.linspace(0,pi,[12,9,6][l]):
        curve.append(V(0.,.297+R*sin(t),POST+R*(1-cos(t))))
    curve+=[V(0.,.283,POST+REACH)]
    m.pipe(curve,.0132,BRASS,[8,7,5][l],ref=X,caps=False)
    p=[(0,32,BRASS),(16,32,COPPER),(17,26,BRASS),(17,9,BRASS),(19,8,FLASH),
       (19,1,BRASS),(17,0,PATINA),(12,0,BRASS),(12,4,INK),(0,4,INK)]
    if l==1:p=[p[k] for k in (0,1,5,7,9)]
    if l==2:p=[p[k] for k in (0,1,6,9)]
    pressing(m,p[::-1],9-2*l,at=OUTLET,axis=Y)
def taps(level=0):
    m=patina() if not level else Mesh(rough=.419,metal=.531,ao=.016)
    for s in (-1,1):pillar(m,s,level)
    bridge(m,level)
    if not level:coat(m,0)
    if level<2:
        for s in (-1,1):cap(m,s,level)
    return m
def ready(l=0,soap=True):
    case,board=at_sink(l)
    st=[None,'room','distant'][l]
    return [case,part('fireclay-sink',*SINK,state=st),part('bridge-tap',*BIB,state=st),board,
        *(cluster(onbar(l),-.532,.854,.306,92.) if soap else [])]
def make(add):
    add('bridge-tap','Brass bridge tap','Kitchen','water sink faucet tap mixer kitchen bathroom swan neck cross handle hot cold wash',
        'A high swan neck with porcelain hot and cold buttons. Base centres at X ±152, Z −94 mm. The outlet points down at (0, 253, 145) mm.',
        taps,(28.,29.),base=('near','Close'),states=[
        ('room','Room','Simplified brass with ceramic buttons.',lambda:taps(1)),
        ('distant','Distant','Faceted swan neck with plain bars.',lambda:taps(2))],
        summary='The rear offset seats the bridge at the scullery cabinet’s 174 mm tap mark. The base sits 80 mm from the wall.')
    add('scullery', 'Scullery sink', 'Kitchen',
        'sink wash kitchen soap dish bridge tap cupboard utility belfast scullery low-poly',
        'A fireclay sink on its own green cupboard, with brass taps, a draining board and lemon soap. Origin against the wall below the tap.',
        ready(0), (24, 30),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A fireclay sink on its own green cupboard, with brass taps, a draining board and lemon soap. Origin against the wall below the tap.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', ready(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', ready(2)),
        ])
