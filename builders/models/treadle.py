"""A foot-powered pottery wheel and its fittings.
The pedal translates on rails. A slot in its crossbar captures a crank pin.
Make a static instance with one primitive, or evaluate the two moving groups.
"""
from mesh import *
from colors import *
from joinery import timber,grain,strut
from build import part
import random,copy

white='ffffff'
ironblue='32444a'
black='282f38'
rub='b27c4a'
dark='723e32'
wood='b67544'
pale='d29f64'
mud='d79363'
throw=.078
period=1.28

@lru_cache(None)
def wheelpaint():
    p=Paint()
    p.im.paste(grain().im)
    rng=random.Random(78)
    for x,y,r,c in [(200,56,52,'d8b37e'),(199,140,32,'a56439')]:
        p.oval((x-r-2,y-r-2,x+r+2,y+r+2),c)
        if r==52:
            for j,col in [(50,'9a6653'),(49,'e2b37b'),(46,'d6af79'),(45,'e9c297'),(43,'c29063'),(40,'d69b66'),(29,'edc28b'),(27,'ca8454'),(25,'e6ab76'),(20,'e7b68a')]:
                p.oval((x-j,y-j,x+j,y+j),col)
            for _ in range(17):
                t=rng.uniform(0,6);j=rng.uniform(15,46)
                a=rng.uniform(.17,2.)
                pts=[(x+j*cos(q),y+j*sin(q)) for q in np.arange(t,t+a,.085)]
                p.line(pts,rng.choice(['cd865f','edb382','eed6af','d7996a']),rng.uniform(.4,1.85))
            for _ in range(61):
                a=rng.random()*tau
                b=rng.uniform(12,43)
                d=rng.uniform(.2,1.25)
                u,v=x+b*cos(a),y+b*sin(a)
                p.oval((u-d,v-d,u+d,v+d),'f9d5a4')
        else:
            for j,col in [(30,'784532'),(29,'c87238'),(27,'73412d'),(26,'ac6034'),(15,'934331'),(14,'ab5f39')]:
                p.oval((x-j,y-j,x+j,y+j),col)
            for j in range(-27,30,10):
                k=sqrt(32*32-j*j)
                p.line([(x-k,y+j),(x+k,y+j)],'864732',.83)
            for a,b in circle(8):
                A,B=x+a*23,y+b*23
                p.oval((A-1.7,B-1.7,A+1.7,B+1.7),'542f2e')
                p.oval((A-1.3,B-1.42,A+1.3,B+1.1),'e4a755')
    return p

