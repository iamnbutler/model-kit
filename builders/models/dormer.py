"""Oak gable with a kicked eave. Centre of the street, facing +Z."""
from halfwood import *
from ridge import rooftiles,stacksheet
from functools import lru_cache

crown=4.022
kick=.682
edge=.193
slope=(crown-kick)/2.694
profile=[(0,crown),(2.694,kick),(3.236,edge)]
wing=.274
peak=crown+.105

def loft():
    m=Mesh(ao=.182,paint=wattle(),rough=.85)
    for s in (-1,1):
        for j,((a,b),(x,y)) in enumerate(zip(profile,profile[1:])):
            m.face([(s*a,0,0),(s*x,0,0),(s*x,y-.105,0),(s*a,b-.105,0)],'ffebc8',Z,
                   [(16,246),(245 if not j else 61,246),(245 if not j else 61,246-(y-.105)*60),(16,246-(b-.105)*60)])
        for i,x in enumerate((.632,1.284,1.969,2.521)):
            h=crown-.093-slope*x
            post(m,(s*x,h*.5,.035),.149,h,.07,i+1,skip='yYz')
        for i,(p,q) in enumerate([((.636,.833),(1.225,1.984)),((1.28,.82),(1.945,1.46)),
                        ((2.01,.154),(2.5,.82)),((.073,2.455),(.529,3.263))]):
            strut(m,(s*p[0],p[1]),(s*q[0],q[1]),.031,.141,.062,i+1)
        # Timber tucked up under the tiles, running to the eave.
        for (a,b),(x,y) in zip(profile,profile[1:]):
            u=V(s*a,b-.19,.044)
            v=V(s*x,y-.19,.044)
            ps=[u-Y*.098,v-Y*.098,v+Y*.098,u+Y*.098]
            if x>3:ps[1][1]=.011
            m.face(ps,'e7d4bf',Z,uvbox(262,48,244,32))
            m.face([ps[0],ps[1],ps[1]-Z*.044,ps[0]-Z*.044],earth,-Y)
    for j,(w,y,h) in enumerate([(6.457,.087,.174),(5.115,.842,.15),(2.417,2.387,.15),(1.422,3.02,.09)]):
        post(m,(0,y,.04),w,h,.08,5-j,skip='z')
    post(m,(0,3.101,.037),.163,1.55,.074,2,skip='yYz')
    post(m,(0,.467,.036),.156,.66,.072,1,skip='yYz')
    return m

def sheet(red,far):
    p=Paint(512,512,ss=1)
    if far:
        im=project(loft(),(-3.236,0,3.236,crown),(233,144),fill='463936').image().convert('RGB')
        paste(p,im,16,6)
    else:
        img=wattle().image().convert('RGB').resize((320,160),Image.Resampling.LANCZOS)
        paste(p,img,2,1,pad=1)
    paste(p,rooftiles(red).resize((314,336),Image.Resampling.LANCZOS),12,170)
    rng=random.Random(393)
    # Long riven oak boards along the sloping verge. First coat of oil.
    for j,c in enumerate(('713b2d','593a30','513134','402434')):
        board(p,(337,16+j*47,170,38),c,rng,knots=2,ends=True)
    for j,c in enumerate(('765348' if red else '545268','4c4a4d')):
        start=216+38*j
        p.grad((338,start,505,start+33),tint(c,1.46),tint(c,.73))
        for x in np.linspace(338,505,13):
            p.line([(x,start),(x,start+33)],tint(c,.46),1)
            p.line([(x+1.4,start),(x+1.4,start+33)],tint(c,1.24),1)
    # Reserve large white margin for solid facets even after downsampling.
    p.fill((0,0,10,11),white)
    return p

