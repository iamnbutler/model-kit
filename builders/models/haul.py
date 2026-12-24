"""The Brindle in June. The hull's registration plane is the waterline."""
from mesh import *
from colors import *
from build import part
import random

def paints():
    p=Paint(512,256)
    # Planked wash strake. Weathered joints and waterline, painted brass sheer.
    p.grad((0,18,512,76),'155555','2f7464')
    p.grad((0,56,512,76),'265960','203338')
    rng=random.Random(748)
    for y in [36,48,60]:
        p.line([(0,y),(512,y)],'193f41',1.2)
        p.line([(0,y+1),(512,y+1)],'447667',.65)
    for j in range(166):
        x=rng.uniform(0,512);y=rng.uniform(31,63)
        p.line([(x,y),(x+rng.uniform(1,20),y+(.2-j%2*.4))],rng.choice(['2e5b4d','397369','1f4c47']),.5)
    for y,t,c in [(22,6,'653232'),(25,2,'f0b366'),(28,1,'ffc974'),(30,.7,'1d3836'),(65,3,'ca6c40'),(70,6,'9a4534')]:
        p.line([(0,y),(512,y)],c,t)
    # Endpoint flourishes.
    for x,s in [(17,1),(487,-1)]:
        def flourish(a,b,c,d):
            p.poly([(x+a*s,43+b),(x+(a+c*.5)*s,43+b+d*.5-2),(x+(a+c)*s,43+b+d),(x+(a+c*.5)*s,43+b+d*.5+1)],'ffd67b')
        for a in range(4):
            flourish(4*a,0,5+a,-6)
            flourish(4*a,0,5+a,6)
        flourish(12,0,24,0)
    # A deck with plugged seams.
    p.fill((0,78,510,127),'875031')
    for i in range(9):
        y=79+5.2*i
        p.grad((0,y,512,y+4.7),rng.choice(['cca16d','c3925d','c49059']),'b37a4d')
        for j in range(8):
            x=rng.randint(0,500)
            p.line([(x,y+2.1),(x+24,y+2.2)],'d39e68',.5)
        for x in range(25+(i*70)%105,512,105):
            p.line([(x,y),(x,y+5)],'945f41',.65)
            p.oval((x-3,y+.9,x-2,y+1.8),'6c4a40')
    # Cabin enamel with contrasted rails and a framed, glazed sash.
    p.grad((0,130,257,256),'263b3d','3d7d6b')
    for x in range(0,257,9):p.line([(x,131),(x,256)],'24544a',.6)
    for x,y,u,v,c,w in [(3,135,254,250,'132f36',3),(5,141,251,242,'ecaf54',1.3),
                       (8,143,248,240,'b47839',.85),(5,213,251,213,'182f36',3),(5,215,251,215,'e5a757',1)]:
        p.line([(x,y),(u,y),(u,v),(x,v),(x,y)],c,w)
    # Glazed side window and gathered curtains.
    def frame(x,y,w,h):
        p.fill((x-3,y-3,x+w+3,y+h+4),'172e36')
        p.fill((x-2,y-2,x+w+2,y+h+1),'d99a4e')
        p.fill((x,y,x+w,y+h),'643935')
        p.grad((x+2,y+2,x+w-2,y+h-2),'563336','ffbe59')
        for s in [-1,1]:
            a=x+(w if s<0 else 0)
            for i in range(4,0,-1):
                t=1+i*w*.072
                p.poly([(a+s,y+1),(a+s*t,y+1),(a+s*(t*.46),y+h*.55),(a+s*t*.8,y+h-1),(a+s,y+h-1)],
                        ['fae9bd','ba6656','f1bc7d','c55d44'][i-1])
            p.line([(a+s,y+h*.55),(a+s*t*1.8,y+h*.54)],'894d30',1.5)
        for f in (.336,.664):p.line([(x+w*f,y),(x+w*f,y+h)],'542e27',2.3)
        p.line([(x,y+h*.28),(x+w,y+h*.28)],'6f3c2d',2)
        p.line([(x+3,y+h-2),(x+w-3,y+h-2)],'ffe6a4',1)
    frame(92,152,72,52)
    # Spandrel diamonds and the painted scallop below a lamp.
    for x in [32,71,128,185,224]:
        p.poly([(x-7,227),(x,219),(x+7,227),(x,235)],'153f43')
        p.poly([(x-5,227),(x,221),(x+5,227),(x,233)],gold)
        p.poly([(x-3,227),(x,223),(x+3,227),(x,231)],madder)
    # Porthole in its own patch. Warm interior below reflected cool sky.
    for r,c in [(32,'764323'),(31,'ffce6b'),(30,'bb8038'),(26,'ffdf80'),(25,'733f2a'),(24,'243439')]:
        p.oval((43-r,177-r,43+r,177+r),c)
    for x,y in circle(10):
        p.oval((42+28*x,176+28*y,44+28*x,178+28*y),'653f28')
        p.oval((42+28*x,176+28*y,43.6+28*x,177.6+28*y),'ffe89b')
    for i in range(44):
        w=sqrt(22**2-(i-22)**2)
        col=blend('293644','83a9ae',i/15) if i<15 else blend('73432b','ffbc59',(i-15)/28)
        p.line([(43-w,155+i),(43+w,155+i)],col,1.22)
    p.poly([(24,172),(33,159),(42,157),(27,178)],'fbf6d8')
    p.poly([(31,178),(47,158),(51,158),(34,178)],'e1dbbc')
    p.line([(28,183),(36,186),(57,186)],'e69d43',.9)
    brass_lens=p.im.crop(p.coords([9,143,77,211]))
    # A garland on the transom.
    p.grad((178,148,244,204),'234b41','2b6560')
    for i in range(2):
        s=1 if i else -1
        x=211
        p.line([(x,181),(x+8*s,181),(x+19*s,174),(x+26*s,163)],'db9749',1.1)
        for j in range(5):
            a=x+s*(5+j*4); y=181-j*1.4-j*j*.27
            p.poly([(a,y),(a+2*s,y-7),(a,y-12),(a-1.6*s,y-5)],'f9cb77')
            p.poly([(a,y),(a+7*s,y-1),(a+10*s,y-4),(a+3*s,y-4)],'d29a4f')
    for t in range(6):
        x,y=211+cos(t*pi/3)*3,178+sin(t*pi/3)*4
        p.oval((x-2,y-3,x+2,y+3),'e97750')
    p.oval((209,175,213,181),gilt)
    p.im.paste(p.im.crop(p.coords([178,148,245,205])),tuple(p.coords([10,148])))
    # Companionway, bottom hatch and bolt on a pair of varnished doors.
    p.grad((262,130,343,256),'57302b','b85c37')
    for x in range(263,344,7):p.line([(x,130),(x,256)],'6b3e32',1)
    frame(274,147,56,47)
    for x in (274,303):
        p.fill((x,203,x+26,249),'482327')
        p.grad((x+2,205,x+25,247),'7e3723','cd713b')
        p.line([(x+3,205),(x+3,246),(x+24,246)],'e09549',1)
    p.line([(302,133),(302,255)],'492529',2)
    p.fill((291,197,314,201),gilt)
    # Thin standing seams and cloth weathering on the arched roof.
    p.grad((348,130,510,256),'9a8c76','f7e6bb')
    for x in range(355,510,13):
        p.line([(x,131),(x,256)],'948470',1)
        p.line([(x+1,131),(x+1,256)],'f8e6c0',1.3)
    for j in range(56):
        x=rng.uniform(350,509);y=rng.uniform(132,248)
        p.line([(x,y),(x+.1,y+rng.uniform(2,10))],'bca789',.45)
    p.im.paste(brass_lens,tuple(p.coords([441,145])))
    p.light=Paint(512,256,bg='#000000')
    for x,y,w,h in [(92,152,72,52),(274,147,56,47)]:
        for a in range(3):
            p.light.grad((x+1+w*a/3,y+2,x-1+w*(a+1)/3,y+h-3),'613726','ffd47c')
            p.light.fill((x+1,y+h*.28-1,x+w-1,y+h*.28+1),'000000')
    p.light.oval((455,160,495,198),'bf7849')
    return p

