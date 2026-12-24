"""Bent foliage sprays. Cut away the outside of each clump, not every leaf.
The small paint sheets use alpha test with colour bleed to protect their mips.
"""
from mesh import *
from colors import *
import random
from scipy.ndimage import distance_transform_edt
from scipy.spatial import ConvexHull
from functools import lru_cache

class Cutout(Paint):
    def __init__(self,w,h,ss=3):
        self.size=w,h
        self.scale=ss
        self.im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0))
        self.d=ImageDraw.Draw(self.im)
        self.fill((0,0,14,14),'ffffff')
    def image(self):
        pic=np.array(self.im.resize(self.size,Image.Resampling.LANCZOS))
        a=pic[:,:,3].astype(float)
        # Bleed RGB into the clear texels, keeping the edge coverage.
        _,(iy,ix)=distance_transform_edt(a<144,return_indices=True)
        color=pic[iy,ix,:3]
        color[(a>=144)]=pic[a>=144,:3]
        val=Image.fromarray(color).quantize(colors=104,dither=Image.Dither.NONE).convert('RGB')
        alpha=np.where(a<36,0,np.where(a<108,80,np.where(a<178,182,255))).astype(np.uint8)
        val.putalpha(Image.fromarray(alpha))
        return val

def blade(p,tail,tip,width,c,spine=.6,vein=None):
    """Two painted facets and a short midrib. Width is half the span."""
    a,b=np.array(tail),np.array(tip)
    v=b-a
    side=np.array([-v[1],v[0]])*width/np.linalg.norm(v)
    u=a+.3*v
    end=a+.69*v
    mid=a+spine*v+side*.17
    p.poly([a,u-side*.85,end-side,b,end+side*.78,u+side],c)
    p.poly([a,u-side*.85,end-side,b,mid],tint(c,.86))
    if vein is not None:p.line([a,mid,a+.86*v],vein,.53)

def patch(p,x0,y0,w,h):
    # An opaque patch on the same sheet for the crown under the sprays.
    rng=random.Random(413)
    p.grad((x0,y0,x0+w,y0+h),'8c9d43','345b36')
    for j in range(170):
        x=rng.uniform(x0+4,x0+w-4);y=rng.uniform(y0+3,y0+h-15)
        a=rng.uniform(-1.1,1.1)
        c=blend(rng.choice(['9cb842','9aae55','b2b949','589249','618438','678949','467239']), '2f5a40',(y-y0)/h*.53)
        blade(p,(x,y),(x+sin(a)*12,y+cos(a)*15),rng.uniform(2,4),c)
    p.patch=(x0+2,y0+2,w-4,h-4)

def crown(m,at,size,c,rng,count=15,dent=.18):
    """Irregular shaded core under sparse outer sprays. No alpha inside."""
    p=[]
    for j in range(count):
        y=1-2*(j+.5)/count
        th=2.39996323*j
        d=sqrt(1-y*y)
        p.append(V(d*cos(th),y,d*sin(th))*rng.uniform(1-dent,1+dent))
    p=np.array(p)
    for t in ConvexHull(p).simplices:
        if hasattr(m.paint,'patch'):
            x,y,w,h=m.paint.patch
            side=abs(p[t].mean(0)).argmax()
            uv=[]
            for q in p[t]:
                u,v=[q[i] for i in ((0,2) if side==1 else (2,1) if side==0 else (0,1))]
                uv.append([x+w*(.5+.403*u),y+h*(.5-.403*v)])
            m.face(at+p[t]*size,[tint(blend(c,'ffffff',.82),.93+.19*v[1]) for v in p[t]],p[t].mean(0)/size,uv=uv,smooth='crown')
        else:
            m.face(at+p[t]*size,[tint(c,.92+.25*v[1]) for v in p[t]],p[t].mean(0)/size,smooth='crown')

