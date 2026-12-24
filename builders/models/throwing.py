"""The potter's reach. Lay tools flat, centre small-scale pivots on the surface."""
from mesh import *
from colors import *
from build import part
from joinery import grain,timber
import random

def rest(m):
    base=min(q[:,1].min() for q,*_ in m.faces)
    for pts,*_ in m.faces:pts[:,1]-=base
    return m

def saddle():
    m=Mesh(ao=.061,rough=.65)
    legs=[]
    for i,(x,z) in enumerate(circle(3,-pi/2)):
        a=V(x*.237,0,z*.203);b=V(x*.124,.527,z*.11)
        leg=Mesh()
        d=np.linalg.norm(b-a)
        leg.lathe(a,[(.021,0,walnut),(.022,.036,oak),(.02,.051,cedar),(.028,.38,wood),
            (.032,d-.042,oak),(.036,d,walnut)],7,oak,axis=b-a,smooth=True,caps=(True,False))
        for pts,*_ in leg.faces:
            pts[:,1]=np.where(pts[:,1]<.015,0,pts[:,1])
        m.put(leg)
        legs.append(mix(a,b,.359))
    for a,b in zip(legs,legs[1:]+legs[:1]):m.cylinder(a+unit(b-a)*.013,b-unit(b-a)*.013,.012,cedar,6,caps=False)
    # Carved shallow saddle. Two raised wings, a worn hollow and three dowels.
    qs=circle(16)
    rings=[]
    for r,y,c in [(.87,.49,bark),(1,.503,walnut),(1,.532,cedar),(.957,.546,oak),(.83,.548,plank),(.53,.537,'d9945c'),(.26,.532,'ce8955')]:
        rings.append(([V(x*r*.209,y+x*x*r*r*.014,z*r*.172*(1-.12*z)) for x,z in qs],c))
    for (row,c),(new,d) in zip(rings,rings[1:]):
        for i in range(16):
            j=(i+1)%16
            m.face([row[i],new[i],new[j],row[j]],[c,d,d,c])
    for i in range(16):
        j=(i+1)%16
        for a,y,c,axis in [(rings[0][0],.49,bark,-Y),(rings[-1][0],.53,'c98150',Y)]:
            m.face([V(0,y,0),a[i],a[j]],c,axis)
    for x,z in circle(3,-pi/2):
        y=.545+(x*x)*.008
        m.cylinder((x*.13,y-.013,z*.114),(x*.13,y,z*.114),.01,dark,7,caps=(False,True))
    return m

wood='b47849'
dark='6f422f'

def rib():
    m=Mesh(ao=.004,rough=.54,paint=grain())
    # Full bevel round one edge, a flat scraper edge and an oval finger hole.
    rows=[]
    for i,(a,h,c) in enumerate([(.94,0,cedar),(1,.002,plank),(.99,.004,straw),
               (.9,.006,'d7995c'),(.235,.006,'deb47c'),(.187,.004,'b16d3e'),(.175,.001,walnut),(.22,0,cedar)]):
        ring=[]
        for x,z in circle(14):
            if i<4:ring.append(V(.061*a*x+.002*z,h,.036*a*max(-.57,z)*(1-.14*x)))
            else:ring.append(V(.063*a*x+.01,h,.046*a*z+.004))
        rows.append((ring,c))
    for (row,c),(hi,d) in zip(rows,rows[1:]+rows[:1]):
        for i in range(14):
            j=(i+1)%14
            pts=[row[i],hi[i],hi[j],row[j]]
            m.face(pts,[c,d,d,c],uv=[(140+1520*x,70+320*z) for x,y,z in pts])
    return m

def loop():
    m=Mesh(ao=.005,rough=.55,metal=.09)
    m.lathe(O,[(.005,-.084,walnut),(.009,-.08,cedar),(.009,-.045,oak),(.007,.009,plank),
         (.007,.043,oak),(.008,.044,brass),(.008,.059,gold),(.006,.062,brass)],7,oak,axis=X,ref=Y,smooth=True)
    m.pipe([(.056,0,-.003),(.078,0,-.015),(.087,0,-.015),(.097,0,-.007),
            (.097,0,.007),(.087,0,.015),(.078,0,.015),(.056,0,.003)],.00155,zinc,4,ref=Y,caps=False)
    return rest(m)

