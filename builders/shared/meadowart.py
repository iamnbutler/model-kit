"""Original painted broadcloth. Three continuous drops aligned across
the folds, printed before the oak battens go on. The reserved strip
carries the plain lining, oak stiles, and the brass of the piano hinges.
"""
from mesh import *
from smallpress import Alloy,Pixels,matte
from scipy.ndimage import gaussian_filter,map_coordinates
from pavers import cloud,ramp
import random
CELL=288
LEFT=160
W=864
H=824
MB='283c40'
FAR='785c41'
GOLD='d5a953'
CREAM='edd8a6'
STEM='4b5a41'
MOSS='797942'
LIME='cda550'
def strip(p,points,widths,color,edge=None):
    pts=np.asarray(points)
    dirs=np.gradient(pts,axis=0)
    d=dirs/np.linalg.norm(dirs,axis=1)[:,None]
    v=np.stack([-d[:,1],d[:,0]],1)
    a=pts+v*np.asarray(widths)[:,None]*.5
    b=pts-v*np.asarray(widths)[:,None]*.5
    p.poly(np.vstack([a,b[::-1]]),color)
    if edge is not None:p.poly(np.vstack([a,pts[::-1]]),edge)
def leaf(p,from_,to,bow,width,pigment,reverse,mid=None):
    o=np.asarray(from_,float)
    a=np.asarray(to)-o
    tangent=unit(a)
    s=V(-tangent[1],tangent[0])
    t=np.linspace(0.,1.,24)
    xy=o+np.outer(t,a)+np.outer(4*t*(1.-t)*(.74+.71*t),bow*s)
    w=width*np.sin(t*2.23+.42)**.81*(1.-t**2.22)
    strip(p,xy,w,pigment,reverse)
    if width<10.:p.line(xy,pigment,max(1.64,width*.391))
    if mid is not None:p.line(xy[2:-2],mid,.76)
def fan(p,x,y,w,k,seed):
    q=random.Random(seed)
    stem=q.choice(['707047','555a36','737542','565e41'])
    light=q.choice(['edcf8a','f6dea0','e8bd7a','f1ddaa'])
    start=V(x,y)
    for i in range(k):
        theta=(i/(k-1)-.5)*2.13+q.uniform(-.083,.083)
        h=w*q.uniform(.75,.92)
        o=start+V(sin(theta)*w,-cos(theta)*h)
        p.line([start,o],stem,max(.83,w*.024))
        for j in range(6):
            a=(j/5.-.5)*2.993+theta
            r=w*q.uniform(.136,.213)
            z=o+r*V(sin(a),-cos(a))
            p.line([o,z],MOSS,.83)
            v=q.uniform(.026,.065)*w
            p.oval((*list(z-V(v,v)),*list(z+V(v,v))),light if j%4 else GOLD)
            if w>32:p.line([z,z-Y[:2]*v*1.35],CREAM,.781)
    p.line([start+V(-w*.097,-w*.142),start,start+V(w*.097,-w*.087)],GOLD,1.05)
def population(p,x,y,w,h,hue,seed):
    q=random.Random(seed)
    # A little copse of willows. Trunks visible through broken edges.
    for j in range(7):
        a=x+q.uniform(-.381,.381)*w
        c=blend(hue,'cc9960',.081*j)
        r=w*q.uniform(.098,.205)
        height=q.uniform(.57,.936)*h
        p.line([(a,y),(a-r*.2,y-height*.576)],'5f563d',2)
        for i in range(7):
            dx=q.uniform(-.68,.68)*r;dy=q.uniform(.643,.84)*height
            rad=q.uniform(.43,.816)*r
            p.oval((a+dx-rad,y-dy-rad,a+dx+rad,y-dy+rad),c)
            for k in range(4):
                u=a+dx+rad*q.uniform(-1,1)
                p.line([(u,y-dy),(u-rad*.062,y-dy+q.uniform(.61,2.34)*rad)],c,q.uniform(.6,2.1))

