"""A common blue transfer for glazed wares. The drawing is generated
in brush coordinates. The strip at the top wraps each body. The narrow
tracks give line, edge, ivory and strap. Two circular studies share the
lower half, so a mixed table uses the same glaze throughout.
"""
from mesh import V,unit,tau,pi,sin,cos,np,Image,ImageDraw,lru_cache
from finish import Pixels
from scipy.ndimage import gaussian_filter,map_coordinates
from random import Random

def heading(a):return V(cos(a),sin(a))
def tangent(d):return V(-d[1],d[0])
def curve(u,p,q,r,s):
    v=1.-u
    return p*v**3+q*3*u*v**2+r*3*u**2*v+s*u**3
def dot(p,q,t):return p+(q-p)*t

class Nib:
    def __init__(self,size=4):
        self.ss=size
        self.w=512*size
        self.ink=Image.new('L',(self.w,self.w))
        self.draw=ImageDraw.Draw(self.ink)
        self.random=Random(1031409)
    def pts(self,arr):
        return [tuple(p)for p in np.rint(np.asarray(arr)*self.ss).astype(int)]
    def paint(self,p,t):
        self.draw.polygon(self.pts(p),fill=int(round(255*t)))
    def line(self,p,t,w):
        self.draw.line(self.pts(p),fill=int(round(255*t)),width=max(1,round(self.ss*w)),joint='curve')
    def spot(self,p,r,t=.89,angle=.0,ratio=1.):
        u=heading(angle)*r;v=tangent(u)*ratio
        self.paint([p+u*cos(f)+v*sin(f)for f in np.arange(12)*tau/12],t)
    def path(self,p,q,r,s,heavy=1.21,t=.74,terminal=.12,offset=0.):
        a=np.linspace(0.,1.,27)
        points=curve(a[:,None],*map(np.array,[p,q,r,s]))
        d=np.gradient(points,axis=0)
        v=np.c_[-d[:,1],d[:,0]]/np.maximum(.00005,np.linalg.norm(d,axis=1)[:,None])
        half=(terminal+(heavy-terminal)*(.36*(1.-a)+.737*np.sin(pi*a)**.857))*.5
        pos=points+v*offset
        self.paint(np.vstack([pos+v*half[:,None],(pos-v*half[:,None])[::-1]]),t)
        return points
    def leaf(self,p,q,w,lean,h=.79):
        p=np.array(p);q=np.array(q)
        k=unit(q-p);n=tangent(k);r=q-p
        a=np.linspace(0.,1.,23)
        peak=np.sin(a*pi)**1.322*(1.13-a*.32)
        spine=p+a[:,None]*r+(a*(1.-a)*4.22*lean)[:,None]*n
        left=spine+(.61*peak*w)[:,None]*n
        foot=spine-(.48*peak*w)[:,None]*n
        self.paint(np.vstack([left,foot[::-1]]),h)
        self.paint(np.vstack([left,(spine+(peak*.033*w)[:,None]*n)[::-1]]),h*.687)
        self.line(spine[:17],.216,max(.34,w*.101))
        self.line(foot[1:18],min(.96,h*1.124),max(.32,w*.08))
        if w>4.:
            for j in (5,10,15):
                self.line([spine[j],dot(spine[j+3],left[j+3],.89)],.286,.45)
                self.line([spine[j],dot(spine[j+4],foot[j+4],.92)],.47,.38)
    def shoot(self,p,q,r,s,n,width=1.,first=1):
        a=self.path(p,q,r,s,1.52*width,.91)
        rd=self.random.uniform
        self.line(a[2:12]+[.104,.256],.55,.34*width)
        for i,t in enumerate(np.linspace(3,21,n)):
            k=int(t)
            axis=unit(a[k+1]-a[k-1])
            v=tangent(axis)*first*((-1)**i)
            w=rd(.83,1.253)*width*(1-i/(n+2)*.433)
            end=a[k]+(axis*rd(12.1,27.7)+v*rd(9.91,18.72))*w
            self.leaf(a[k],end,rd(4.26,8.48)*w,rd(-4.7,1.4)*w*first*((-1)**i),rd(.603,.93))
        return a
    def flower(self,p,r,angle,thin=.94,depth=.721):
        # Drag five loads of wash from the eye of the flower. A pale
        # vein and a thin return stroke pick up the lip of each petal.
        p=np.array(p)
        rd=self.random.uniform
        for j in range(5):
            az=angle+j*tau/5.+rd(-.052,.052)
            u=heading(az);v=tangent(u)
            k=r*rd(.892,1.059)
            u*=k;v*=k
            u[1]*=thin;v[1]*=thin
            def xy(a,b):return p+u*a+v*b
            t=np.linspace(0.,1.,23)
            e=rd(-.088,.121)
            # Turn the outer edge of the petal into a shallow notch.
            start=xy(.07,.0)
            def arc(a,b,c,d):
                return curve(t[:,None],a,b,c,d)
            tip=xy(.951+e,.021)
            lines=[arc(start,xy(.33,-.082),xy(.622,-.683),xy(.948,-.292)),
                arc(xy(.948,-.292),xy(1.031,-.173),xy(1.019+e,-.081),tip),
                arc(tip,xy(1.102+e,.125),xy(1.034,.305),xy(.879,.377)),
                arc(xy(.879,.377),xy(.593,.541),xy(.307,.107),start)]
            rim=np.vstack(lines)
            tone=depth*rd(.86,1.23)
            self.paint(rim,min(.9,tone*.625))
            self.paint(np.vstack([lines[0],lines[1],arc(tip,xy(.717,-.183),xy(.336,-.113),start)]),min(.91,tone*.781))
            self.line(rim,min(.94,tone*1.15),max(.41,r*.037))
            for i,k0 in enumerate([-.31,-.19,-.07,.072,.181,.287]):
                end=xy(rd(.731,.924),k0)
                self.path(xy(.096,.0),xy(.39,k0*.807),xy(.761,k0*.566),end,
                         max(.53,r*rd(.021,.079)),rd(.12,.264)if i%2 else min(.97,tone*1.035))
            self.path(xy(.071,.0),xy(.186,.041),xy(.408,-.078),xy(.652,.067),r*.06,.926)
            self.line(lines[1][4:18]+u*.021,.31,max(.37,r*.016))
        self.spot(p,r*.213,.916)
        self.spot(p,r*.139,.083)
        for t in np.arange(7)*tau/7+angle:
            self.spot(p+heading(t)*r*.181,r*.047,.033)
            self.spot(p+heading(t)*r*.237,r*.029,.936)
        self.spot(p,r*.071,.819)
    def bud(self,p,a,k=1.):
        p=np.array(p);u=heading(a)*k;v=tangent(u)
        self.leaf(p,p+u*13+v*4,6.7*k,-1.1*k,.705)
        self.leaf(p,p+u*15-v*3,7.55*k,2.1*k,.848)
        self.leaf(p-u*4,p+u*9-v*5,3.7*k,.14*k,.895)
        self.leaf(p-u*3,p+u*6+v*6,3.3*k,1.2*k,.854)
    def ring(self,p,r,w,ink=.876,phase=.15,n=424):
        t=np.arange(n+1)*tau/n
        d=r+.165*np.sin(5*t+phase)+.133*np.sin(9*t-phase)
        self.line(p+d[:,None]*np.c_[np.cos(t),np.sin(t)],ink,w)
    def bough(self,origin,direction=1):
        # A different spray on each cheek of a jug, with two lighter
        # single stems between. The leaves stay away from the handle.
        u=direction
        def pt(x,y):return V(origin+x*u,y)
        rd=self.random.uniform
        a,b,c=rd(-4.,6.),rd(-6.,6.),rd(-5.,4.)
        self.shoot(pt(-35,178),pt(-16,147),pt(11,99),pt(-15+a,68),9,1.16,u)
        self.shoot(pt(-31,174),pt(21,137),pt(53,154),pt(69,109),6,.799,-u)
        self.shoot(pt(-8,118),pt(-31,138),pt(-57,111),pt(-57,86),6,.673,u)
        self.shoot(pt(6,144),pt(61,139),pt(23,108),pt(32,76),6,.751,u)
        self.path(pt(-29,169),pt(9,138),pt(15,201),pt(64,155),1.21,.761)
        self.leaf(pt(1,164),pt(33,180),5.9,4*u,.8)
        self.leaf(pt(13,168),pt(45,157),5.3,-5*u,.911)
        self.leaf(pt(-25,155),pt(-68,143),6.81,-4*u,.851)
        self.leaf(pt(-21,155),pt(-59,168),9.1,5*u,.862)
        self.path(pt(-33,177),pt(-55,156),pt(-79,193),pt(-96,154),1.27,.876)
        self.leaf(pt(-63,171),pt(-96,173),6.9,3*u,.771)
        self.bud(pt(-93,159),-pi/2-u*.71,.714)
        self.bud(pt(32,76),-pi/2+.365*u,1.023)
        self.bud(pt(65,154),-.81 if u>0 else pi+.81,.733)
        self.shoot(pt(-10,82),pt(31,94),pt(46,39),pt(61,45),6,.63,u)
        self.path(pt(59,45),pt(78,39),pt(75,73),pt(95,56),1.33,.74)
        self.bud(pt(92,59),-.661 if u>0 else pi+.661,.87)
        self.flower(pt(-15+a,65),32.4+c,-1.72 if u>0 else -2.155,.87)
        self.flower(pt(72,104+b),18.2,1.75,.97,.64)
        self.flower(pt(-63,80+c),14.2,.61,.914,.817)
        for x,y,t in [(9,32,1.2),(14,26,.88),(17,33,.67),(-76,127,.96),(-83,124,1.54),(82,131,1.32),(85,135,.67)]:
            self.spot(pt(x,y),t,rd(.643,.94))
    def plate(self,p,garland=True):
        self.ring(p,110.,1.88,.872)
        self.ring(p,106.,.71,.79)
        if garland:
            self.ring(p,76.,1.11,.711)
            self.ring(p,72.6,.674,.509)
            for i in range(7):
                a=i*tau/7-.472
                def point(t,d):return p+heading(a+t)*d
                self.shoot(point(.039,90),point(.276,82),point(.468,105),point(.73,91),6,.512,1)
                self.flower(point(.0,92),11.43,a+.642,.951,.812)
            self.shoot(p+[-19,47],p+[12,19],p+[-13,16],p+[3,-13],6,.724)
            self.shoot(p+[-16,43],p+[3,20],p+[27,39],p+[36,5],4,.608)
            self.leaf(p+[-3,18],p+[-32,8],7.27,-4.,.753)
            self.bud(p+[35,7],-.788,.88)
            self.flower(p+[2,-16],27.861,-1.913)
        else:
            self.ring(p,101.4,1.37,.779)
            for i in range(34):
                a=i*tau/34
                r=heading(a)
                self.leaf(p+81.4*r,p+96*r+tangent(r)*4,5.4,1.41,.732)
                self.spot(p+92.54*heading(a+.095),1.67,.947)
            self.ring(p,76.,1.6,.9)
            self.ring(p,70.,.77,.742)
            self.shoot(p+[-25,32],p+[-6,39],p+[15,-8],p+[19,-35],5,.799,-1)
            self.bud(p+[19,-32],-1.278,.936)
            self.flower(p+[-4,-4],30.68,.78,.987,.741)
    def arrangement(self):
        self.bough(128.,1)
        self.bough(384.,-1)
        self.plate(V(128,389),True)
        self.plate(V(384,389),False)
        for y,w,t in [(216,3.1,.88),(222,.92,.762),(234,1.7,.842),(243,6.81,.816),(251,1.16,.845)]:
            x=np.arange(513)
            v=y+.381*np.sin(.076*x+1.1)+.328*np.sin(.049*x)
            self.line(np.c_[x,v],t,w)
        return self
    def finish(self):
        # A little pigment runs to the edge of each brushstroke as it
        # dries. Drag a few broken strokes in the dissolved cobalt.
        rng=np.random.default_rng(41069)
        scale=2
        n=512*scale
        j,i=np.mgrid[:n,:n].astype('f')
        def wash(blur):
            a=gaussian_filter(rng.standard_normal((n,n)).astype('f'),blur*scale)
            return a/np.std(a)
        raw=np.asarray(self.ink.resize((n,n),Image.Resampling.LANCZOS),dtype='f')/255.
        xx=i+scale*(.108*wash(1.1)+.162*wash(5.91))
        yy=j+scale*(.134*wash(.68)+.184*wash(6.2))
        wet=map_coordinates(raw,[yy,xx],order=1,mode='nearest')
        pool=gaussian_filter(wet,.881)
        glaze=wash(4.281)
        cloud=.862+.063*wash(.57)+.083*wash(2.872)+.055*glaze
        amount=np.clip(.971*wet*cloud+.092*pool+.089*(wet-pool)+.023*gaussian_filter(pool,3.4),.0,1.)
        porcelain=np.array([252.3,248.1,235.8])+(.61*glaze+.42*wash(.867))[...,None]
        # Soft layered underglaze. A pale trace is lavender. Heavier
        # loads run to blue-black in the stamens and the stems.
        a=amount[...,None]**.798
        col=porcelain*(1.-a)+np.array([23.,54.,105.])*a
        col+=np.array([1.,3.,12.])*np.sin(a*pi)
        return Image.fromarray(np.rint(col).clip(0,255).astype('uint8'))