def wire():
    m=Mesh(ao=.007,rough=.61)
    ps=[(-.122,.012,.054),(-.095,.003,-.014),(-.047,.002,-.058),
        (.013,.00125,-.074),(.061,.00125,-.063),(.109,.003,-.017),(.127,.011,.051)]
    m.pipe(ps,.00142,'96959a',4,phase=pi/4,ref=Y,caps=False)
    for s in [-1,1]:
        a=V(.126*s,.012,.054);D=rot(-s*14)@Z
        m.lathe(a,[(.008,-.047,cedar),(.012,-.044,oak),(.011,-.008,plank),(.009,-.005,brass),(.009,.005,brass),(.011,.008,plank),
            (.012,.044,oak),(.008,.047,cedar)],7,oak,axis=D,ref=-Y,smooth=True)
    return rest(m)

@lru_cache(None)
def spongeprint():
    p=Paint(128,64,ss=4,bg='e3a451')
    rng=random.Random(119)
    p.grad((0,0,128,64),'edae4d','d99043')
    for i in range(480):
        a,b=rng.random()*128,rng.random()*64
        r=.27+rng.random()**4*2.3
        for s,v,c in [(1.22,.37,'f6bf66'),(1,0,'cb803a'),(.77,-.12,'b16e39')]:
            x=r*s;y=r*s*.84
            p.oval((a-x,b-y+v,a+x,b+y+v),c)
    return p

def sponge():
    m=Mesh(rough=.99,paint=spongeprint())
    rng=random.Random(67)
    rows=[]
    for i,(r,y,c) in enumerate([(.75,0,'ad8e76'),(1,.004,'eba05a'),(1,.021,'ffdebc'),
                 (.95,.035,'ffefde'),(.71,.042,'ffffff'),(.31,.044,'ffdca7'),(.13,.043,'ffffff')]):
        q=[]
        for j,(x,z) in enumerate(circle(11)):
            d=rng.uniform(.92,1.10)*r
            q.append(V(.051*x*d,.0 if i==0 else y+rng.uniform(-.002,.002),.037*z*d))
        rows.append((q,c))
    def uv(p):return [(66+x*1070+y*131,32+z*664+y*74) for x,y,z in p]
    for k,((low,c),(high,d)) in enumerate(zip(rows,rows[1:])):
        for i in range(11):
            j=(i+1)%11
            ps=[low[i],high[i],high[j],low[j]]
            t=uv(ps) if k>=3 else uvbox(1+i*11.4,45-k*15,11.4,14)
            m.face(ps,[c,d,d,c],uv=t,smooth='soft')
    for i,side in [(0,-Y),(-1,Y)]:
        pts,c=rows[i]
        m.face(pts,c,side,uv=uv(pts))
    return m

def pen():
    m=Mesh(ao=.006,rough=.51,metal=.07)
    m.lathe(O,[(.0016,-.108,iron),(.003,-.103,gold),(.0041,-.101,blue),(.006,.027,cobalt),(.006,.039,'2d4679'),
        (.0062,.041,gilt),(.0062,.046,gold),(.005,.049,bronze),(.0052,.06,brass),
        (.0044,.07,gild),(.005,.071,earth),(.0057,.079,'8b482a'),(.0047,.088,'894225'),
        (.002,.097,indigo),(0,.105,'193250')],7,blue,axis=X,ref=-Y,smooth=True)
    return rest(m)

gild='f7ba60'

def flatbrush():
    m=Mesh(ao=.007,rough=.69)
    m.lathe(O,[(.0045,-.097,walnut),(.007,-.092,cedar),(.0074,-.08,oak),(.0056,-.008,plank),
            (.007,.024,oak)],7,oak,axis=X,ref=-Y,smooth=True)
    rings=[]
    for x,y,z,c in [(.019,.005,.006,oak),(.036,.006,.021,plank),(.038,.007,.021,brass),(.041,.008,.022,gilt),
        (.054,.007,.022,brass),(.056,.005,.02,gold),(.058,.005,.019,walnut),
        (.075,.005,.021,straw),(.092,.003,.022,cream),(.10,.002,.023,'89ad9b')]:
        ring=[V(x,v,u) for u,v in rect(2*z,2*y,.0014)]
        rings.append((ring,c))
    for (row,c),(high,d) in zip(rings,rings[1:]):
        for i in range(8):
            j=(i+1)%8
            ps=[row[i],high[i],high[j],row[j]]
            side=(ps[0]+ps[-1])*V(0,1,1)
            m.face(ps,[c,d,d,c],side)
    m.face(rings[-1][0],'689786',X)
    for i in [-1,0,1]:
        m.cylinder((.048,0,.012*i),(.048,.008,.012*i),.00175,bronze,6,caps=(False,True))
    return rest(m)

