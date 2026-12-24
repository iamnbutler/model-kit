"""Striped kitchen linen cut for elbowing up to a long table.
The long edges stay on the timber. Only the short ends hang.
Long axis at X. Origin is the centre of the underside in use.
"""
from mesh import *
from build import part
from scipy.ndimage import gaussian_filter
import random

RAIL=.675
SIDE=.367
FACE=.002
HALF=.874
MADDER='ab493a'
ALIZARIN='882f2d'
FLAX='e8d6af'
CREAM='f9e9c4'
OAT='d4bb94'
LEAF='65745f'
LINE='b68255'
def weave(l=0):
    p=Paint(512,224,4,bg=FLAX)
    rng=random.Random(15517)
    def diamond(x,z,w,h,c):
        p.poly([(x-w,z),(x,z-h),(x+w,z),(x,z+h)],c)
    # The ends share one loom draft, with different broken threads at
    # each corner. Leave a wide, quiet ground under the crockery.
    for i in [-1,1]:
        def column(u,w,c):
            x=256.+i*u
            p.fill((x-.5*w,0,x+.5*w,224),c)
        def stripe(v,w,c):
            z=112.+i*v
            p.fill((0,z-.5*w,512,z+.5*w),c)
        for v,w,c in [(104.,5.,OAT),(102.,1.1,CREAM),(99.,1.3,MADDER),(95.,2.7,MADDER),
               (92.5,.81,CREAM),(90.9,.65,LINE),(87.,.78,MADDER)]:
            stripe(v,w,c)
        for u,w,c in [(248.,7.,OAT),(246.,1.18,CREAM),(241.,3.,MADDER),(237.,.82,ALIZARIN),
                      (229.,10.,MADDER),(232.5,1.26,ALIZARIN),(226.,.53,OAT),(219.,1.06,MADDER),
                      (216.,.7,LINE),(205.,1.1,LEAF),(196.,1.1,LEAF),(191.,.9,MADDER),
                      (143.,.65,LINE),(136.,2.,MADDER),(132.,1.,ALIZARIN),(128.,.69,MADDER)]:
            column(u,w,c)
        # A small, square-petalled flower. One petal crosses each of
        # the diagonal step stitches of the border.
        for j in range(-3,4):
            x=256.+i*166.
            z=112.+25.*j
            for r in range(4):
                t=pi*.25+r*pi*.5
                a=x+cos(t)*7.47
                b=z+sin(t)*7.47
                diamond(a,b,4.1,4.25,MADDER)
                diamond(a,b,1.8,1.6,LINE)
                diamond(x+cos(t)*5.49,z+sin(t)*5.49,1.36,1.41,ALIZARIN)
            for s in (-1.,1.):
                diamond(x+13.*s,z,2.11,3.49,LEAF)
                p.line([(x+12.*s,z),(x,z)],LEAF,.91)
                diamond(x,z+11.*s,1.21,1.36,LINE)
            diamond(x,z,4.72,4.67,ALIZARIN)
            diamond(x,z,3.41,3.45,MADDER)
            diamond(x,z,1.53,1.41,CREAM)
        for j in range(19):
            x=256.+200.5*i
            z=22.+10*j
            diamond(x,z,4.53,4.7,LEAF)
            diamond(x,z,2.87,2.94,FLAX)
            diamond(256.+i*229.,z,2.18,2.1,CREAM)
        for j in range(87):
            z=9.+rng.random()*204
            a=256.+i*rng.uniform(131.,244.)
            p.line([(a,z),(a,z+rng.uniform(1.,2.96))],blend(MADDER,FLAX,rng.uniform(.39,.87)),.45)
    # Colour variation runs with the warp on one thread and across
    # it on the next. Keep it gentle in a smaller mip.
    tone=np.asarray(p.image().convert('RGB'),float)
    grain=np.random.default_rng(491).standard_normal(tone.shape[:2])
    ridge=.034*gaussian_filter(grain,(.4,1.9))+.043*gaussian_filter(grain,(4.92,.19))
    z,u=np.mgrid[-112:112,-256:256]
    q=.982+ridge+.009*np.sin(tau*(np.abs(u)*.172-z*.015))
    q+=.019*np.cos(z*.192-u*.037)
    q-=.078*np.exp(-np.abs(np.abs(u)-248.)/2.3)+.035*np.exp(-np.abs(np.abs(z)-104.)/1.3)
    img=Image.fromarray((tone*q[:,:,None]).round().clip(0,255).astype('uint8'))
    w,h=[(512,224),(256,112),(128,56)][l]
    p=Paint(w,h,1)
    p.im=img.resize((w,h),Image.Resampling.LANCZOS)
    return p

