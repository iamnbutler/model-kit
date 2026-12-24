"""Blackened steel sheet with a rolled rim. Removable greaseproof paper and
a selection of reusable trays from two recipes. All contents remain separate.
"""
from mesh import *
from colors import *
from build import part
from finish import Pixels
from floors import quantise
from pavers import cloud,ramp
from mortar import white
from support import surface,seat
from layout import placed
import random

w=.558
d=.354
base=.0048
paperHeight=.00522
@lru_cache(None)
def wash(paper=False):
    h,q=128,192
    v,u=np.mgrid[:h,:q]
    rng=np.random.default_rng(56)
    seed=random.Random(788)
    x=(u-q*.5)/(q*.5);y=(v-h*.5)/(h*.5)
    dark=ramp(np.maximum(abs(x),abs(y)),.836,1)
    grain=rng.normal(size=(h,q))
    veil=cloud(192,31,[(.22,6),(.51,11),(.354,1.12),(.43,.51)])[:h,:]
    if paper:
        k=(1+.022*grain+.018*veil-.14*dark)
        col=rgb('f8edc9')*k[:,:,None]
        for a,b in [(34,36),(95,34),(154,34),(34,94),(95,94),(158,96)]:
            r=22+seed.uniform(-4,4)
            wet=np.hypot(u-a,v-b)+veil*1.46
            grease=np.clip(1-ramp(wet,r-3,r+4),0,1)
            col+=(rgb('cca46c')-col)*grease[:,:,None]*(.64+.121*grain[:,:,None])
    else:
        col=rgb('4e4b50')*(1+.11*grain+.086*veil-.523*dark)[:,:,None]
        mask=np.clip((veil-.29)*.6+dark*.47,0,1)
        col+=(rgb('53342b')-col)*mask[:,:,None]*.617
    # Pulls of a spatula, folds in the sheet or scraps of flour and sugar.
    im=Image.fromarray(col.clip(0,255).astype('uint8')).resize((q*3,h*3),Image.Resampling.LANCZOS)
    p=Paint(q,h)
    p.im.paste(im)
    for i in range(33 if paper else 85):
        a=seed.uniform(6,q*.82);b=seed.uniform(5,h-3)
        length=seed.uniform(6,43)
        slope=seed.uniform(-.731,.42)
        ps=[(a+j,b+j*slope+.59*cos(j*.15)) for j in range(int(length))]
        if paper:
            p.line(ps,'e1cba9',.58)
            p.line([(x,y-.466) for x,y in ps],'fff9db',.49)
        else:
            p.line(ps,seed.choice(['726c66','6c6f74','544139']),seed.uniform(.28,.86))
    for j in range(266):
        a=seed.uniform(3,q-2);b=seed.uniform(2,h-1);r=seed.uniform(.12,.68)
        p.oval((a-r,b-r*.63,a+r,b+r*.63),seed.choice(['b87742','9d6434','664635','f0cc89']) if paper else seed.choice(['8c8273','55423a','7c6a5e']))
    p.fill((0,0,9,9),white)
    return p

def tin(far=False):
    m=Mesh(rough=.587,metal=.47,paint=wash(),ao=.017)
    rows=[]
    line=[(.522,.319,.026,0,'443736'),(.538,.334,.021,.004,'534544'),(.55,.347,.018,.026,'5b5051'),
          (.558,.354,.021,.027,'756052'),(.558,.354,.021,.031,'a0917a'),(.548,.345,.018,.033,'83776b'),
          (.541,.341,.018,.031,'736260'),(.53,.33,.02,.009,'433535'),(.52,.32,.021,base,white)]
    if far:
        line=[line[i] for i in (0,4,6,8)]
        m.paint=Pixels(m.paint.image().convert('RGB').resize((72,48),Image.Resampling.LANCZOS).quantize(84,dither=Image.Dither.NONE))
    for a,b,c,y,col in line:
        rows.append([V(x,y,z) for x,z in rect(a,b,c)])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(8):
            k=(j+1)%8
            c0,c1=line[i][-1],line[i+1][-1]
            if c1==white:c1='685247'
            m.face([a[j],b[j],b[k],a[k]],[c0,c1,c1,c0])
    m.face(rows[0],'684e41',-Y,uv=[V(96+x*280,64+z*298) for x,y,z in rows[0]])
    m.face(rows[-1],white,Y,uv=[V(96+x*351,64+z*371) for x,y,z in rows[-1]])
    if far:
        for f in m.faces:f[2][:]*=.375
    return m