def gabled(red=False,far=False):
    m=Mesh(rough=.795,ao=.174 if not far else 0,paint=sheet(red,far))
    zb=rear-wing;zf=front+wing
    def strip(a,b,col,side,uv=None):
        m.face([a+Z*zb,a+Z*zf,b+Z*zf,b+Z*zb],col,side,uv)
    def rake(a,b,s,sg):
        # The exposed front, underside and inner return of a mitred barge board.
        z=zf if sg==1 else zb
        u=V(s*a[0],a[1],z)+sg*.028*Z
        v=V(s*b[0],b[1],z)+sg*.028*Z
        if b[0]>3:v+=X*s*.003
        ps=[u-Y*.275,v-Y*(.19 if b[0]>3 else .275),v+Y*.015,u+Y*.015]
        m.face(ps,white,sg*Z,uvbox(341,65 if b[0]>3 else 18,161,32))
        m.face([ps[2],ps[3],ps[3]-.093*sg*Z,ps[2]-.093*sg*Z],'8e6246',Y)
        m.face([ps[0],ps[1],ps[1]-.093*sg*Z,ps[0]-.093*sg*Z],earth,-Y)
        m.face([p-.093*sg*Z for p in ps],'4e342c',-sg*Z)
        if b[0]>3:
            m.face([ps[1],ps[2],ps[2]-.093*sg*Z,ps[1]-.093*sg*Z],earth,s*X)
        if b[0]<3:
            # Carved quirk catches a narrow highlight on each long barge.
            m.face([u-Y*.206+Z*sg*.0018,v-Y*.206+Z*sg*.0018,v-Y*.167+Z*sg*.0018,u-Y*.167+Z*sg*.0018],
                   '905840',sg*Z)
    mid=(rear+front)*.5
    for s in (-1,1):
        if not far:
            f=loft()
            for rec in f.faces:rec[2][:]=rec[2]*.625+[2,1]
            m.put(f,(0,0,front if s==1 else rear),rot(0 if s==1 else 180))
        else:
            for t in (-1,1):
                for (a,b),(x,y) in zip(profile,profile[1:]):
                    face=[(t*a,0),(t*x,0),(t*x,y-.101),(t*a,b-.101)]
                    m.face([V(x,y,front if s==1 else rear) for x,y in face],white,s*Z,
                           [(132.5+u*233/6.472,150-144*v/crown) for u,v in face])
        for j,((a,b),(x,y)) in enumerate(zip(profile,profile[1:])):
            u=V(s*a,b,0)
            v=V(s*x,y,0)
            for k in range(2):
                z=[zb,mid,zf][k]
                w=[zb,mid,zf][k+1]
                v0,v1=(465,506) if j else (170,465)
                m.face([u+Z*z,u+Z*w,v+Z*w,v+Z*z],white,Y,
                    [(12,v0),(326,v0),(326,v1),(12,v1)])
            if not far:
                for sg in (-1,1):
                    rake((a,b),(x,y),s,sg)
                    z,inner=(zf,front) if sg==1 else (zb,rear)
                    m.face([u+z*Z-.105*Y,v+z*Z-.105*Y,v+inner*Z-.105*Y,u+inner*Z-.105*Y],
                           '503933',-Y,uvbox(342,113,160,34))
            else:
                for z,sg in [(zf,1),(zb,-1)]:
                    m.face([u+z*Z-.24*Y,v+z*Z-Y*(.192 if j else .24),v+z*Z,u+z*Z],earth,sg*Z)
                    m.face([u+z*Z-.105*Y,v+z*Z-.105*Y,v+(z-sg*wing)*Z-.105*Y,u+(z-sg*wing)*Z-.105*Y],'4c3331',-Y)
        h=V(3.236*s,edge,0)
        strip(h-Y*.193,h,'513534',s*X,uvbox(340,112,164,34))
        if not far:
            for sg in (-1,1):
                z=zf if sg==1 else zb
                m.face([h+Z*z-Y*.193,h+Z*(z-sg*wing)-Y*.193,h+Z*(z-sg*wing)-Y*.105,h+Z*z-Y*.105],earth,-s*X)
            strip(h-Y*.090+X*.001*s,h-Y*.069+X*.001*s,'946d53',s*X)
    m.plane(V(0,0,mid),6.472,front-rear,'452e2b',-Y)
    if not far:
        crest=[(-.143,crown-.143*slope),(-.075,crown+.026),(0,peak),(.075,crown+.026),(.143,crown-.143*slope)]
        for i,((x,a),(v,b)) in enumerate(zip(crest,crest[1:])):
            for z,w in [(zb-.029,mid),(mid,zf+.029)]:
                m.face([V(x,a,z),V(x,a,w),V(v,b,w),V(v,b,z)],white,Y,uvbox(340,217+abs(i-1.5)*8,162,7))
        for z,k in [(zb-.029,-1),(zf+.029,1)]:
            m.face([V(x,y,z) for x,y in crest],'8a5047' if red else '676267',k*Z)
        # Square-ended pendant at either ridge end with a turned oak drop.
        for z,k in [(zb,-1),(zf,1)]:
            m.box((0,crown-.229,z+.034*k),(.156,.594,.127),'653a2b')
            m.lathe(V(0,crown-.526,z+.034*k),[(.018,-.23,'926247'),(.081,-.156,'764231'),
                    (.067,-.102,'ab7450'),(.042,-.073,'56382c'),(.056,-.044,'724129'),(.086,0,'ae6c48')],6,earth)
    else:
        im=m.paint.image().convert('RGB').resize((192,192),Image.Resampling.LANCZOS).quantize(124,dither=Image.Dither.NONE)
        m.paint=Pixels(im)
        for f in m.faces:f[2][:]*=.375
    return m

def make(add):
    add('oak-verge','Steep roof with oak verges','Architecture','half timber jetty gable attic loft slate roof pantile roofline timbered street house terracotta',
        'Set the foot of the gable at Y 6.24 above the jettied floor. Room for a loft light at Y 0.944 on either end. The slate pitch kicks out to shed rain at both eaves.',
        gabled,(-28,14),base=('slate','Slate'),states=[('clay','Clay','Mixed red fired tiles with moss.',lambda:gabled(True)),
        ('distant','Distant slate','Painted gable ends and slate.',lambda:gabled(far=True)),('clay-far','Distant clay','Painted gable ends and red tiles.',lambda:gabled(True,True))])
