"""Spun well, planished copper and tin. A single primitive per level.
Dimensions in mm. +X along the handle. A full inner wall, open rolled
hem, wide heel and a flat cooking surface share the same profile.
"""
from metalpress import pressing
from finish import *
from build import part
ORE='cf703d';LIGHT='ffac69';HOT='923b29';BASE='714133';RUST='a6472f'
TIN='dad7c7';WHITE='fff0d7';COOL='ccc7b7';ASH='999e9b'
BRASS='ca8545';ROD='9f602f';COPPER='d68856';WIRE='f0b362'
FIRE='28262c';WAL='523232';EBONY='37292a';OIL='623931'
R=108.;TOP=112.
def field():
    # One turn round the pan. Noise wraps in longitude. Slightly
    # overlapping offset hammer blows are a normal and roughness field.
    rng=np.random.default_rng(248)
    g=lambda x,s:gaussian_filter(x,s,mode='wrap')
    H,W=128,256
    y,x=np.mgrid[:H,:W]+.5
    b=rng.normal(size=y.shape)
    mott=g(b,3)*10
    hammer=np.zeros_like(x)
    for j in range(8):
        centers=(np.arange(38)+.5*(j%2)+rng.normal(0,.105,38))*W/38
        for c in centers:
            dx=(x-c+W/2)%W-W/2
            dy=y-(71.4+6.3*j+rng.normal(0,.63))
            d=(dx/4.22)**2+(dy/4.48)**2
            hammer=np.maximum(hammer,np.maximum(0.,1.-d)*rng.uniform(.71,1.))
    sheen=g(b,[.45,8.])*6
    soot=np.clip((y-100.+2.*mott+1.8*np.sin(.093*x))/18.,0,1)
    plates=(y>=63)
    lift=1.-.032*hammer-.09*soot+.014*sheen+.019*mott
    colors=np.minimum(255,lift[...,None]*[255,249,245])
    rough=np.where(plates,.341+.082*hammer+.246*soot,.43+.044*sheen)+.023*mott
    metal=np.where(plates,.835-.284*soot,.764)
    relief=-.00057*hammer+.000046*g(b,.84)+.000035*sheen
    # Sixth row is a neutral, semi-rough response on wood and brass.
    colors[:17]=255;rough[:17]=.449;metal[:17]=.271;relief[:17]=0.
    tex=Image.fromarray(np.rint(colors).astype('uint8')).quantize(64,dither=Image.Dither.NONE)
    return Surface(paint=Pixels(tex),normal=normals(relief,.00255,.19,False),
                   orm=matte(rough,metal=metal),ao=.027,repeat=True)
def profile(level=0):
    if not level:
        return [(0,0,BASE,120),(98,0,BASE,120),(104,1.5,RUST,118),(109,6,HOT,115),
                (111.4,13,RUST,111),(111.4,96,ORE,74),(111.4,104,COPPER,71),
                (116,105,LIGHT,69),(117,108,ORE,67),(115,111.5,LIGHT,66),
                (111,TOP,WHITE,57),(R,109,TIN,54),(R,11,COOL,23),
                (104,5.6,ASH,22),(98,3.4,COOL,20),(0,3.4,TIN,20)]
    if level==1:
        return [(0,0,BASE),(98,0,BASE),(111.4,9,RUST),(111.4,102,ORE),
                (117,106,COPPER),(115,TOP,LIGHT),(R,TOP,WHITE),(R,9,COOL),
                (99,3.4,ASH),(0,3.4,TIN)]
    return [(0,0,BASE),(98,0,RUST),(111.4,9,HOT),(114,109,ORE),(R,TOP,LIGHT),
            (R,5,COOL),(0,5,TIN)]
def handle(m,level):
    root=V(109.,69.,0)*.001
    run=rot(11,Z)@X
    if level==2:
        m.cylinder(root,root+.233*run,(.012,.02),EBONY,5)
        return
    # Cast knuckle lying just inside the outer copper wall. The three
    # shallow domes also read as interior pins when the well is empty.
    if not level:
        pressing(m,[(0,108.55,ROD),(24,108.55,ROD),(24,113,BRASS),(21.8,115,ROD),
                (13.8,116.,BRASS),(9.1,131,ROD),(0.,131.,ROD)],12,axis=X,at=.069*Y)
        for k in range(3):
            ofs=rot(k*120,X)@(-Y)*.017+.069*Y
            x=math.sqrt(R**2-(ofs[2]*1000)**2)
            p=[(0,x-3.7,COOL),(3.5,x-2.5,TIN),(4.2,x+1.,TIN),
               (4.2,115,ROD),(3.4,117,WIRE),(0,118,BRASS)]
            pressing(m,p,6,axis=X,at=ofs)
        grip=[(0,14,ROD),(9,14,ROD),(8,42,BRASS),(11,48,BRASS),(15.2,48,WIRE),
            (16,57,BRASS),(14,59,ROD),(16,61,EBONY),(16,68,WAL),(13.8,76,EBONY),
            (15.7,166,EBONY),(17,193,WAL),(17.4,197,OIL),(15,199,FIRE),
            (17,201,WAL),(17,208,EBONY),(15,211,WAL),(15,212,BRASS),(13,218,WIRE),
            (6,219,ROD),(6,224,BRASS),(0,224,ROD)]
    else:
        grip=[(0,-.5,ROD),(19,-.5,BRASS),(17,8,ROD),(9,14,ROD),(10,47,BRASS),
              (15.5,53,WIRE),(14,60,EBONY),(17,196,WAL),(16,211,EBONY),(10,218,WIRE),(0,224,ROD)]
    pressing(m,grip,[9,7][level],axis=run,at=root)
    # Ring lies on the grip axis, wide enough for a kitchen hook.
    k=[14,8][level]
    path=[root+run*(.238+.017*cos(a*tau/k))+Z*.013*sin(a*tau/k) for a in range(k)]
    m.pipe(path,.00283,BRASS,5-level,closed=True,ref=Y)
def pan(level=0):
    m=field() if not level else Mesh(ao=.021 if level==1 else 0,metal=.46,rough=.459)
    n=[28,18,10][level]
    pressing(m,profile(level),n,u=(0,256) if not level else None,crease=.545)
    handle(m,level)
    return m
def make(add):
    add('saucepan','Retinned copper saucepan','Kitchen',
        'cooking pot pan saucepan copper tin milk sauce stockpot cooking vessel kitchen cookware rivet wood brass hanging ring',
        'An open, straight-sided pan with a rolled lip, turned grip and hanging loop. The handle extends along +X. Origin on the hob beneath the centre of the well.',
        pan,(27,35),base=('near','Close'),states=[
        ('room','Room','The same tin lining with a simple shoulder and loop.',lambda:pan(1)),
        ('distant','Distant','Open bowl and tapered wood handle.',lambda:pan(2))],
        summary='The straight part of the well has 108 mm radius from 11 to 109 mm above the hob. The rim is 112 mm high. The handle slopes up at 11 degrees.')