def boat(far=False):
    m=Mesh(ao=.28,paint=paints(),rough=.61,glow=(.41,.27,.12))
    if far:
        # Move lens paintings onto the cabin sides at distance, keeping the same UVs.
        for x in [43]:
            m.paint.im.paste(m.paint.im.crop(m.paint.coords([443,145,507,209])).resize((114,138)),
                             tuple(m.paint.coords([x-19,155])))
            m.paint.light.oval((x-14,162,x+14,192),'ca824a')
    # Stations run from square stern to stem. Low heel, strong sheer at bow.
    stations=[(-4.06,.76,.68),(-3.86,1.03,.64),(-3.37,1.22,.60),(-2.4,1.26,.59),
              (.95,1.26,.59),(2.25,1.19,.625),(3.08,.97,.73),(3.8,.56,.90),(4.29,.06,1.03)]
    if far:stations=[stations[j] for j in [0,2,4,5,6,8]]
    # Four distinct longitudinal chines. Broad uninterrupted quads carry the finish.
    def rail(st,s):
        x,w,t=st
        if far:return [(x*.935,-.41,s*w*.62),(x*.973,-.20,s*w*.84),(x,t+.018,s*w)]
        return [(x*.935,-.41,s*w*.62),(x*.973,-.20,s*w*.84),(x,t-.16,s*w),
                (x,t-.085,s*(w+.038)),(x,t,s*(w+.022)),(x,t+.018,s*(w-.018))]
    for s in (-1,1):
        for a,b in zip(stations,stations[1:]):
            la,lb=rail(a,s),rail(b,s)
            for i,c in enumerate([wine,'ffffff','392931',walnut,straw]):
                if far and i in [2,3,4]:continue
                uv=None
                if i==1:uv=uvbox(3+(a[0]+4.06)*60,21,(b[0]-a[0])*60,52)
                m.face([la[i],lb[i],lb[i+1],la[i+1]],c,s*Z,uv=uv)
        for st,direction in [(stations[0],-1),(stations[-1],1)]:
            if s==1:continue
            la,lb=rail(st,-1),rail(st,1)
            for i,c in enumerate([wine,spruce,earth,walnut,straw]):
                if far and i in [2,3,4]:continue
                if direction<0 and i==1:
                    m.face([la[i],lb[i],lb[i+1],la[i+1]],'ffffff',-X,uv=uvbox(179,150,64,51))
                else:m.face([la[i],lb[i],lb[i+1],la[i+1]],c,direction*X)
    for a,b in zip(stations,stations[1:]):
        for i,col in [(0,'582831'),(-1,'ffffff')]:
            ps=[rail(st,s)[i] for st,s in [(a,1),(b,1),(b,-1),(a,-1)]]
            uv=[(4+(x+4.06)*60,102-z*17.8) for x,y,z in ps] if i else None
            m.face(ps,col,Y if i else -Y,uv=uv)
    # Low chamfered cabin, side painting wraps around both rails.
    for s in [-1,1]:
        if far:
            for x in [-2.44,2.30]:
                m.face([(x,.575,.996*s),(-.07,.575,.996*s),(-.07,2.4,.996*s),(x,2.4,.996*s)],'ffffff',Z*s,uv=uvbox(2,134,126,118))
            continue
        m.face([(-2.44,.575,.996*s),(2.3,.575,.996*s),(2.3,2.4,.996*s),(-2.44,2.4,.996*s)],
               'ffffff',Z*s,uv=uvbox(2,134,252,118))
        for y,w,c in [(.70,.083,earth),(.755,.035,gold),(1.165,.043,oak),(2.28,.095,cedar)]:
            m.box((-.07,y,1.014*s),(4.78,w,.065),c,skip='z' if s==1 else 'Z')
        for x in [-1.66,1.55]:
            at=V(x,1.685,s*1.0)
            m.lathe(at,[(.361,-.009,bronze),(.339,.069,gilt)],12,brass,axis=s*Z,caps=False,smooth=True)
            ring=[at+V(.339*u,.339*v,.069*s) for u,v in circle(12)]
            m.face(ring,'ffffff',s*Z,uv=[(475+32*u*s,179-32*v) for u,v in circle(12)])
        m.box((-.07,1.30,1.026*s),(1.5,.078,.14),cedar)
        m.box((-.07,2.153,1.025*s),(1.5,.065,.125),oak)
    for x,s in [(-2.44,-1),(2.30,1)]:
        m.box((x-.045*s,1.47,0),(.09,1.79,1.99),spruce,skip='X' if s<0 else 'x')
        if far:
            m.plane((x+.012*s,1.491,0),1.09,1.775,'ffffff',s*X,uv=uvbox(265,135,75,118))
            continue
        for z in [-.969,.969]:
            m.box((x,1.46,z),(.13,1.78,.13),walnut,skip='Yy')
            m.box((x,1.49,z*.98),(.143,1.63,.054),oak,skip='ZzyY')
        m.plane((x+.012*s,1.491,0),1.09,1.775,'ffffff',s*X,uv=uvbox(265,135,75,118))
        for z in [-.575,.575]:
            m.box((x+.047*s,1.46,z),(.123,1.78,.093),cedar)
        m.box((x+.061*s,2.276,0),(.17,.10,1.32),oak)
        m.box((x+.071*s,.673,0),(.19,.127,1.27),plank)
        m.box((x+.052*s,1.44,.357*s),(.09,.067,.138),gilt)
        for z in [-.746,.746]:
            m.plane((x+.011*s,1.48,z),.075,1.31,gold,s*X)
    # Barrel vault end grain and flared drip edges. Flat crown at centre.
    section=[(-1.15,2.307),(-1.005,2.433),(-.717,2.56),(-.39,2.63),(0,2.651),
             (.39,2.63),(.717,2.56),(1.005,2.433),(1.15,2.307)]
    if far:section=section[::2]
    for xa,s in [(-2.66,-1),(2.52,1)]:
        m.face([(xa,y+(.053 if far else 0),z) for z,y in section],walnut,X*s)
        if far:continue
        for (z,y),(zz,yy) in zip(section,section[1:]):
            m.face([(xa,y-.031,z),(xa,yy-.031,zz),(xa,yy+.053,zz),(xa,y+.053,z)],gold,s*X)
    m.plane((-.07,2.307,0),5.32,2.30,earth,-Y)
    for j,((z,y),(zz,yy)) in enumerate(zip(section,section[1:])):
        if far:
            m.face([(-2.66,y+.053,z),(2.52,y+.053,z),(2.52,yy+.053,zz),(-2.66,yy+.053,zz)],
                   'ffffff',Y,uv=uvbox(352,135+(j%2)*58,84,58))
            continue
        m.face([(-2.66,y+.053,z),(2.52,y+.053,z),(2.52,yy+.053,zz),(-2.66,yy+.053,zz)],
            'ffffff',Y,uv=uvbox(352,135+(8-j)*29,84,-29) if j>=4 else uvbox(352,135+j*29,84,29))
    if far:
        for s in [-1,1]:
            m.box((-.07,2.312,s*1.12),(5.215,.125,.093),wine,skip='Y')
            m.box((-3.068,.77,s*1.067),(1.23,.35,.211),bottle,tones={'Y':plank},skip='y')
        m.lathe((1.66,2.57,.313),[(.122,0),(.113,.685),(.179,.708),(.02,.797)],5,iron,caps=(False,True))
        m.box((2.866,.787,0),(.768,.228,.86),walnut,tones={'Y':oak},skip='y')
        return m
    for s in [-1,1]:
        m.box((-.07,2.312,s*1.133),(5.215,.125,.093),wine,tones={'Y':coral})
        m.box((-.07,2.31,s*1.183),(5.199,.021,.011),gilt,skip='yY')
    # Breast rail, handrails and paired mooring bitts.
    for s in [-1,1]:
        for x in [-1.98,-.17,1.83]:
            m.cylinder((x,2.533,s*.736),(x,2.735,s*.736),.041,bronze,5,caps=False)
        m.cylinder((-2.1,2.727,s*.736),(1.95,2.727,s*.736),.037,gold,6)
        for x,z,y in [(-3.56,.886,.63),(3.05,.67,.748)]:
            m.lathe((x,y-.035,z*s),[(.078,0),(.066,.150),(.116,.191)],6,iron,caps=(False,True))
        m.box((-3.068,.76,s*1.067),(1.217,.303,.188),bottle,skip='Y')
        m.box((-3.068,.921,s*1.067),(1.23,.047,.231),plank)
    # Tapered stove pipe, rain hat and deck hatch.
    m.lathe((1.66,2.59,.313),[(.182,0,iron),(.112,.14,zinc),
            (.112,.566,iron),(.117,.615,gilt),(.094,.684,ink),
            (.185,.69,iron),(.035,.778,slate)],7,iron,caps=(False,True),smooth=True)
    m.box((2.866,.764,0),(.747,.192,.828),cedar,skip='Yy')
    m.box((2.866,.874,0),(.785,.057,.875),walnut)
    m.plane((2.866,.904,0),.689,.744,'ffffff',Y,uv=uvbox(46,80,66,43))
    return m

def make(add):
    add('canal-houseboat','Green canal houseboat','Transport','boat river launch narrowboat cabin barge curtains brass summer porthole timber hire',
        'A curved canvas roof, stove pipe and warm cabin lights. Set the origin on the water. The bow points along +X. Clear stern deck for cargo at −3.05 m.',boat,(-39,21),
        states=[('distant','Distant','Same waterline and silhouette. Flat cabin details for the far bank.',lambda:boat(True))],
        summary='Nine hull stations and a 512 × 256 trim sheet for planks, curtains, lining and varnished doors. One opaque material.')
