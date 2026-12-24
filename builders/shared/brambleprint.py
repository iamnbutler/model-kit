"""A repeat of trailing brambles in cobalt on a warm salt-glaze.
Draw on the unfurled pot. Every load of wash terminates along its
own broken edge. The ring of leaves at the neck is a separate band."""
from flaxblue import Nib,Random,V,tau,cos,sin,pi,heading,tangent,Image,ImageDraw
from mesh import np,unit,lru_cache,rgb
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from finish import Pixels,matte

class Berry(Nib):
    def __init__(self):
        self.random=Random(1031952)
        self.ss=5
        self.w=512*self.ss
        self.ink=Image.new('L',(self.w+256*self.ss,256*self.ss))
        self.draw=ImageDraw.Draw(self.ink)
    def pts(self,arr):return super().pts(np.asarray(arr)+V(128.,.0))
    def cluster(self,p,a,r=1.):
        A=heading(a)*r
        B=tangent(A)
        R=self.random.uniform
        for i in [0,1,-1]:
            self.leaf(p,p+A*5.+B*5.3*i,2.94*r,1.72,.922)
        for j,n in enumerate([3,4,3,2]):
            for k in range(n):
                q=p+A*(5.+j*3.78+R(-.54,.62))+B*((k-(n-1)*.5)*3.92+R(-.27,.35))
                size=r*R(2.03,2.69)
                self.spot(q,size,.967,a,.93)
                self.spot(q-V(.35,.45)*r,size*.793,R(.549,.861),a,.887)
                if j<3:self.spot(q-V(.71,.94)*r,size*.304,R(.021,.22))
    def pennant(self,p,q,b,thick=1.,w=1.):
        # The compound leaflets share an angular spine and soft valleys.
        m=(p+q)*.5+tangent(unit(q-p))*b
        self.path(p,m-V(3.,.0),m,q,1.26*w,.721)
        d=q-p;axis=unit(d)
        L=np.linalg.norm(d)
        side=tangent(axis)
        for i,(n,z)in enumerate([(.43,.44),(.26,-.58),(.58,-.33)]):
            root=p+n*.64*d+b*(n*(1.-n))*side
            tip=p+n*d+side*(z*L*.674+b*.856)
            self.leaf(root,tip,L*thick*.207,-1.8 if z>0 else 1.21,self.random.uniform(.73,.957))
        self.leaf(m-.167*d,q,L*.262*thick,b*.651,.958)
    def tree(self,x,mirror=1):
        def p(u,v):return V(x+mirror*u,v)
        rd=self.random.uniform
        # A low runner, an upward loop and two overhanging flower stems.
        self.path(p(-87,115),p(-27,184),p(95,114),p(85,60),2.97,.779,.32)
        self.path(p(-75,127),p(-19,172),p(67,128),p(84,75),.853,.41,.14,1.06)
        self.path(p(-1,138),p(3,89),p(-106,107),p(-61,31),2.69,.794,.41)
        self.path(p(-42,99),p(-59,66),p(-7,59),p(14,56),1.73,.724)
        self.path(p(9,135),p(38,86),p(-8,32),p(52,24),2.08,.882)
        self.path(p(22,95),p(22,61),p(56,37),p(64,57),1.07,.813)
        self.path(p(-28,143),p(-11,127),p(-40,108),p(-62,118),1.77,.723)
        self.path(p(42,117),p(69,94),p(35,89),p(48,70),1.69,.886)
        self.path(p(51,119),p(62,108),p(88,137),p(69,161),1.55,.637)
        self.path(p(-49,139),p(-51,169),p(-75,158),p(-75,138),1.54,.79)
        self.path(p(-19,83),p(-8,110),p(20,81),p(-4,69),1.49,.936)
        self.path(p(-4,136),p(1,155),p(-10,159),p(-16,163),1.29,.916)
        self.path(p(-7,138),p(8,143),p(5,148),p(8,156),1.1,.798)
        self.path(p(62,139),p(27,162),p(55,177),p(62,158),1.34,.87)
        self.path(p(47,76),p(31,58),p(43,53),p(52,41),1.27,.748)
        self.path(p(22,47),p(18,23),p(-18,25),p(-21,48),1.33,.754)
        self.shoot(p(-50,89),p(-65,81),p(-74,75),p(-64,54),5,.536,mirror)
        self.shoot(p(21,91),p(43,91),p(51,96),p(62,104),6,.644,mirror)
        self.shoot(p(38,57),p(58,46),p(77,27),p(78,55),5,.625,-mirror)
        self.shoot(p(-16,104),p(-44,83),p(-28,60),p(-9,59),5,.539,-mirror)
        self.shoot(p(-35,144),p(-25,167),p(-43,172),p(-54,163),6,.545,mirror)
        # Hand places each leaf independently to preserve a pale channel.
        for u,v,s,t,b in [(0,131,8,95,-4),(-24,112,-2,88,2),(-54,82,-31,42,2),(-62,57,-38,28,-3),
                           (-30,129,-60,137,4),(25,93,4,73,3),(43,118,32,95,1.3),(58,107,79,108,1.7),
                           (67,135,40,151,-2.6),(48,120,22,164,-4.9),(-32,146,-14,173,-2.7)]:
            self.pennant(p(u,v),p(s+rd(-3,3),t+rd(-1.3,1.3)),b*mirror,rd(.754,1.176))
        self.flower(p(1,46),22.17,rd(0,pi),.988,.911)
        self.flower(p(52,72),15.24,rd(0,pi),.951,.771)
        self.flower(p(-53,113),12.69,rd(0,pi),1.,.819)
        for x0,y0,r0 in [(-50,58,9.3),(59,33,8.83),(7,163,10.04)]:
            self.flower(p(x0,y0),r0,-.79,.972,.813)
        for x0,y0,a,r0 in [(-22,73,1.68,.914),(60,115,.623,.914),(11,129,-.823,.85),(35,66,-1.261,.785),
                          (-37,144,2.22,.83),(-50,34,-2.478,.836)]:
            self.cluster(p(x0,y0),a if mirror==1 else pi-a,r0)
        for x0,y0 in [(-77,31),(-12,71),(-66,143),(-76,84),(21,149),(68,42),(47,49)]:
            q=p(x0,y0)
            for a in [-.38,.0,.4]:
                n=heading(x0*.23+a)
                self.spot(q+n*rd(4.3,7.22),rd(1.41,2.04),rd(.65,.91))
    def full(self):
        for i,(x,sign)in enumerate([(64,1),(231,-1),(400,1)]):self.tree(x,sign)
        for j,(x,y)in enumerate([(145,79),(316,53),(493,87)]):
            self.path((x-15,y+53),(x+9,y+43),(x-23,y+16),(x,y),1.78,.874)
            self.leaf((x-6,y+23),(x-16,y+6),5.635,-3.32,.809)
            self.leaf((x-6,y+31),(x+11,y+19),6.236,2.288,.869)
            self.flower((x,y),(12.374 if j!=1 else 14.702),-.318+j,.911,.807)
            self.cluster(V(x-2,y+41),.75,.773)
        # Neck band. A pair of trailing leaves pick out each arch.
        for j in range(24):
            span=512/24.;x=(j+.25)*span
            p=V(x,216.5)
            self.path(p,p+V(.0,-9.),p+V(span,-9.),p+V(span,.0),1.71,.843)
            self.leaf(p+V(4.,1.),p+V(13.,-1.),3.868,.813,.906)
            self.spot(p+V(15.3,4.),1.49,.61)
            self.leaf(p+V(1.,-.8),p+V(9.,5.4),3.434,-1.026,.547)
        work=np.array(self.ink.resize((768*2,512),Image.Resampling.LANCZOS),float)/255.
        sheet=np.zeros((512,1024))
        for i in range(3):
            j=(i-1)*1024-256
            a=max(0,j);b=min(1024,j+1536)
            if b>a:sheet[:,a:b]=np.maximum(sheet[:,a:b],work[:,a-j:b-j])
        sheet[:2*15]=0;sheet[2*179:2*201]=0
        for v,t,w in [(8,.73,3.04),(12.,.644,1.05),(182,.856,1.5),(186,.721,2.5),
                      (205,.947,1.32),(207,.61,.72),(224,.63,.77),(226.5,.861,2.22)]:
            sheet[round(v*2-w):round(v*2+w)]=t
        return sheet
