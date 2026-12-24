"""A scrubbed deal table, a bow-backed spindle chair and a check cloth."""
from mesh import *
from colors import *
from joinery import grain,timber,strut
from surfaces import sheet,board
from fabric import Cloth
from build import part
from layout import placed
import random

umber='8b5337'
honey='b47e4b'
soft='c3905c'
white='ffffff'

@lru_cache(None)
def maple():
    p=sheet()
    rng=random.Random(1763)
    # Polished high points, end cleats and a joint held with butterfly keys.
    p.fill((0,256,512,512),'56332b')
    for i,c in enumerate(['a56a48','a36640','a56946','995a38','ad714d','ab6d40']):
        board(p,(27,258+42*i,458,42),c,rng,rng.choice([1,2]),ends=True,nails=[44,467])
    for j in [0,1]:
        q=Paint(256,25)
        board(q,(0,0,256,25),'8e5131',rng,0,nails=[16,118,236])
        p.im.paste(q.im.transpose(Image.Transpose.ROTATE_90),((2 if not j else 486)*3,256*3))
    for i in range(75):
        a=rng.uniform(22,463)
        b=rng.uniform(264,506)
        p.line([(a,b),(a+rng.uniform(2,25),b+rng.uniform(-2,2))],rng.choice(['b5784a','cf8754','935b39']),rng.uniform(.32,.74))
    for x,y in [(367,299),(409,300),(72,466)]:
        p.poly([(x-5,y-9),(x+5,y-9),(x+2,y),(x+5,y+9),(x-5,y+9),(x-2,y)],walnut)
        p.line([(x-4,y+7),(x+4,y+7)],plank,.66)
    for i in range(4):
        board(p,(261,2+i*59,248,59),['a1673e','ad6d44','ba7748','a8663b'][i],rng,1)
    return p

def table(far=False):
    m=Mesh(paint=maple(),ao=.113,rough=.608)
    timber(m,(0,.731,0),(1.35,.05,.826),umber,1)
    for ps,c,u,*_ in m.faces:
        if np.allclose(ps[:,1],.756):
            c[:]=255
            u[:]=uvbox(3,258,506,252)
    for s in [-1,1]:
        x=s*.564
        for r in [-1,1]:
            z=.301*r
            if far:
                timber(m,(x,.355,z),(.069,.71,.067),walnut,3,skip='Y')
                continue
            # Turn square blanks, leave enough meat above the ring for the tenon.
            timber(m,(x,.613,z),(.083,.19,.079),umber,4,skip='Y')
            m.lathe((x,0,z),[(.023,0,bark),(.028,.009,walnut),(.027,.033,cedar),
                (.021,.041,honey),(.035,.421,umber),(.041,.448,walnut),
                (.029,.469,honey),(.038,.483,cedar),(.039,.497,walnut),
                (.033,.504,honey),(.034,.524,walnut)],7,oak,smooth=True,caps=(True,False))
            m.cylinder((x,.64,z+r*.036),(x,.64,z+r*.043),.009,dark,6,caps=(False,True))
        timber(m,(x,.644,0),(.033,.128,.56),umber,5,skip='ZzY')
        timber(m,(0,.647,s*.302),(1.093,.124,.035),umber,4,skip='XxY')
    if not far:
        timber(m,(0,.651,.321),(.571,.087,.016),walnut,4)
        for x in [-.188,.188]:
            m.lathe((x,.65,.328),[(.018,0,bronze),(.014,.006,brass),(.008,.011,walnut),
                (.016,.022,oak),(.011,.03,plank)],7,brass,axis=Z,smooth=True,caps=(False,True))
    return m
dark='653b2c'