def drape(m,at,width,height,u,v,rectuv,*,tint0='ffffff',tint1='ffffff',bow=.18,normal=None):
    """Bent bough card. Local right u, downward length v."""
    u=unit(u)*width
    v=unit(v)*height
    n=unit(np.cross(v,u))
    if normal is not None:n=unit(normal)
    a=at-u*.5;b=at+u*.5
    x,y,w,h=rectuv
    if not bow:
        m.face([a+v,b+v,b,a],[tint1,tint1,tint0,tint0],uv=uvbox(x,y,w,h),norm=n,side=n)
        return
    mid=at+n*width*bow
    for i,(start,end) in enumerate([(a,mid),(mid,b)]):
        m.face([start+v,end+v,end,start],[tint1,tint1,tint0,tint0],uv=uvbox(x+i*.5*w,y,w*.5,h),norm=n,side=n)

def umbrella(m,at,radius,c,rng,uv,num=6,steep=.77):
    """Overlapping pitched spray planes arranged in a broken rosette."""
    for i in range(num):
        a=i*tau/num+rng.uniform(-.17,.17)
        reach=V(cos(a),0,sin(a))
        drift=V(-sin(a),0,cos(a))
        size=radius*rng.uniform(.95,1.24)
        fall=rng.uniform(steep*.53,steep*1.2)
        start=at+.12*size*Y+reach*rng.uniform(-.23,.02)*size
        drape(m,start,size*1.05,size*1.18,drift,reach-Y*fall,uv,
              tint0=tint(c,rng.uniform(.74,.95)),tint1=tint(c,rng.uniform(.85,1.18)),
              bow=.13 if i%3==0 else 0,normal=unit(Y+.5*reach))

@lru_cache(None)
def vine_paint():
    p=Cutout(256,256)
    rng=random.Random(330)
    # Two different tapering racemes, each made of little swept pea flowers.
    for off in [0,80]:
        x0=off+40
        p.line([(x0,26),(x0-3,62),(x0+4,112),(x0+3,179),(x0,249)],'5e703b',2)
        for i in range(15,-1,-1):
            t=i/15
            x=x0+3*sin(t*7+off)
            y=41+t*194
            width=(1-t)**.55*25+5
            for sign in [1,-1,.3]:
                size=(1-t)*7+4
                u=x+width*sign*rng.uniform(.28,.75)
                v=y+rng.uniform(-4,5)
                c=rng.choice(['7552a0','c193d4','9568b5','ab86ca','d6b0de','74519b'])
                if off:c=blend(c,'7170bc',.32)
                p.poly([(x,y-11),(u+size,v),(u+size*.6,v+size),(u-size*.46,v+size*1.38),
                        (u-size,v+size*.22),(u-size*.65,v-4)],tint(c,.88))
                p.oval((u-size*.9,v-size*.34,u+size,v+size*.79),c)
                p.oval((u-size*.4,v+size*.4,u+size*.45,v+size),tint(c,.81))
                p.line([(u-size*.76,v+1),(u-size*.2,v-size*.23),(u+size*.41,v)],blend(c,'ffe4f7',.6),max(1,size*.22))
                if i%2==0:p.oval((u-1,v+1,u+1,v+3),'ffe6b2')
        blade(p,(x0,37),(x0-26,26),5,'7f993e')
        blade(p,(x0,37),(x0+21,22),5,'94a445')
    # Foliage fans.
    for off in [0]:
        for j in (0,1,2,-1,-2):
            x0=208
            y=off+4
            v=V(j*17,111-abs(j)*17)
            a=V(x0,y)
            p.line([a,a+v],moss,1.8)
            for t in np.linspace(.14,.86,5):
                u=a+t*v
                for sign in [1,-1]:
                    dx=sign*(15-abs(j)*2)
                    x=min(251,max(164,u[0]+dx))
                    tip=(x,u[1]+14+rng.uniform(-2,4))
                    col=rng.choice(['719343','aac354','85973c','58703d','9aa347','b5c65e'])
                    if off:col=blend(col,'246858',.5)
                    blade(p,u,tip,4.4,col,vein=tint(col,1.16))
            blade(p,a+.81*v,a+v,5,'7fa048')
    patch(p,171,136,82,116)
    return p