def fixed(m,far):
    for s in [-1,1]:
        x=s*.38
        # Wedged, pegged legs and the two sliding surfaces under the treadle.
        for j,z in enumerate([-.272,.272]):
            timber(m,(x,.292,z),(.071,.584,.071),wood,j+int(s),skip='Y')
            if not far:
                m.box((x,.064,z),(.074,.079,.074),dark,skip='yY')
                m.box((x,.081,z),(.076,.016,.076),ironblue,skip='yY')
                m.cylinder((x,.538,z+np.sign(z)*.029),(x,.538,z+np.sign(z)*.041),.011,brass,6,caps=(False,True))
        timber(m,(x,.048,0),(.061,.074,.50),oak,1,skip='Zz')
        timber(m,(x,.531,0),(.065,.092,.54),dark,3,skip='Zz')
        # Work ledges outside the splash pan. Usable height 65.5 cm.
        timber(m,(s*.343,.617,-.0005),(.213,.076,.631),wood,5,trim='Z',skip='')
        if not far:
            timber(m,(s*.438,.674,-.0005),(.021,.045,.628),dark,2,trim='Xx')
            for z in [-.236,.235]:
                m.box((s*.342,.56,z),(.162,.047,.041),walnut)
    timber(m,(0,.034,0),(.74,.068,.079),dark,1,skip='Xx')
    timber(m,(0,.539,-.273),(.754,.085,.054),dark,2,skip='Xx')
    timber(m,(0,.557,.272),(.748,.065,.068),oak,5,skip='Xx',trim='Z')
    timber(m,(0,.539,0),(.092,.063,.514),wood,1,skip='Zz')
    timber(m,(0,.616,-.278),(.473,.078,.074),cedar,0,skip='Xx')
    if not far:
        timber(m,(0,.676,-.303),(.863,.059,.032),dark,4,trim='Z')
        for s in [-1,1]:
            strut(m,(.238*s,.511,-.267),(.379*s,.365,-.273),.044,.041,wood,4,ref=Z,skip='Zz')
        m.lathe(O,[(.05,.067,ink),(.04,.072,ironblue),(.023,.074,brass)],8,brass,caps=(False,True))
        m.lathe((0,.47,0),[(.03,.011),(.038,.025),(.037,.043)],8,ironblue,caps=(True,False))
    # Footrest opposite a polished, sliding pedal.
    for s in [-1,1]:
        timber(m,(s*.267,.181,.271),(.24,.047,.058),dark,2,skip='')
        timber(m,(s*.289,.175,.405),(.05,.054,.337),oak,4)
        timber(m,(s*.294,.097,.535),(.055,.194,.061),oak,1,skip='Y')
        timber(m,(s*.208,.184,.536),(.211,.04,.072),dark,0)
    timber(m,(.202,.222,.388),(.167,.036,.349),oak,5)
    if not far:
        for z in (.282,.411,.518):
            m.box((.202,.242,z),(.129,.005,.024),ironblue,skip='y')
    for x in ([-.206] if far else [-.263,-.149]):
        timber(m,(x,.194,.309),(.029,.022,.515),oak,3)
    # Round basin on the frame and clay-splashed front edge.
    if far:
        m.lathe(O,[(.184,.578,'7d4432'),(.235,.668,bottle),(.235,.675,straw)],9,wood)
        return
    n=18
    m.lathe(O,[(.176,.578,dark),(.22,.591,walnut),(.235,.675,rub),(.211,.675,pale),
        (.201,.616,'b47b50'),(.125,.611,'b67c5b')],n,wood)
    if not far:
        # Compress only long wood strips to leave room for the circular prints.
        m.lathe(O,[(.227,.625,ironblue),(.232,.628,spruce),(.235,.658,bottle),(.237,.661,ironblue)],n,spruce,caps=False)
        m.lathe(O,[(.236,.66,white,251),(.238,.664,white,238),(.237,.677,white,216),(.215,.677,straw,214),(.21,.664,rub)],n,wood,caps=False,uv=(15,253))
        for t in (-.85,.93,2.24,3.83):
            axis=V(cos(t),0,sin(t))
            m.cylinder(axis*.224+Y*.648,axis*.239+Y*.648,.0093,gilt,6,caps=(False,True))
    m.cylinder((0,.605,0),(0,.635,0),.039,ironblue,8)

def wood_uv(m):
    for p,c,u,*_ in m.faces:
        if np.all(u[:,1]<175) and np.any(u[:,0]>14):u[:,0]=16+(u[:,0]-16)*.516

def rotating(m,far):
    n=10 if far else 20
    # Cast tyre, heavy wood disk and keyed boss beneath a forked crank.
    profile=[(.287,.084,dark),(.311,.092,ironblue),(.311,.141,black),(.296,.146,walnut)]
    if far:profile=[(.307,.084,dark),(.307,.146,dark)]
    m.lathe(O,profile,n,walnut,caps=(True,False))
    top=profile[-1]
    m.face([V(top[0]*x,top[1],top[0]*z) for x,z in circle(n)],white,Y,uv=[(199+x*30,140+z*30) for x,z in circle(n)])
    if not far:
        m.lathe(O,[(.045,.076,ironblue),(.057,.084,ironblue),(.057,.154,black),(.043,.16,brass),(.021,.166,gold)],9,brass,caps=False)
        m.lathe(O,[(.312,.102,brass),(.312,.115,gold)],n,brass,caps=False)
    if far:
        m.cylinder((0,.066,0),(0,.711,0),.021,ironblue,5,caps=False)
        m.cylinder((0,.687,0),(0,.72,0),.154,pale,9)
        return
    for a,b in [(.067,.194),(.283,.711)]:
        m.cylinder((0,a,0),(0,b,0),.018,ironblue,8,caps=False)
    for y in [.186,.287]:
        m.box((throw/2,y,0),(throw+.041,.024,.038),ironblue)
    m.cylinder((throw,.19,0),(throw,.286,0),.012,brass,8,caps=False)
    # Throwing head. The upper plane is exactly 72 cm above the ground.
    m.lathe(O,[(.105,.676,ironblue),(.158,.687,ironblue),(.16,.707,zinc),(.156,.72,rub)] if not far else
         [(.154,.687,ironblue),(.154,.72,rub)],n,rub,caps=(True,False))
    radius=.154 if far else .156
    m.face([V(x*radius,.72,z*radius) for x,z in circle(n)],white,Y,uv=[(200+50*x,56+50*z) for x,z in circle(n)])
    if not far:
        for x in [-.13,.13]:
            m.cylinder((x,.717,0),(x,.723,0),.006,brass,6,caps=(False,True))