def wateriris(p,x,y,s,turn=0.,family=0):
    # Three spreading falls, one curled standard and two upright flags.
    deep,base,high,fleck=[
        ('93522b','cf872c','ffcb55','ffe390'),
        ('384960','506775','949c94','f5ca5d'),
        ('916537','c9a974','f4dba6','f8c664')][family]
    angle=turn*pi/180
    R=s*np.array([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])
    def pts(l):return V(x,y)+np.asarray(l)@R.T
    def shape(c,*l):p.poly(pts(l),c)
    def line(c,w,*l):p.line(pts(l),c,w*s)
    for i in (-1,1):
        def side(c,*l):shape(c,*[(u*i,v)for u,v in l])
        side(base,(0,4),(0,-12),(6,-26),(11,-27),(16,-23),(15,-16),(8,-12),(4,0))
        side(high,(1,-3),(4,-17),(10,-26),(13,-24),(10,-20),(8,-12))
        side(high,(0,2),(9,-9),(22,-11),(29,-7),(32,-2),(26,1),(18,4),(10,2),(4,5))
        side(base,(4,3),(11,-2),(20,-3),(32,-2),(29,7),(22,11),(18,12),(12,4))
        side(deep,(5,1),(16,0),(23,4),(14,3),(8,3))
        line(fleck,.91,(8*i,-2),(18*i,-4),(22*i,-6))
    shape(high,(-3,2),(-7,-12),(-5,-25),(0,-32),(4,-27),(7,-21),(4,-7),(2,2))
    shape(base,(1,1),(-5,-14),(-3,-24),(0,-29),(-1,-15),(4,-7))
    shape(deep,(-1,-3),(2,0),(5,2),(-1,8),(-5,3))
    shape(high,(-2,-1),(3,-1),(6,4),(11,11),(8,18),(4,23),(-4,21),(-11,19),(-13,11),(-8,5))
    shape(base,(-8,4),(-5,8),(-11,17),(-12,10))
    shape(fleck,(0,0),(3,4),(2,14),(-2,12),(-3,6))
    for k in range(-2,3):line(deep,.661,(k*.38,4),(k*2.1,8),(k*3,13+abs(k)))
    line(fleck,1.034,(4,5),(5,7),(7,12),(7,15))
def martin(p,x,y,s,deg):
    # A lifted shoulder and paired streamers. Two warm marks on the bib.
    a=deg*pi/180
    R=s*np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
    def shape(color,*v):p.poly(V(x,y)+np.array(v)@R.T,color)
    shape('626953',(-9,-2),(5,-14),(21,-20),(34,-22),(18,-16),(9,-9),(3,0))
    shape('233c40',(-26,0),(-19,-2),(-17,-5),(-11,-7),(6,-4),(24,2),(39,-6),(32,5),(46,18),(27,10),(8,5),(-2,6),(-12,4),(-17,1))
    shape('2b4749',(-7,-4),(-5,-20),(8,-37),(26,-45),(12,-30),(8,-18),(4,-9),(-1,-3))
    shape('66817c',(-4,-10),(0,-23),(13,-35),(6,-23))
    shape('1d393c',(-8,1),(-1,15),(16,29),(39,35),(25,25),(15,10),(5,3))
    shape('496263',(1,8),(13,21),(24,29),(16,26))
    shape('ecc587',(-12,2),(-4,2),(3,7),(20,22),(6,15),(-4,6))
    shape('bf572c',(-17,0),(-12,-2),(-8,0),(-11,2))
    shape('dcc285',(-15,-4),(-13,-5),(-14,-3))