def wisteria(far=False):
    rng=random.Random(950)
    m=Mesh(paint=vine_paint(),both=True,cut=True,rough=.98)
    m.pipe([(-1.16,-.08,.03),(-.69,.045,-.03),(-.18,.13,.025),(.25,.088,0),(.75,.153,.058),(1.2,.04,.012)],
       [.022,.044,.062,.05,.037,.008],bark,4)
    for j in range(5):
        x=(j-2)*.464
        base=V(x,rng.uniform(.094,.17),rng.uniform(-.04,.06))
        crown(m,base,V(.41,.169,.288),rng.choice(['667832','53733c','45633f']),rng,count=8 if far else 13)
        for i in range(3 if far else 6):
            a=pi*i/(3 if far else 6)+.43*j
            u=V(cos(a),0,sin(a))
            v=V(-sin(a),0,cos(a))
            start=base+Y*rng.uniform(.13,.277)+u*.107*cos(2*j+i)
            shift=-1 if i%2 else 1
            drape(m,start,rng.uniform(.49,.71),rng.uniform(.50,.73),u,v*shift-Y*.83,(161,1,94,122),
                  tint1='f4eece',bow=0 if far else .068,normal=unit(Y+v*shift))
    for i in range(3 if far else 8):
        a=i*2.4;u=V(cos(a),0,sin(a))
        drape(m,V(-.98+2*i/(2 if far else 7),.187+.06*sin(i),.069*cos(i)),.48,.41,u,V(.5*sin(a),.31,-.5*cos(a)),(161,1,94,122),bow=.034,normal=Y)
    for i in range(9 if far else 17):
        x=(i/(8 if far else 16)-.5)*2.31
        z=rng.choice([-.219,.231])+rng.uniform(-.065,.049)
        h=.34+.56*(.5+.5*sin(i*4.03))+.13*rng.random()
        a=rng.uniform(-.64,.64)
        root=V(x,.132+rng.uniform(-.04,.016),z)
        for side in range(1 if far else 2):
            angle=a+side*1.52
            drape(m,root,.138+.162*h,h,V(cos(angle),0,sin(angle)),V(.124*sin(i*.81),-1,.057*cos(i)),
                  (80*(i%2)+1,18,78,236),tint0='ebd6ea',tint1='fff9f4',bow=0,normal=unit(V(-sin(angle),.27,cos(angle))))
    return m

def twiner():
    m=Mesh(paint=vine_paint(),both=True,cut=True)
    # A free centre lets the stem wind around either square or round posts.
    points=[V(.138*cos(j*.81),j*.186,.138*sin(j*.81)) for j in range(18)]
    m.pipe(points,np.linspace(.041,.017,18),bark,4)
    for i in (2,5,8,11,13,15,16):
        o=points[i]
        a=i*.81
        d=V(cos(a),0,sin(a))
        u=V(-sin(a),0,cos(a))
        for sign in [-1,0,1]:
            drape(m,o,.357,.461,u*(sign or .47)+d*.31,d*.56+sign*u-.925*Y,(161,1,94,122),bow=.086,normal=unit(d+Y))
        if i in (11,15):
            offset=d*.135
            m.cylinder(o,o+offset,.009,moss,4,caps=False)
            drape(m,o+offset,.22,.541,u,-Y+.08*d,(1,18,78,236),tint0='ecd3fd',bow=.16,normal=d)
    return m

def trellis():
    m=Mesh(ao=.205)
    for x in [-1.12,1.12]:
        m.box((x,1.46,0),(.137,2.92,.137),oak)
        for y in [.082,2.847]:
            m.box((x,y,0),(.161,.161,.16),spruce)
            m.box((x,y+.057,0),(.166,.025,.166),gold,skip='Yy')
        m.beam((x,2.43,0),(x*.565,2.913,0),.09,.093,walnut)
    for z in [-.091,.091]:
        m.box((0,2.902,z),(2.641,.132,.073),cedar)
    for x in [-1.125,-.575,0,.575,1.125]:
        m.box((x,3.017,0),(.081,.11,.855),plank)
    return m

