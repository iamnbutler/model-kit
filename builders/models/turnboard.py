"""A sign turned about the horizontal spindle. Lettering, borders and
wear are hand-set on one small enamel sheet. The pivot on both parts
is the centre of the spindle. Positive Z towards the pavement."""
from mesh import *
from smalltype import caps
from build import part
from brassing import Antique,slotted
from metalpress import pressing
from pavers import ramp
from closework import quantise,plane_field
from finish import Pixels
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
import random

W=.491
H=.203
D=.0164
BEHIND=.159
LIFT=.713
MOUNT=.388
PATINA='694931'
BRASS='ca8651'
HONEY='e5ad5f'
BROWN='93502e'
END='794029'
IVORY='ffebbf'
GREEN='174c47'
BLUE='193651'
OX='93352c'
EDGE='e6b671'
ACC='c09064'
POS=(18,39)
C=263
VSPAN=252

def part_y(n):return 39+VSPAN*n
def offset(n):return part_y(n)+101.5

def motif(p,x,y,s,gold,scale=1.,lean=1.):
    r=s*scale
    def line(a,w=1.7,col=EDGE):
        p.line([(x+i*r,y+j*scale*lean) for i,j in a],col,w*scale)
    for t in [-1,1]:
        line([(0,0),(11,1*t),(21,7*t),(29,14*t),(39,16*t),(47,13*t)],1.69,gold)
        line([(6,0),(12,5*t),(15,11*t),(14,16*t),(12,17*t)],1.4,gold)
        line([(23,1*t),(32,8*t),(39,8*t)],1.6,gold)
        p.oval((min(x+37*r,x+41*r),y+(8*t*lean-2)*scale,max(x+37*r,x+41*r),y+(8*t*lean+2)*scale),gold)
    line([(0,0),(48,0)],2.,gold)
    p.poly([(x+r*a,y+lean*scale*b) for a,b in [(10,0),(17,-3.5),(24,0),(17,3.5)]],gold)

def border(p,n,c,inner=EDGE,field=IVORY,shadow=END):
    y0=part_y(n)
    def line(inset,w,c):
        x=POS[0]+inset;y=y0+inset
        v=POS[0]+491-inset;t=y0+203-inset
        r=25-inset*.428
        points=[(x,y+r),(x+r,y),(v-r,y),(v,y+r),(v,t-r),(v-r,t),(x+r,t),(x,t-r),(x,y+r)]
        p.line(points,c,w)
    p.fill((POS[0]-4,y0-5,POS[0]+495,y0+208),c)
    line(9,4.1,inner)
    line(15,1.61,field)
    for i in [-1,1]:
        for j in [-1,1]:
            x=C+.5+i*210;y=y0+101.5+j*68
            p.oval((x-3.1,y-3.1,x+3.1,y+3.1),inner)
            p.poly([(x+i*6,y),(x+i*18,y-j*3),(x+i*13,y-j*8),(x+i*11,y-j*5)],inner)
            p.poly([(x,y+j*6),(x-i*3,y+j*17),(x-i*8,y+j*13),(x-i*5,y+j*11)],inner)

def shine(p,tiny=False):
    # Isolated specks in the enamel and a faint comb in the ground coat.
    a=np.array(p.im.resize(p.size,Image.Resampling.LANCZOS),float)
    y,x=np.mgrid[:a.shape[0],:a.shape[1]]
    q=np.random.default_rng(4509)
    salt=q.standard_normal(y.shape)
    d=gaussian_filter(salt,(.49,5.9))
    e=gaussian_filter(salt,2.7)
    scale=1.+.017*salt+.028*d/d.std()+.013*e/e.std()
    pores=ramp(salt,2.58,3.43)
    ink=a*scale[:,:,None]*(1.-pores*.214)[:,:,None]
    ink[:13,:13]=255
    im=Image.fromarray(np.rint(ink.clip(0,255)).astype('uint8'))
    if tiny:im=im.resize((264,272),Image.Resampling.LANCZOS)
    im=im.quantize(176,dither=Image.Dither.NONE)
    return Pixels(im)
def title(p,n,word,height=76,width=285,bold=1.432):
    mid=offset(n)
    dark='0e252c' if not n else '5f2420'
    # A thin second stroke rides just below the lighter paint.
    for h,c in [(3.55,dark),(0.,IVORY)]:
        caps(p,word,(C,mid+h),height,c,width=width,tracking=3.862,bold=bold,serif=True)
    for dir in [1,-1]:
        for k in [-1,1]:
            motif(p,C+dir*3,mid+k*62.5,dir,EDGE,.688)
        mark=C+dir*(width/2+42.)
        p.poly([(mark,mid-11),(mark-4.3,mid),(mark,mid+11),(mark+4.3,mid)],EDGE)
        p.oval((mark-2,mid-2,mark+2,mid+2),IVORY)
@lru_cache
def print_sheet(tiny=False):
    p=Paint(528,544,ss=4)
    for n,c in enumerate((GREEN,OX)):
        border(p,n,c)
        title(p,n,['OPEN','CLOSED'][n],width=[244,326][n])
    return shine(p,tiny)