def marsh():
    q=random.Random(32701)
    p=Paint(W,H,3)
    # Thin sky, early moon and the pale river in the middle distance.
    p.grad((0,0,W,392),'8e9e8d','ecd19c')
    p.grad((0,392,W,H),'b9b172','557771')
    p.oval((408,113,546,251),'c99752')
    p.oval((411,116,543,248),'f2d28a')
    for j in range(7):
        h=q.uniform(95,309)
        a=q.uniform(-180,730)
        w=q.uniform(98,334)
        c=blend('aab399','f0d4a2',q.uniform(.23,.865))
        for i in range(5):
            x=a+w*q.uniform(-.28,.4)
            y=h+i*3.8
            p.poly([(x,y+1),(x+w*.43,y-.3),(x+w*.53,y-q.uniform(2,7)),(x+w*.71,y-1),(x+w,y+.7)],c)
    x=np.arange(-5,W+7,3)
    for j,(h,c) in enumerate([(332,'979975'),(364,'878b5f'),(392,'646f54')]):
        r=h+(j+1.2)*4*np.sin(x*.014+j*1.75)+9*np.cos(.026*x+.37*j)+np.sin(.009*x-j*1.09)*22
        r-=np.abs(x-W*.472)*.0814
        p.poly([*list(zip(x,r)),(W,h+31),(0,h+31)],c)
        for _ in range(35):
            k=q.randint(0,len(x)-1)
            size=q.uniform(2.,7.)
            p.oval((x[k]-size*1.5,r[k]-size,x[k]+size,r[k]+size+3),c)
    for a,h,w,i in [(97,74,71,43),(224,37,55,94),(553,47,60,33),(728,112,113,8),(791,78,82,5),(822,133,75,6)]:
        population(p,a,406,w,h,'44564b',i)
    def river(y):return 390.-99.*sin((y-383)*.026)-.098*(y-385)
    def width(y):return 73+(y-382)*.923
    y=np.arange(399,H+6,3)
    a=[(river(k)-width(k),k) for k in y]
    b=[(river(k)+width(k)*1.544,k) for k in y]
    p.poly([*a,*b[::-1]],'839881')
    p.line(a,'b19a59',3.)
    p.line(b,'717744',7.)
    for _ in range(272):
        h=q.uniform(403,763)
        x=river(h)+width(h)*q.uniform(-.924,1.49)
        length=q.uniform(8,104)
        c=q.choice(['acb492','948d54','b6b076','d8be7b','ddc887','73897d'])
        p.poly([(x-length*.71,h+2),(x,h+q.uniform(-.85,.84)),(x+length*.43,h+.6),(x,h+q.uniform(.81,3))],c)
    martin(p,192,232,.88,-17)
    martin(p,107,202,.473,12)
    martin(p,404,166,1.486,16)
    martin(p,513,263,.645,-28)
    martin(p,680,186,.544,-27)
    # Narrow leaves and flowering rushes are legible from a room away.
    for x in range(-12,W+11,24):
        h=500-123*cos(x*.0075)+q.uniform(-63,82)
        for i in range(4):
            a=x+q.uniform(-43,25)
            leaf(p,(a,H+20),(a+q.uniform(-112,97),h+q.uniform(0,121)),q.uniform(-54,54),q.uniform(5.,14.),
                q.choice(['6b7644','768356','515f41','616339']),'8e8a4a')
    for j,(a,y,k) in enumerate([(33,322,1),(157,382,1),(252,517,0),(333,412,0),(392,441,0),(527,421,0),(625,252,1),(744,338,1),(767,297,1),(831,371,1)]):
        x=a+q.uniform(-47,34)
        leaf(p,(x,H+15),(a,y),q.uniform(-28,21),5,'4e5735','ae9147')
        if k:
            p.line([(a,y+5),(a+4,y-63)],'56402d',11.)
            p.line([(a-2,y),(a+2,y-61)],'ae7041',3.)
            p.line([(a+4,y-63),(a+5,y-76)],'876039',1.6)
        else:fan(p,a,y,44.,11,761+j)
    for j,(x,y,scale) in enumerate([(60,441,1.9),(123,527,1.38),(218,326,1.72),(260,442,.81),(347,531,1.61),(481,603,1.79),(615,503,1.54),(723,401,1.53),(788,493,1.89),(849,564,1.41)]):
        root=V(x+q.uniform(-13,38),H+5)
        leaf(p,root,V(x,y),q.uniform(-34.,14),7.7,STEM,MOSS,LIME)
        for k in [-1,1]:
            leaf(p,root,V(x+k*63,y+44),-k*q.uniform(9,35),q.uniform(12.5,23.4),MB,STEM,'b79447')
        leaf(p,(x,y+50),(x-18,y+7),6.,13.,STEM,MOSS,LIME)
        wateriris(p,x,y,scale,q.uniform(-22,17),[0,1,2,0,1,2,0,0,1,0][j])
    for j in range(47):
        x=q.uniform(-46.,W+24)
        leaf(p,(x,H+152),(x+q.uniform(-164,165),q.uniform(427,831)),q.uniform(-61,59),q.uniform(11.,28.),
             q.choice([MB,'4c644b','29484a','345349','736a39']),q.choice(['475f47','7d7e47','64683d']),q.choice(['909358','a5964a','8f9259']))
    for j,x in enumerate(np.arange(37,W,88)):
        y=q.uniform(584,766)
        leaf(p,(x+q.uniform(-23.,42.),H+9),(x,y),q.uniform(-12,19),4.,'73824e',GOLD)
        fan(p,x,y,q.uniform(20,46),q.randint(7,13),j+682)
    for j in range(3):
        lo=j*CELL+6.
        hi=(j+1)*CELL-6.
        for s,c,d in [(0,MB,3.1),(1.9,GOLD,1.52),(5,'755631',1.31)]:
            p.line([(lo+s,11+s),(lo+s,H-11-s),(hi-s,H-11-s),(hi-s,11+s),(lo+s,11+s)],c,d)
        for a,sign in [(lo,1),(hi,-1)]:
            for b,y in [(11,1),(H-11,-1)]:
                p.line([(a,b+39*y),(a+15*sign,b+25*y),(a+15*sign,b+15*y),(a+25*sign,b+15*y),(a+39*sign,b)],'5c623f',2.1)
                p.oval((a+15*sign-3,b+15*y-3,a+15*sign+3,b+15*y+3),GOLD)
    return p.im.resize((W,H),Image.Resampling.LANCZOS)

