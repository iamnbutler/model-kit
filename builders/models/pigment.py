"""A stock pot with an inset cork. A damp stain at the heel of the
label, a hand-ground surface and a few grains of colour in the lip.
All parts use one texture page in both open and shut versions.
"""
from metalpress import *
from finish import Surface,Pixels,matte
from smalltype import caps
from build import part
import random
INK='233f72'
SLIP='eff0e0'
W='ffffff'
HEEL=.0451
@lru_cache
def colour():
    q=random.Random(7531)
    p=Paint(512,256,ss=4,bg='182b4b')
    p.grad((0,2,512,52),'223d56','234360')
    p.grad((0,52,512,146),'234360','142e45')
    p.fill((0,146,512,155),'995536')
    a=np.full((128,256),.248)
    z=np.zeros_like(a)
    for i in range(450):
        x,y=q.uniform(0,512),q.uniform(4,143)
        f=q.uniform(.21,.94 if i<415 else 1.85)
        c=q.choice(['16283e','254361','295372','275069','254262','173352'])
        p.oval((x-f,y-f,x+f,y+f),c)
    for j in [27,34,144]:
        p.line([(0,j),(512,j)],'315273',1.46)
    p.line([(0,31),(512,31)],'9c7749',1.8)
    for j in [140,143]:p.line([(0,j),(512,j)],'233658',.803)
    # A clipped paper ticket and an inset rule. No brand or maker.
    for v,ink,dx,dy in [(0,'1b2d35',0.,1.55),(0,'ece0bd',0,0),(3,'a58c62',0,0),(4,'e2d2a9',0,0),
                        (6.7,'49596a',0,0),(7.95,'efdeba',0,0)]:
        edge=[(256+dx+x,88+dy+y) for x,y in rect(166-2*v,82-2*v,12.5-v*.42)]
        p.poly(edge,ink)
    a[24:65,87:169]=.714
    for i in range(144):
        x,y=q.uniform(182,330),q.uniform(56,119)
        f=q.uniform(.26,1.63)
        p.oval((x-f,y-f,x+f,y+f),q.choice(['ecdbb1','e3d1a8','f2e4c4','f7e9d1']))
    caps(p,'COBALT',(256,84),21,INK,115,tracking=2.66,bold=1.21,serif=True)
    for x in [207,220,292,305]:
        p.poly([(x-3.4,107),(x,105),(x+3.4,107),(x,109)],'b09056')
    for h,c in [(64,'987f53'),(101,'b29562')]:
        for x,u in [(194,239),(273,318)]:
            p.line([(x,h),(u,h)],c,1.1)
    p.oval((251,60,261,68),'bf954d')
    p.oval((253,61,259,67),INK)
    p.poly([(247,65),(241,62),(248,60)],INK)
    p.poly([(265,65),(271,62),(264,60)],INK)
    caps(p,'12',(256,109),8,'665637',14,tracking=2.3,bold=1.1)
    for x,y,size in [(189,111,1.64),(323,74,1.59),(190.4,106,.82),(182,116,3.1),(236,55,.714),(174,114,1.42)]:
        p.oval((x-size,y-size,x+size*1.3,y+size),INK)
    # Cork strip. A second strip of cornflower pigment, with a very
    # small amount of dry powder still riding on top of the paste.
    p.grad((0,157,512,221),'c7884a','d2a163')
    a[78:111]=.82
    for i in range(1412):
        x=q.uniform(0,512);y=q.uniform(159,219)
        r=q.uniform(.3,1.16)
        c=q.choice(['7c492f','eabb84','966146','ecc181','b67d4a','e4ac68'])
        p.oval((x-.974*r,y-.434*r,x+1.77*r,y+r),c)
    p.grad((0,224,512,256),'3559a2','122d68')
    a[111:]=.685
    for i in range(982):
        x=q.uniform(0,512);y=q.uniform(225,256)
        r=q.uniform(.19,1.26)
        c=q.choice(['0e2556','244588','1c3a87','2c4786','153b84','3b5c9c'])
        p.oval((x-r,y-r,x+r,y+r),c)
    return p,matte(a,metal=z)