@lru_cache(None)
def willow_paint():
    p=Cutout(256,256)
    rng=random.Random(644)
    for j in range(2):
        # Long, narrow alternating leaves branch from a descending whip.
        lo=85*j
        for k in [0,-1,1,-.5,.5]:
            x=lo+42+k*26
            full=221-abs(k)*rng.uniform(14,52)
            def pt(t):
                return V(x+sin(t*7+j+k*3)*4,24+t*full)
            p.line([pt(t) for t in np.linspace(0,1,10)],'708137',1.48)
            for i in range(17):
                a=pt(.915*i/17)
                for s in [-1,1]:
                    tip=a+V(s*rng.uniform(4,11),rng.uniform(18,31))
                    c=rng.choice(['627b36','b1bd5f','879739','82953a','667f35','a6b655','becb66'])
                    c=blend(c,['4b7843','4f7660','97a63d'][j],.31)
                    if k==.5:c=tint(c,1.05)
                    blade(p,a,tip,rng.uniform(2,3.7),c)
            blade(p,pt(.88),pt(1),3.5,'aeae43')
    patch(p,176,10,78,116)
    p.grad((174,134,255,255),'825331','51362d')
    for i in range(46):
        x=rng.randint(178,251);y=rng.randint(136,240)
        p.line([(x,y),(x-1,y+8),(x+rng.randint(-3,2),min(y+rng.randint(9,38),254))],rng.choice(['482e27','603a27','73442b','93633b']),rng.random()*2+.35)
    for x,y in [(195,174),(225,198)]:
        for i,c in enumerate(['93633a','402a28','71422c','322324']):
            p.oval((x-5+i,y-9+2*i,x+5-i,y+9-2*i),c)
    return p

def willow(far=False):
    rng=random.Random(54)
    m=Mesh(paint=willow_paint(),cut=True,both=True,rough=.955)
    # Battered pollard with one long limb growing out over the water on +X.
    trunk=[(0,-.12,0),(-.16,.39,-.081),(-.126,.94,-.027),(.46,2.06,.026),(.39,2.62,.061)]
    m.pipe(trunk,[.61,.411,.328,.423,.26],['47332d','634036','745243','634538','67472f'],5 if far else 8,smooth=False)
    sides=5 if far else 8
    for j in range(4*sides):
        ps,cs,uv,norm,n,g=m.faces[j]
        level=j//sides
        u=176+77*(j%sides)/sides
        y=252-29*level
        m.faces[j]=(ps,np.array([[247.,234.,214.]]*4),np.array([(u,y),(u+77/sides,y),(u+77/sides,y-29),(u,y-29)]),norm,n,g)
    for i in range(2 if far else 5):
        a=i*2.58
        d=V(cos(a),0,sin(a))
        m.pipe([trunk[1],d*.443+Y*.071,d*rng.uniform(.8,1.091)-Y*.062],[.278,.185,.051],'654836',4,caps=False,smooth=False)
    clusters=[(-1.86,3.72,-.85,1.55),(.19,4.97,-1.333,1.67),(2.48,4.37,-.95,1.82),
              (3.48,3.66,.44,1.33),(-1.89,3.37,1.073,1.324),(-.85,4.32,1.12,1.46),
              (1.41,4.57,1.271,1.62),(.95,5.44,.08,1.57)]
    for i,(x,y,z,r) in enumerate(clusters):
        rng=random.Random(290+i)
        root=V(x,y-.38,z)
        fork=mix(trunk[-2],root,.47)+Y*(.46 if i%3 else -.12)
        if far:
            m.cylinder(trunk[-2],root+Y*.36,(.21,.104),bark,3,caps=False)
        else:
            m.pipe([trunk[-2],fork,root,root+Y*.65],[.218,.175,.105,.028],['51382c','81603d','755036','854d28'],6,caps=False)
        if not far:
            m.pipe([fork,root+V(-.31,.15,.13),root+V(-.6,.52,.51)],[.122,.093,.028],bark,4,caps=False)
        core=V(x,y,z)
        basecolor=rng.choice(['658139','768537','567638','65833a'])
        crown(m,core,V(r*.867,r*.414,r*.81),basecolor,rng,count=7 if far else 19)
        # Crown to veil. Wrap each spray over the lip in two angled runs.
        num=5 if far else 10
        for k in range(num):
            rng=random.Random(300+71*i+k*(2 if far else 1))
            a=tau*k/num+.71*i+rng.uniform(-.075,.075)
            axis=V(cos(a),0,sin(a))
            u=V(-sin(a),0,cos(a))
            surf=core+axis*r*rng.uniform(.71,.94)+Y*r*rng.uniform(-.007,.192)
            top=core+axis*r*.09+Y*r*rng.uniform(.396,.556)
            reach=r*rng.uniform(.92,1.83)
            if k%4==0:reach*=1.45
            if .64<a%tau<2.4 and i in [5,6]:reach*=.61
            tip=surf+axis*r*rng.uniform(-.133,.179)+u*r*rng.uniform(-.144,.144)-Y*min(reach,surf[1]-rng.uniform(.13,.65))
            width=r*tau/num*rng.uniform(.95,1.41)
            color=tint(['ffefcb','cbe7cc','fff3b8','f8feea'][i%4],rng.uniform(.86,1.08))
            x0=(i+k)%2*85+1
            uv=(x0,20,83,234)
            if not far or k%2==0:drape(m,top,width*1.08,np.linalg.norm(surf-top)*1.18,u,surf-top,uv,tint0=color,tint1=tint('ecf2cd',.96),bow=0,normal=unit(Y+axis*.36))
            # A continuous return on the lip, split into two tapering, uneven points.
            A=surf+.135*Y-axis*.076
            B=tip
            n=unit(axis+.37*Y)
            l=A-u*width*.5;r0=A+u*width*.5
            L=B-u*width*.29+Y*rng.uniform(.01,.33)
            R=B+u*width*.29+Y*rng.uniform(.01,.33)
            middle=A+axis*width*.145+Y*.02
            end=B+axis*width*.126-Y*.082
            bottom=blend(color,'85b699',.41)
            if far:
                m.face([L,R,r0+.14*Y,l+.14*Y],[bottom,bottom,color,color],side=n,uv=uvbox(*uv),norm=n)
            else:
                for j,(a,b,c,d) in enumerate([(L,end,middle,l),(end,R,r0,middle)]):
                    m.face([a,b,c,d],[bottom,bottom,color,color],side=n,uv=uvbox(x0+41.5*j,20,41.5,234),norm=n)
                if k%3==1:
                    tip2=mix(B,A,.15)-Y*rng.uniform(0,.36)
                    drape(m,surf,.348,np.linalg.norm(tip2-surf),unit(.63*u+.43*axis),tip2-surf+.157*axis,uv,tint0=color,tint1='e5efb2',bow=0,normal=n)
    return m