def cells(x,y):
    n=16
    rng=np.random.default_rng(11562)
    # Periodic, faint hairline crazing. Shorter cells at the shoulder.
    v,u=np.mgrid[:n,:2*n].astype(float)
    sites=np.column_stack([u.ravel(),v.ravel()])+rng.uniform(.046,.957,(u.size,2))
    q=np.stack([x/(1024./(n*2)),y/(512./n)],-1)
    d=cKDTree(sites,boxsize=(2*n,n)).query(q,k=2)[0]
    return np.exp(-((d[...,1]-d[...,0])/.0467)**2.13)
@lru_cache
def fired():
    a=Berry().full()
    y,x=np.mgrid[:512,:1024].astype(float)+.5
    rng=np.random.default_rng(483716)
    def cloud(r):
        k=gaussian_filter(rng.normal(size=a.shape),r,mode='wrap')
        return k/k.std()
    x0=x+.22*cloud(9.81)+.23*cloud(1.728)
    y0=y+.36*cloud(6.13)+.21*cloud(1.17)
    raw=map_coordinates(a,[y0-.5,x0-.5],mode='grid-wrap',order=1)
    salt=cloud(.744)
    shell=cloud(4.117)
    frost=cloud(.313)
    wash=gaussian_filter(raw,1.76,mode='wrap')
    haze=gaussian_filter(raw,4.445,mode='wrap')
    flow=cloud(5.61)*.077+salt*.088+.89+cloud(16.8)*.081
    wet=np.clip(raw*flow+.189*(raw-wash)+.098*haze+.053*wash,.0,1.)**.845
    bone=np.array([235.,224.,207.])
    mineral=np.array([29.,49.,79.])
    base=bone+wet[...,None]*(mineral-bone)+np.sin(pi*wet)[...,None]*np.array([1.,10.,19.])
    c=cells(x0,y0)
    spot=gaussian_filter(np.clip(cloud(.93)-2.497,.0,1.13),.47)
    edge=(.016*frost+.023*shell+.013*salt-.581*spot-.112*c-.054*wet)
    tone=base*(1.+edge[...,None])
    # A separate narrow strip for the well. The ribs run round
    # the pot, with the barest change of shade along each turn.
    w=.978+.0041*frost+.0061*shell+.012*cloud(2.14)+.011*np.sin(y*.778+np.sin(x*.01227)*.22)
    tone[y>458]=np.array([246.,237.,225.])*w[y>458,None]
    img=Image.fromarray(np.rint(tone).clip(0,255).astype('uint8'))
    gloss=np.clip(.266-.031*shell+.043*frost+.061*c+.107*spot+.045*wet,.178,.539)
    return img,gloss
@lru_cache
def glass(l=0):
    im,rough=fired()
    size=(512,224,64)[l]
    paint=Pixels(im.resize((size,size//2),Image.Resampling.LANCZOS).quantize((55,28,16)[l],dither=Image.Dither.NONE))
    orm=None if l else matte(np.round(rough.reshape(64,8,128,8).mean((1,3))*60)/60)
    return paint,orm