def chair(far=False):
    m=Mesh(paint=maple() if not far else None,ao=.087,rough=.583)
    # Real splay in the four turned legs, with flat cuts at the floor.
    for s in [-1,1]:
        for r in [-1,1]:
            q=Mesh()
            a=V(s*(.182+r*.009),0,r*.175-.009)
            b=V(.141*s,.434,.139*r-.017)
            q.cylinder(a,b,(.013,.022),umber,5 if far else 7,caps=(True,False),smooth=True)
            for pts,*_ in q.faces:
                pts[:,1]=np.where(pts[:,1]<.022,0,pts[:,1])
            m.put(q)
        if not far:
            m.cylinder((s*.162,.177,-.178),(s*.171,.177,.148),.011,walnut,6,caps=False)
    if not far:
        m.cylinder((-.164,.177,-.02),(.164,.177,-.02),.0098,honey,6,caps=False)
    # A shaped wooden seat, rounded only where it changes the silhouette.
    n=10 if far else 16
    rows=[]
    for y,r,c in [(.42,.974,walnut),(.444,1,umber),(.456,.964,soft)] if not far else [(.42,1,walnut),(.456,1,soft)]:
        ring=[]
        for x,z in circle(n):
            a=np.sign(x)*abs(x)**.59
            b=np.sign(z)*abs(z)**.62
            ring.append(V(a*.212*r*(1+z*.078),y,b*.208*r))
        rows.append((ring,c))
    for (a,c),(b,d) in zip(rows,rows[1:]):
        for i in range(n):
            k=(i+1)%n
            m.face([a[i],b[i],b[k],a[k]],[c,d,d,c])
    m.face(rows[0][0],walnut,-Y)
    uv=[(386+x*545,119+z*525) for x,y,z in rows[-1][0]]
    m.face(rows[-1][0],'ffffff' if not far else honey,Y,uv=uv)
    # Fan out five rods from the seat to the bow. The back tilts by 7 cm.
    for s in [-1,1]:
        a=V(s*.156,.437,-.148)
        b=V(s*.21,.886,-.195)
        m.cylinder(a,b,(.018,.014),umber,5 if far else 7,smooth=True,caps=(False,True))
    for i in ([-2,0,2] if far else [-2,-1,0,1,2]):
        m.cylinder((.049*i,.441,-.175+.0035*i*i),(.064*i,.855,-.226+.0037*i*i),
                   (.009,.007),oak,4 if far else 6,smooth=True,caps=False)
    # Crown rail follows a shallow arc in both plan and elevation.
    path=[]
    n=3 if far else 7
    for i in range(n):
        u=i/(n-1)*2-1
        path.append(V(.212*u,.879-.024*u*u,-.229+.034*u*u))
    frames=[]
    for pt in path:
        frames.append([pt+V(0,y,z) for y,z in rect(.071,.036,.007 if not far else 0)])
    for a,b in zip(frames,frames[1:]):
        for i in range(len(a)):
            k=(i+1)%len(a)
            m.face([a[i],a[k],b[k],b[i]],honey if i in (2,3) else umber)
    m.face(frames[0],walnut,-X)
    m.face(frames[-1],walnut,X)
    return m

@lru_cache(None)
def clothart():
    p=Paint(256,192,ss=3)
    rng=random.Random(999)
    p.grad((0,0,256,192),'f3e2bd','e9d8b6')
    # A single woven band at the edges, with a fine offset line.
    for e in [0,192]:
        s=1 if e==0 else -1
        for y,c,w in [(1,'ae875f',.76),(3,'fff3cd',1.17),(7,'964f44',2.4),(11,'b36554',.85),(13,'c99676',.79)]:
            p.line([(0,e+s*y),(256,e+s*y)],c,w)
    for e in [0,256]:
        s=1 if e==0 else -1
        for x,c,w in [(2,'e5c88d',.9),(5,'bf6048',1.93),(9,'c48165',.79),(11,'bc795f',.79)]:
            p.line([(e+s*x,0),(e+s*x,192)],c,w)
    for i in range(620):
        x=rng.uniform(0,254)
        y=rng.uniform(0,191)
        c=tint(rng.choice(['e7d5a9','f7eac9','ece0be']),rng.uniform(.95,1.02))
        if i%2:p.line([(x,y),(x,y+rng.uniform(6,38))],c,.31)
        else:p.line([(x,y),(x+rng.uniform(12,65),y)],c,.25)
    return p

@lru_cache(None)
def drape():
    hx=.679;hz=.417
    f=Cloth(1.766,1.214,44,32)
    def anchors(h,n,a,b):
        return np.r_[np.linspace(-h-a,-h,6)[:-1],np.linspace(-h,h,n+1),np.linspace(h,h+b,6)[1:]]
    x,z=np.meshgrid(anchors(hx,34,.191,.217),anchors(hz,22,.204,.176))
    x=x.ravel();z=z.ravel()
    f.flat=np.stack((x,z),1)
    f.uv=(f.flat-f.flat.min(0))/[f.w,f.h]
    f.p=np.stack((x,.014+.0066*np.sin(86*x+39*z)+.003*np.cos(40*z),z),1)
    pin=(abs(x)<=hx+.0001)&(abs(z)<=hz+.0001)
    f.p[pin,1]=.002
    f.reset(pin)
    def tabletop(q,old,t):
        # Keep an explicit ring just above each exact edge. Prevent crossings
        # between samples as the unsupported cotton swings below the top.
        for k,p,half in [(0,x,hx),(2,z,hz)]:
            q0=np.abs(x)-hx if k==0 else np.abs(z)-hz
            q1=np.abs(z)-hz if k==0 else np.abs(x)-hx
            out=(q0>.0001)&(np.abs(q[:,k])<half+.001)&((q1<=.0001)|(q0>q1*.75))
            q[out,k]=np.sign(p[out])*(half+.001)
    for j in range(128):f.step(.0094,tabletop,nit=5,drag=.956 if j<71 else .74)
    original=f.p[pin].copy()
    f.fair(.505)
    f.p[pin]=original
    tabletop(f.p,f.p.copy(),1)
    return f