def sliding(m,far):
    # The slot is +/- 99 mm along X. Pin radius 12, excursion +/- 78 mm.
    # 3 mm of free play each side of the crankpin along Z.
    if far:
        m.box((-.083,.23,0),(.2,.034,.045),ironblue,skip='x')
        foot=Mesh()
        timber(foot,(-.206,.225,.203),(.162,.04,.559),oak,4)
        wood_uv(foot)
        m.put(foot)
        return
    for s in [-1,1]:
        m.box((-.022,.23,s*.027),(.289,.033,.024),ironblue)
        m.box((s*.111,.23,0),(.024,.032,.034),brass)
    foot=Mesh()
    timber(foot,(-.206,.225,.203),(.162,.04,.559),oak,4)
    timber(foot,(-.206,.244,.327),(.153,.009,.293),pale,2,skip='y')
    if not far:
        timber(foot,(-.206,.252,.461),(.16,.042,.039),walnut,4)
        for z in [.031,.196,.369]:
            foot.box((-.206,.249,z),(.146,.009,.034),ironblue,skip='y')
            for x in [-.258,-.154]:
                foot.cylinder((x,.25,z),(x,.255,z),.007,brass,5,caps=(False,True))
    wood_uv(foot)
    m.put(foot)

def clay(m):
    from kiln import turn
    p=Mesh()
    # An unfinished breakfast bowl with a random start to the slip marks.
    turn(p,[(58,0,'bd7856'),(49,5,'b06842'),(43,15,'cf8153'),(66,32,'d29766'),
        (72,44,'dfa474'),(72,51,'cf8a61'),(76,53,'de9968'),(79,62,'edae81'),
        (77,65,'dea070'),(80,72,'e8ac81'),(71,72,'f5c795'),(67,53,'cc905e'),
        (57,38,'ce8059'),(32,21,'be784f'),(23,19,'d89c71')],14)
    for pts,c,uv,*_ in p.faces:
        t=np.arctan2(pts[:,2],pts[:,0])
        pts[:,1]+=np.maximum(pts[:,1]-.052,0)*.057*np.sin(3*t-.95)
        c*=1+.042*np.cos(t[:,None]*2)
    m.put(p,Y*.72)

def wheel(move=False,far=False,loaded=False):
    m=Mesh(ao=.087 if not move else .055,paint=wheelpaint(),rough=.71)
    fixed(m,far)
    wood_uv(m)
    if move:m.joint(len(m.faces),'Wheel and crank',O,[(i*period/4,i*90,0,0) for i in range(5)])
    rotating(m,far)
    if loaded:clay(m)
    if move:m.slide(len(m.faces),'Treadle',O,[(i*period/64,0,0,-throw*sin(tau*i/64)) for i in range(65)])
    sliding(m,far)
    return m

def make(add):
    add('treadle-wheel','Treadle pottery wheel','Equipment','clay pottery ceramic foot treadle wheel potter throwing animation workshop flywheel crank craft',
        'A sliding ash pedal drives the weighted wheel through a pin and slotted bar. Centre a pot on the spindle at 72 cm. The side ledges are 65.5 cm high.',
        wheel,(-32,24),base=('parked','Parked'),states=[
         ('turning','Turning','One revolution every 1.28 seconds. The treadle moves 15.6 cm along its guides.',lambda:wheel(True)),
         ('throwing','Throwing','An unfinished bowl turns with the wheel. Leave the head clear of other props.',lambda:wheel(True,loaded=True)),
         ('distant','Distant','Reduced fixed wheel for workshop windows.',lambda:wheel(far=True))],
        summary='The parked wheel uses one draw. The running state has three rigid groups with rotation and translation tracks.')