@lru_cache(None)
def inks():
    g=np.random.default_rng(61)
    y,x=np.mgrid[:H,:W+LEFT]
    def field(sy,sx):
        a=gaussian_filter(g.normal(size=x.shape),(sy,sx),mode='reflect')
        return a/a.std()
    base=np.array(marsh(),float)
    # Fine wear at the high edges of the print. Keep a little unprinted
    # flax between marks, with most of the sky left undisturbed.
    cloth=.39*field(.35,.45)+.245*field(5.,.61)+.243*field(.6,4.2)
    patina=.524*field(23.,23.)+.37*field(5.,5.)+.342*field(1.93,1.93)
    a=.184*field(2.87,2.40)+.13*field(.5,.713)
    b=.176*field(2.61,3.31)+.14*field(.51,.47)
    ink=np.zeros((*x.shape,3))
    ink[:,LEFT:]=np.stack([map_coordinates(val,[(y+a)[:,LEFT:],(x+b)[:,LEFT:]-LEFT],order=1,mode='nearest') for val in np.moveaxis(base,2,0)],2)
    ink[:,:LEFT]=rgb('cdb890')
    powder=ramp(.5*patina+.85*cloth,1.137,2.072)
    ink+=powder[:,:,None]*(rgb('dec49c')-ink)*.568
    tone=1+.020*patina+.014*cloth
    val=ink*tone[:,:,None]
    # Straight grain, with a diversion round the occasional knot.
    bark=.71*field(176,7)+.58*field(42,1.86)+.48*field(21,.61)+.29*field(5,.35)+.14*field(.4,.3)
    u=x+1.15*np.sin(y*.013+x*.067)+.762*field(48.,14.)+.29*field(12.,6.)
    c=map_coordinates(bark,[y,u],order=1,mode='reflect')
    pore=ramp(c+.411*cloth,.831,1.77)
    ray=ramp(bark*.277+field(7.,.66),1.683,2.677)
    timber=rgb('ad7144')[None,None,:]*(1.+.103*c-.033*cloth-.107*pore+.19*ray)[:,:,None]
    rough=.775+.061*cloth+.031*patina
    metal=np.zeros_like(rough)
    val[:,43:LEFT]=timber[:,43:LEFT]
    rough[:,43:LEFT]=np.clip((.481+.069*pore+.062*cloth)[:,43:LEFT],.28,.76)
    # Default solid colour and hinge sample.
    val[:24,:42]=255.
    metal[:24,16:42]=.93
    rough[:24,16:42]=.325
    rough[:24,:16]=.523
    im=Image.fromarray(np.clip(np.rint(val),0,255).astype('uint8'))
    rough=np.clip(rough,.263,.94)
    return im,rough,metal
@lru_cache(None)
def panels(level=0):
    img,r,m=inks()
    factor=[1,2,5][level]
    width=img.width//factor;height=img.height//factor
    a=img.resize((width,height),Image.Resampling.LANCZOS)
    dots=[177,128,88][level]
    col=a.quantize(colors=dots,dither=Image.Dither.NONE)
    mat=None
    if level<2:
        def thumb(x):
            i=Image.fromarray(np.rint(x*255).astype('uint8')).resize((width//4,height//4),Image.Resampling.BOX)
            return np.rint(np.asarray(i,float)*.063)/16.
        mat=matte(thumb(r),metal=thumb(m))
    return Pixels(col),mat