def cloth(far=False):
    m=Mesh(ao=.038,both=True,rough=.944,paint=clothart())
    f=drape()
    us=[0,2,4,5,6,9,14,30,35,38,39,40,42,44] if far else [0,1,3,4,5,6,7,8,10,13,17,22,27,31,34,36,37,38,39,40,41,43,44]
    vs=[0,2,4,5,6,8,15,24,26,27,28,30,32] if far else [0,1,3,4,5,6,7,8,10,13,16,19,22,24,25,26,27,28,29,31,32]
    uv=f.uv*[254,190]+[1,1]
    normal=f.settle_normals()
    # Keep the undisturbed centre flat and connect to every inner loop vertex.
    def emit(ia,ib,ja,jb):
        ids=f.index[[ja,jb,jb,ja],[ia,ia,ib,ib]]
        ps=f.p[ids]
        if np.linalg.norm(ps[0]-ps[2])>np.linalg.norm(ps[1]-ps[3]):ids=np.roll(ids,1)
        for k in [ids[[0,1,2]],ids[[0,2,3]]]:
            m.face(f.p[k],white,uv=uv[k],norm=normal[k])
    for ia,ib in zip(us,us[1:]):
        for ja,jb in zip(vs,vs[1:]):
            if ia>=6 and ib<=38 and ja>=6 and jb<=26:continue
            emit(ia,ib,ja,jb)
    U=[u for u in us if 6<=u<=38]
    V=[v for v in vs if 6<=v<=26]
    border=[(6,j) for j in V[:-1]]+[(i,26) for i in U[:-1]]+[(38,j) for j in V[:0:-1]]+[(i,6) for i in U[:0:-1]]
    for (i,j),(a,b) in zip(border,border[1:]+border[:1]):
        k=f.index[[j,b,16],[i,a,22]]
        m.face(f.p[k],white,uv=uv[k],norm=normal[k])
    return m

def make(add):
    add('butterfly-table','Butterfly-key kitchen table','Furniture','walnut maple table kitchen breakfast drawer turned legs key cleats work wood',
        'A 135 by 82.6 cm top repaired with three butterfly keys. The surface sits 75.6 cm above the floor.',
        table,(29,21),states=[('distant','Distant','Plain legs and apron with the same repaired top.',lambda:table(True))])
    add('bow-chair','Bow-back kitchen chair','Furniture','chair bow seat dining spindle wooden round kitchen table pub',
        'Five back rods in a shallow fan. A slightly splayed base and a shaped seat at 45.6 cm. Face towards +Z.',
        chair,(35,16),states=[('distant','Distant','Three rods and an unprinted seat for rows of chairs.',lambda:chair(True))])
    add('tea-cloth','Red stripe tablecloth','Textiles','linen kitchen cloth table tea embroidered fabric drape stripe dinner rustic',
        'A light cloth cut for a 135 by 82.6 cm table. Place at the tabletop with a 2 mm allowance for the linen.',
        cloth,(21,25),states=[('distant','Distant','The same cotton cloth with simpler edges.',lambda:cloth(True))],
        summary='Gravity and bend constraints shape the corner folds. The mesh is rigid and the field is flat for tableware.')
    add('kitchen-pair','Kitchen table for two','Furniture','kitchen chair table breakfast cloth room dining cafe pair',
        'Two bow-back chairs and a draped table with a clear top at 75.8 cm. One chair is pulled out.',
        [part('butterfly-table'),part('tea-cloth',0,.756),part('bow-chair',-.112,0,-.555,9),
        part('bow-chair',.1,0,.702,197)],(32,26))
    add('first-breakfast','First breakfast','Kitchen','tea toast breakfast egg bread hot china kitchen dining table room morning meal tablecloth',
        'A laid place and a crumb plate, with tea for two. The small cream jug sits between the settings.',
        [*placed('kitchen-pair'),*placed('eggs-and-toast',.032,.758,.174,-3),
          *placed('morning-cup',.299,.758,.082,-17),*placed('morning-cup',-.411,.758,-.114,158),
          part('sprig-cream',.226,.758,-.086,56),part('rim-plate',-.084,.758,-.193,-13),
          part('bread-crumbs',-.09,.767,-.192,31),part('butter-knife',-.242,.758,-.195,173)],(34,35))