def paper():
    # A flat rectangle for setting out food. A few lifted creases around
    # the margin break up the edge without wasting triangles under the buns.
    m=Mesh(paint=wash(True),rough=.784,both=True)
    q=random.Random(575)
    corners=[(-.245,-.147),(.245,-.147),(.245,.147),(-.245,.147)]
    row=[V(x,0,z) for x,z in corners]
    def put(p):
        m.face(p,white,Y,uv=[V(96+x*349,64+z*368) for x,y,z in p])
    put(row)
    rim=[]
    for i,p in enumerate(row):
        v=row[(i+1)%4]
        rim.append([])
        for t in [0,.16,.46,.585,.833,1]:
            x,y,z=mix(p,v,t)
            x*=1 if t in (0,1) or i%2==0 else q.uniform(1.025,1.041)
            z*=1 if t in (0,1) or i%2 else q.uniform(1.018,1.069)
            k=q.uniform(.0016,.0065)
            if t in (.16,.833):k=base-paperHeight
            if t in (0,1):
                j=i if t==0 else (i+1)%4
                x=corners[j][0]*1.023;z=corners[j][1]*1.027
                k=[.023,.013,.017,.024][j]
            rim[-1].append(V(x,k,z))
        for k,(a,b) in enumerate(zip(rim[-1],rim[-1][1:])):
            if k<2:put([p,a,b])
            if k>2:put([v,a,b])
            if k==2:put([p,a,b,v])
    for f in m.faces:f[0][:,1]+=paperHeight-base
    return m

def ready(fruit=False,far=False):
    ps=[part('oven-tray',state='distant' if far else None)]
    if not far:ps+=[part('butter-paper',0,base,0)]
    y=base if far else paperHeight
    q=random.Random(31)
    if fruit:
        for j in range(3):
            for i in range(4):
                ps.append(part('currant-slice',(i-1.5)*.118,y,(j-1)*.095,q.uniform(-4.6,4.65),state='distant' if far else None))
    else:
        for j in [-1,1]:
            for i in range(3):
                ps.append(part('rosette-bun',(i-1)*.161,y,j*.076,q.uniform(-159,148),q.uniform(.9198,.984),state='distant' if far else None))
    return ps

def make(add):
    add('oven-tray','Blackened oven tray','Kitchen','steel bakeware oven bakery tray bread biscuit sheet baking pan rim scratched',
        'Flat well 520 × 320 mm. Place food at Y 0.0048, or line it with the separate butter paper.',
        tin,(31,30),states=[('distant','Distant','Plain rim on the original footprint.',lambda:tin(True))])
    add('butter-paper','Used butter paper','Kitchen','baking parchment liner paper greaseproof wax tray kitchen pastry bun sugar wrapper',
        'A little oil, stray sugar and a few raised creases around a flat centre. Set its lowest folds on the tray at Y 0.0048. Sit food 0.42 mm above that.',
        paper,(32,44))
    add('flower-tray', 'Six flower buns', 'Food',
        'breakfast pastry oven baking tray rolls case bakery display sweet kitchen catering rosette glazed bun low-poly shelf counter distant lod',
        'Reusable pastries on a lined tray. Each piece sits individually on the paper.',
        ready(0), (31, 38),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Reusable pastries on a lined tray. Each piece sits individually on the paper.'),
            ('distant', 'Distant', 'A tray of light pastries at counter distance. The steel is bare beneath them.', ready(0, True)),
        ])
    add('twelve-slices', 'A dozen currant slices', 'Food',
        'breakfast pastry oven baking tray rolls case bakery display sweet kitchen catering currant fruit slice sugar low-poly shelf counter distant lod',
        'Reusable pastries on a lined tray. Each piece sits individually on the paper.',
        ready(1), (31, 38),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Reusable pastries on a lined tray. Each piece sits individually on the paper.'),
            ('distant', 'Distant', 'A tray of light pastries at counter distance. The steel is bare beneath them.', ready(1, True)),
        ])
    add('fresh-counter', 'Serving hatch with fresh buns', 'Architecture',
        'bakery buns shelf street corner oven pass counter shutter snacks takeout window shop low-poly',
        'Fit this hatch into a 2 m opening. A fresh batch waits on a removable tray.',
        [part('bread-hatch'), *placed('flower-tray', -0.384, 0.893, 0.183, -5)], (-29, 22),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