def claywedge():
    m=Mesh(rough=.83,ao=.03)
    rows=[]
    for i,(h,w,z,b,dx,c) in enumerate([(0,.236,.151,.02,.0,'a26348'),(.02,.25,.155,.025,.003,'b97757'),
      (.049,.246,.157,.024,0,'cb8a67'),(.053,.233,.149,.023,.002,'98563f'),
      (.061,.239,.15,.026,.003,'ba7450'),(.103,.235,.148,.026,.006,'c9865e'),
      (.117,.215,.14,.025,.008,'e19970')]):
        rows.append(([V(x+dx+(z*.087 if i>0 else 0),h,z+.12*x) for x,z in rect(w,z,b)],c))
    for (row,c),(high,d) in zip(rows,rows[1:]):
        for i in range(8):
            j=(i+1)%8
            m.face([row[i],high[i],high[j],row[j]],[c,d,d,c])
    m.face(rows[0][0],dark,-Y)
    m.face(rows[-1][0],'cb8b62',Y)
    return m

def make(add):
    add('saddle-seat','Ash saddle stool','Furniture','splayed stool three legs dowel saddle seat oak workshop desk wheel',
        'Dished seat with three wedged legs and a triangular foot brace. The middle of the seat is 53 cm high.',saddle,(32,22))
    add('boxwood-rib','Boxwood rib','Tools','clay wood rib kidney throwing pottery scraper forming thumb grip tool',
        'A bevelled wooden blade with an oval thumb hole and a flat edge. Set flat on its back.',rib,(16,58))
    add('turning-loop','Trimming loop','Tools','clay turning trimming potter blade loop tool carving ceramic',
        'Octagonal wire loop, brass ferrule and turned handle. For cutting a foot ring in leather-hard clay.',loop,(17,52))
    add('cutting-wire','Clay cutting wire','Tools','clay pottery wire cut cheese tool handle',
        'A bowed length of wire between two beech toggles. The grip centres are 25 cm apart.',wire,(29,49))
    add('honeycomb-sponge','Honeycomb sponge','Tools','bath sponge natural clay painting water wash pottery',
        'A soft palm-sized sponge. The larger pores are painted into a 128 by 64 sheet.',sponge,(30,30))
    add('liner-brush','Cobalt liner brush','Tools','pottery watercolor ceramic fine liner brush paint sable cobalt art hand',
        'A long tip charged with blue. Use it at a porcelain table or ink desk.',pen,(15,26))
    add('wash-brush','Slip wash brush','Tools','art ceramics slip wash glaze paint flat hake brush bristles',
        'A broad square brush with a three-rivet ferrule. The bristles hold a trace of green glaze.',flatbrush,(-21,39))
    add('cut-clay','Cut earthenware clay','Materials','clay red terracotta wet ceramic pottery sliced brick wedging',
        'A block of red body with a wire cut partway through and a damp, irregular edge.',claywedge,(31,27))
    add('at-wheel','At the throwing wheel','Equipment','clay pottery workstation studio wheel turning stool animation bowl tools',
        'A wet bowl turning on the head, a sponge and tools on the two ledges. The saddle leaves room for the full pedal stroke.',
        [part('treadle-wheel',state='throwing'),part('saddle-seat',.064,0,.816,-8),
        part('slip-bowl',.332,.655,-.134,25),part('honeycomb-sponge',.341,.655,.048,28),
        part('turning-loop',.339,.655,.185,64),
        part('boxwood-rib',-.335,.655,.077,21),part('liner-brush',-.280,.655,-.115,83),
        part('wash-brush',-.363,.655,-.116,88)],(-50,26))