def sheet(stamp=None,lev=0,rev=False):
    # The opposite sign is printed upside-down across the X spindle.
    paint=stamp or print_sheet(bool(lev))
    m=Mesh(rough=.386,metal=.114,ao=.013 if not lev else 0,paint=paint)
    half=W*.5;high=.5*H
    size=paint.image().size[0]/528.
    def row(n):
        side=-1 if n else 1
        y=.5*H
        def ring(z,delta):
            v=rect(W-2.*delta,H-2.*delta,.0216-delta*.53)
            return [V(x,r,side*z) for x,r in v]
        pts=ring(.5*D,.0024 if not lev else 0.)
        place=part_y(n)
        uv=[V(POS[0]+(x+half)*1.e3,place+(high-r*side)*1.e3)*size for x,r,z in pts]
        m.face(pts,'ffffff',Z*side,uv)
        q=ring(.5*D-.0027,0) if not lev else pts
        if not lev:
            for j in range(len(q)):
                m.face([q[j-1],q[j],pts[j],pts[j-1]],HONEY,q[j]+q[j-1]+.058*side*Z)
        return q
    a=row(0);b=row(1)
    for j in range(len(a)):
        m.face([a[j-1],a[j],b[j],b[j-1]],BRASS if j in (1,5) else PATINA,a[j]+b[j-1])
    for s in [-1,1]:
        k=X*s
        if lev:m.cylinder(half*k,.3770*k,.00583,BRASS,n=6,caps=False,smooth=True)
        else:
            pressing(m,[(7.93,245.4,BROWN),(8.63,249.77,HONEY),(7.86,252.89,BROWN),
                        (5.652,255.75,BRASS),(5.623,337.4,BRASS),(6.8,342.7,HONEY),
                        (9.82,347.76,BRASS),(8.58,351.61,HONEY),(5.28,354.84,PATINA),
                        (5.28,376.9,PATINA)],8,axis=k,crease=.64)
    if rev:return Mesh(paint=paint,rough=.386,metal=.114,ao=m.ao).put(m,R=rot(180,X))
    return m
def bracket(far=False):
    # Pivot midway across a pair of bearing blocks. Front mounting face
    # is 97 mm ahead of the horizontal axle.
    m=Antique() if not far else Mesh(rough=.481,metal=.453,ao=.025)
    for s in [-1,1]:
        pole=X*s
        x=pole*MOUNT
        if far:
            m.box(x+Z*.093,(.036,.069,.008),BRASS,skip='Z')
            m.box(x+.045*Z,(.014,.016,.089),PATINA)
            m.cylinder(.3771*pole,.411*pole,.0117,HONEY,6)
            continue
        # Front of the plate is against the oak, screw slots face the room.
        m.box(x+Z*.093,(.038,.083,.008),BROWN,b=.0026,skip='Z')
        for t in (-1,1):
            slotted(m,x+Y*t*.0297+.089*Z,-Z,.0047)
        m.pipe([x+z*Z for z in [.0894,.085,.0822,.079,.072,.017,.009]],
               [.0141,.0141,.0113,.0102,.00723,.00724,.00972],[BRASS,HONEY,BROWN,BROWN,BRASS,HONEY,BRASS],8,ref=Y,caps=False)
        pressing(m,[(9.61,377.17,BROWN),(13.42,379.,HONEY),(13.4,382.4,BROWN),(11.93,384.,BRASS),
             (11.89,395.43,BRASS),(14.32,398.,HONEY),(13.9,401.6,BRASS),(8.74,404.3,BROWN),
             (6.11,407.1,BROWN),(8.91,410.44,HONEY),(7.9,417,BRASS),(0,421.1,HONEY)],
             8,axis=pole)
        m.cylinder(.3771*pole,.37719*pole,.00962,PATINA,8,caps=(True,False))
    return m
def kit(lev=0,rev=False):
    return [part('clear-light',state='room' if lev else None),part('board-pivots',0,LIFT,-BEHIND,state='distant' if lev else None),
            part('turning-sign',0,LIFT,-BEHIND,state=('small-' if lev else '')+('closed' if rev else 'open') if rev or lev else None)]
def make(add):
    add('board-pivots','Brass sign pivots','Hardware','shop window sign screw hinge mount bracket brass spindle roller bearing',
        'A pair of cast mounts at 776 mm centres, for a rotating window sign. The wood facing the street sits 97 mm ahead of the axle. Align the origin with the spindle.',
        bracket,(-31,21),states=[('distant','Distant','Simplified feet and collars.',lambda:bracket(True))])
    add('turning-sign','Double-sided shop sign','Objects','retail store opening sign enamel plaque green closed open brass board shutter spindle flip',
        'An enamel sign on two pivots. Rotate halfway around X to change the lettering. The anchor is the middle of the shaft. Front faces +Z.',
        sheet,(-14,9),base=('open','Open'),states=[
          ('closed','Closed','The red face held to the street.',lambda:sheet(rev=True)),
          ('small-open','Distant open','Reduced open version.',lambda:sheet(lev=1)),
          ('small-closed','Distant closed','Reduced closed version.',lambda:sheet(lev=1,rev=True))],
        summary='Hand-drawn lettering on a single material. Rotates about the horizontal spindle through the centre.')
    add('open-in-window', 'Swivel sign in a shop window', 'Architecture',
        'sign shop open closed window glass opening hours store pottery brass spindle low-poly',
        'The sign swivels between two cast supports set behind the main pane. Fits the 836 mm opening in a lime shop front.',
        kit(0, 0), (17, 14),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('open', 'Open', 'The sign swivels between two cast supports set behind the main pane. Fits the 836 mm opening in a lime shop front.'),
            ('closed', 'Closed', 'Closed for the day.', kit(0, 1)),
        ])