def sample(t,v,l):
    s=1. if t>0 else -1.
    a=abs(t)
    z=SIDE*v
    x=a;y=FACE
    q=0.;bright=1.
    if a>RAIL:
        # Unequal falls, eased into the corner without a point making
        # contact with the end grain. Length is measured along the fold.
        q=np.clip((a-RAIL-.005)/(HALF-RAIL-.005),0.,1.)
        drop=(.179 if s>0 else .203)
        phase=2.73*v+1.186*s
        edge=math.sin(phase)*.675+.325*math.sin(v*8.34-.128*s)
        wave=.41*math.sin(11.48*v-3.13*s+.438*q)+.59*math.sin(6.171*v-1.364*q+.998*s)
        fold=.0036+.012*q+q**1.285*(.011*wave+.007*edge)
        if a<RAIL+.005:
            # The flat part reaches the edge before the rollout.
            u=(a-RAIL)/.005
            x=RAIL+.0036*math.sin(.5*pi*u)
            y=FACE-.0036*(1.-math.cos(.5*pi*u))
        else:
            x=RAIL+fold
            y=-.0016-q*drop+q*q*(.0048*edge+.0028*wave+.001*s*v)
            z+=q**1.65*(.0051*edge-.0048*v)
        bright=(.972+.028*math.cos(3.8*q))*(1.+q*.062*wave)
    xyz=V(s*x,y,z)
    uv=V(256.+t/HALF*248.,112.+v*104.)*(.5**l)
    return xyz,uv,tint('ffffff',bright)

def linen(level=0):
    m=Mesh(paint=weave(level),both=True,rough=.867)
    n=(18,10,4)[level]
    stops=[RAIL+e for e in [[0.,.0025,.005,.092,.174,.194,.199],
          [0.,.005,.115,.199],[0.,.005,.199]][level]]
    ts=np.array([-a for a in stops[::-1]]+stops)
    vs=np.linspace(-1.,1.,n+1)
    rows=[[sample(t,v,level)for v in vs] for t in ts]
    for i,(a,b)in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            p,u,c=zip(*(a[j],a[j+1],b[j+1],b[j]))
            m.face(p,c,uv=u,smooth='fall' if i!=len(stops)-1 else None)
    # Two small turned edges. Close the visible light line against the
    # table surface. The hollow table does not need a second hidden side.
    for e,s in [(0,-1.),(-1,1.)]:
        a,u,c=rows[len(stops)-1][e]
        b,v,d=rows[len(stops)][e]
        m.face([a,b,b-FACE*Y,a-FACE*Y],'b3a68e',s*Z,uv=[u,v,v,u])
    return m

def two(l=0):
    t='distant' if l==2 else None
    k=[None,'room','distant'][l]
    return [part('butterfly-table',state=t),part('madder-runner',0.,.756,state=k),
            part('bow-chair',.027,.0,.755,179.,state=t),part('bow-chair',-.073,.0,-.746,2.,state=t)]
def make(add):
    add('madder-runner','Madder table runner','Textiles',
      'linen kitchen tea cloth table runner cross stitch madder damask woven embroidered dining cotton floral',
      'Linen with a small four-petal stitch and two unequal falls. Fits a 135 cm long table along X. Width 73.4 cm. The woven face lies 2 mm above the tabletop. Both long edges leave room for seated diners.',
      linen,(54.,24.),base=('near','Stitched border'),states=[
        ('room','Room','Half-size weave with the same two hems.',lambda:linen(1)),
        ('distant','Distant','Three bands read across a small room.',lambda:linen(2))],
        summary='One indexed surface and a single embedded cloth print. No separate threads or trim meshes.')
    add('madder-table', 'Breakfast with a runner', 'Furniture',
        'kitchen table runner linen dining chairs breakfast room cloth two low-poly',
        'A pair of bow chairs with room to sit and a printed runner turned over the ends. Set tableware at 758 mm.',
        two(0), (32.0, 23.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A pair of bow chairs with room to sit and a printed runner turned over the ends. Set tableware at 758 mm.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', two(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', two(2)),
        ])