def mesh():
    f,orr=colour()
    return Surface(paint=f,orm=orr,repeat=False,ao=.0051)
CORK=[(0,0,'815737',214),(16.14,0,'85563a',213),(17.31,1.3,'a78458',211),
        (18.51,8.54,'bf9462',189),(18.84,10.97,'f9dca1',182),(19.22,16.11,W,169),
        (18.85,17.15,'ffe4b2',167),(17.6,17.72,W,164)]
def cap(m,at,n):
    p=[at+.01772*Y+.0176*(x*Z+y*X) for x,y in circle(n,pi)]
    m.face(p,'ffe1b9',Y,uv=[(247+28*y,189+28*x) for x,y in circle(n,pi)])
def bung(m,at=O,n=20):
    pressing(m,CORK,n,ref=-Z,at=at,u=(0,512))
    cap(m,at,n)
def stopper():
    m=mesh()
    bung(m)
    return m

def pot(opened=False,far=False):
    if far:
        m=Mesh(rough=.34)
        pressing(m,[(0,0,'925335'),(29,0,'1d3140'),(29,8,'214162'),(29,34,'214162'),
            (29,39,'214162'),(21,45,'203d5d'),(23,46,'304964'),(23,55,'2b4357'),
            (18,55,'224258'),(18,55.2,'b3804a'),(19,62.82,'c8945d'),(0,62.82,'e0a86e')],8,ref=-Z)
        # Put the ticket into existing facets, with no floating planes.
        for i in [19,20]:
            m.faces[i][1][:]=rgb('decfaf')
        return m
    m=mesh()
    table=[(0,1.31,'dbaa73',153),(21.31,1.31,W,151),(22,0,W,151),(26.4,0,W,150),
        (27.35,.65,W,147),(27.9,2.34,W,143),(29,4.72,W,137),
        (29,38.36,W,41),(28.7,40.72,W,39),(27.32,42.25,W,37),
        (23.46,44.61,W,35),(21.84,45.63,W,34),(21.81,46.41,W,33),
        (22.59,46.97,W,32),(23,47.69,W,31),(23.07,52.96,W,27),
        (22.21,54.5,W,24),(21.1,55,W,23),(19.3,55,W,17),(18.76,54.33,W,16),
        (18.51,53.64,W,13)]
    if opened:
        table+=[(18.44,44.16,'bfbfbf',10),(24.34,39.51,'989898',7),
            (25.03,38.45,'7b676b',4),(25.02,32.5,'858a9f',3),
            (24.68,32.2,'8192ab',228),(22.1,32.07,W,229),(17.4,32.66,'d7e7fe',234),
            (12,32.42,'c1c9fe',239),(7.36,31.14,'b1c5ff',244),(0,30.94,'ccd5ff',250)]
    # Closed state joins the stopper to the neck on the inner ring.
    pressing(m,table,24,ref=-Z,u=(0,512))
    if not opened:
        # Same diameter on the last row of stoneware and first of cork.
        pressing(m,CORK[3:],24,at=HEEL*Y,ref=-Z,u=(0,512))
        cap(m,HEEL*Y,24)
    return m
def make(add):
    add('cobalt-pot','Cobalt pigment jar','Containers','pigment cobalt oxide label paint royal blue oil ink powder medium jar ceramic wash pottery glazing',
        'Cobalt blue in a small stoneware pot. A hand-lettered paper ticket and fitted cork. The label faces +Z. Origin under the circular foot.',
        pot,(8,29),base=('sealed','Stoppered'),states=[
            ('open','Open','A small hollow in the paste. Use the separate cork beside the jar.',lambda:pot(True)),
            ('distant','Distant','No textures. Closed for distant shelves.',lambda:pot(False,True))],
        summary='One page for the stoneware, paper, cork and pigment. A roughness map leaves the label matte.')
    add('bung','Wide cork stopper','Objects','bung stopper cork pigment pot wide jar neck lid paint',
        'A tapered stopper for a small pigment jar. Centre of the narrow end at the pivot. Neck diameter 37 mm.',
        stopper,(27,28))