def make(add):
    from build import part
    add('wisteria','Trailing wisteria','Garden','purple lavender climber flowers hanging vine arbor spring raceme trellis',
        'Flowering vine for a beam, porch or garden wall. Align the origin with a 2.4 m support. Blooms hang below it.',wisteria,(18,13),
        states=[('distant','Distant','Fewer boughs and single sprays for long streets.',lambda:wisteria(True))])
    add('vine-frame','Garden arbour frame','Garden','garden pergola arbor wooden trellis climber oak',
        'Two braced uprights with painted shoes, twin lintels and five crosspieces. Seat the vine at 3.07 m.',trellis,(30,16))
    add('twining-stem','Twining flower vine','Garden','climbing vine wisteria stem post spiral pillar flowers',
        'Twines around a 14 cm garden post. Pivot on the centreline of the support at ground level.',twiner,(-39,19))
    add('river-willow','Weeping willow','Nature','tree deciduous willow pollard broadleaf riverside bank pond summer',
        'A leaning trunk with an open fork and long whips. Aim +X over the water. Root flare extends slightly below ground.',willow,(20,12),
        states=[('distant','Distant','Simpler crown and flatter sprays for a distant riverbank.',lambda:willow(True))])
    add('wisteria-arbour','Flowering arbour','Garden','purple arch wisteria flowers vine garden overhead trellis',
        'A timber garden entrance clothed in drooping blooms.',[part('vine-frame'),part('wisteria',0,3.07,0),part('twining-stem',-1.12,0,0,54),part('twining-stem',1.12,0,0,10)],(25,10))