@lru_cache
def packed():
    # Unroll the two rims before printing. A continuous ring crossing
    # the edges of a low-sided vessel should stay at constant height.
    # The flatter centre is left in plan to retain the original drawing.
    raw=np.array(transfer())
    out=raw.copy()
    out[512:]=[252,248,236]
    for i in [0,1]:
        src=128+256*i
        dest=80+159*i
        out[(333-66)*2:(333+66)*2,(dest-66)*2:(dest+66)*2]=raw[(389-66)*2:(389+66)*2,(src-66)*2:(src+66)*2]
        sample=out[(333-66)*2:(333+66)*2,(dest-66)*2:(dest+66)*2]
        A,B=np.mgrid[-132:132,-132:132]
        sample[(A+.5)**2+(B+.5)**2>129**2]=[252,248,236]
        phase=406+i*54
        yy,xx=np.mgrid[phase*2-6:phase*2+98,:1024]
        a=((xx+.5)/1024.-.5)*tau
        r=68.+(yy+.5)/2.-phase
        y=(389.+r*np.cos(a))*2.-.5
        x=(src+r*np.sin(a))*2.-.5
        out[yy,xx]=np.stack([map_coordinates(k,[y,x],order=1,mode='nearest')for k in np.moveaxis(raw,2,0)],2)
    return Image.fromarray(out)
@lru_cache
def palette(level=0):
    assert level in (0,1)
    w=[512,224][level]
    work=packed().resize((w,w),Image.Resampling.LANCZOS)
    # Keep the wash in the ink. A single warm porcelain value in blank
    # areas compresses well and tolerates transitions over trim cuts.
    a=np.array(work)
    a[a[:,:,0]>=246]=[252,248,236]
    return Pixels(Image.fromarray(a).quantize(48 if not level else 32,dither=Image.Dither.NONE))
@lru_cache
def transfer():
    return Nib().arrangement().finish()
