"""Silk and lacquer on a double-sided folding fan. Half a millimetre per
texel on the main panels, two long strips of inlay under the second face.
"""
from mesh import *
from smallpress import Pixels,matte
from floors import quantise
from pavers import cloud,ramp
from pleat import INNER,OUTER,N,STEP
import random

DENSITY=1916.
ROW=368
SIZE=(768,844)
BRASS=(16,761)
WOOD=(16,799)
def panel_uv(points,reverse=False):
    return np.column_stack((384+points[:,0]*DENSITY,8+ROW*int(reverse)+(.241-points[:,1])*DENSITY))
def panel_plane():
    y,x=np.mgrid[:ROW,:768]+.5
    return (x-384)/DENSITY,.241-(y-8)/DENSITY

def boughs(x,y,a,r):
    # Two arching stems, drawn with a pointed pen. A few detached leaves
    # are left to follow the air away from the stems.
    p=Paint(768,ROW,ss=3,bg='000000')
    q=random.Random(3899)
    def at(angle,r):return V(384+sin(angle)*r*DENSITY,8+(.241-r*cos(angle))*DENSITY)
    def spray(path,width,c):
        pts=np.array([at(*pair) for pair in path])
        t=np.arange(len(pts))
        from scipy.interpolate import CubicSpline
        curve=CubicSpline(t,pts)
        for j in np.arange(0,t[-1],.04):
            p.line([curve(j),curve(j+.04)],c,width*(1-.71*j/t[-1]))
        return curve
    def leaf(begin,end,bulge,bend,tone):
        d=end-begin
        normal=unit(V(d[1],-d[0]))
        def side(t):
            u=sin(t*pi)**.85*(1.3-.6*t)
            c=begin+t*d+u*bend*normal
            return c,c+normal*u*bulge,c-normal*u*bulge*.63
        qs=np.array([side(v) for v in np.linspace(0,1,13)])
        p.poly([*qs[:,1],*qs[::-1,2]],tone)
        p.line(qs[:-3,0],'271b11',.96)
    for k in range(2):
        path=[(-.961,.138),(-.771,.152),(-.662,.172),(-.414,.186),(-.207,.201),(-.102,.214)] if not k else [
            (.943,.161),(.712,.176),(.488,.171),(.271,.147),(.117,.151),(-.043,.153),(-.231,.15)]
        c=spray(path,3.37 if not k else 2.81,'eece86')
        for j,t in enumerate(np.arange(.264,len(path)-.05-1,.35)):
            d=unit(c(t+.04)-c(t))
            f=V(d[1],-d[0])
            length=q.uniform(22,55)
            sign=1 if j%2 else -1
            v=c(t)+d*length*.84+f*sign*length*q.uniform(.29,.96)
            leaf(c(t),v,.091*length,sign*q.uniform(3,9),q.choice(['fae0a9','ecc376','f1a749','a59855']))
    for j in range(33):
        s=at(q.uniform(-.85,.87),q.uniform(.122,.223))
        v=V(q.uniform(7,22),q.uniform(-13,11))
        leaf(s,s+v,2.47,q.uniform(-4.32,4.2),'cf9473')
    return np.array(p.image().convert('RGB'),float)

def cloth(front='722f32',back='382c2d',design=boughs,reverse=None):
    x,y=panel_plane()
    r=np.hypot(x,y)
    a=np.arctan2(x,y)
    rng=np.random.default_rng(415)
    # The textile has a radial warp and a circumferential weft.
    towel=cloud(768,419,[(.27,.788),(.39,3.77),(.3,13.99)])[:ROW]
    grit=rng.normal(size=x.shape)
    weft=np.sin(tau*780*r+1.43*towel)*np.cos(692*a+1.31*towel)
    shading=np.clip(np.round((.044*weft+.024*grit+.056*towel)*28)/28,-.225,.225)
    finish=[]
    glints=[]
    mat=[]
    for i,(base,pattern) in enumerate([(front,design),(back,reverse)]):
        # Edge binding and the two thin running threads are part of the weave.
        edge=np.abs(r-OUTER)
        bottom=r-INNER
        body=rgb(base)*(1.+shading[:,:,None])
        dye=rgb('edd397')*(1+.459*shading[:,:,None])
        brass=np.zeros_like(x)
        rough=np.full(x.shape,.666 if i==0 else .58)
        if pattern:
            art=pattern(x,y,a,r)
            alpha=np.clip(np.max(art,axis=-1)*.024,0.,1.)
            body+=(np.maximum(art*(1.+.57*shading[:,:,None]),body)-body)*alpha[:,:,None]
            if not i:
                brass+=alpha*.187
                rough-=alpha*.192
        outer=r+.000088*grit
        band=ramp(outer,OUTER-.00328,OUTER-.00278)+(1-ramp(bottom,.0016,.0021))
        band+=ramp(outer,OUTER-.00611,OUTER-.00567)-ramp(outer,OUTER-.00532,OUTER-.00489)
        band+=ramp(bottom,.0043,.00461)-ramp(bottom,.00509,.00543)
        seam=ramp(np.cos(a*tau/STEP),.981,1.)*.312
        seam+=(np.sin(a*661.+r*43)>.31)*np.exp(-((bottom-.0039)/.00054)**2)*.451
        fleck=ramp(grit+.23*towel,2.72,3.38)*(.532 if not i else .704)
        k=np.clip(band+seam+fleck,0,1)
        body+=(dye-body)*k[:,:,None]
        outer=(abs(a)>.991)|(r>OUTER+.0031)|(r<INNER-.0046)
        body[outer]=rgb(base)
        finish.append(body)
        glints.append(np.maximum(brass,k*.6))
        mat.append(rough+(.32-rough)*k)
    # Rosewood reeds and long leaf-shaped end guards. Strips run from
    # heel to head, with the metal medallion on a separate white patch.
    p=Paint(768,SIZE[1]-ROW*2,ss=3,bg='ffffff')
    q=random.Random(3582)
    for y,h,color in [(6,48,'67412e'),(61,42,'9d6342')]:
        p.fill((38,y,760,y+h),color)
        for k in range(108):
            x=q.uniform(37,753);v=q.uniform(y,y+h)
            col=blend(color,q.choice(['2b1511','cc7745','eab069','71352a']),q.uniform(.07,.376))
            p.line([(x,v),(min(760,x+q.uniform(30,340)),v+q.uniform(-1.3,1.45))],col,q.uniform(.4,1.4))
        for c,d,w in [('f2c987',3.3,2.1),('45291f',5.2,1.),('e1a068',-3.4,.97)]:
            for sg in [-1,1]:
                a=y+h/2+sg*(h/2-abs(d))
                p.line([(38,a),(760,a)],c,w)
    for x,w in [(124,1.8),(131,4.),(641,2.26),(649,4.45),(684,1.1)]:
        p.line([(x,6),(x,54)],'e2ad58',w)
    for j in range(7):
        x=183+j*68
        p.poly([(x-34,30),(x,22),(x+34,30),(x,38)],'d1984e')
        p.poly([(x-24,30),(x,25),(x+24,30),(x,35)],'553326')
        p.oval((x-4,26,x+4,34),'f9cc7c')
    for j in range(3):
        x=215+202*j
        p.poly([(x-30,82),(x,68),(x+30,82),(x,96)],'f2ca85')
        p.poly([(x-22,82),(x,74),(x+22,82),(x,90)],'4f271a')
    pix=np.asarray(p.image().convert('RGB'),float)
    finish.append(pix)
    shine=np.full(pix.shape[:2],.406)
    metallic=np.maximum(0.,ramp(pix[:,:,0],181.,211.)*.675)
    metallic[:,:33]=.023
    metallic[:48,:33]=.766
    shine[:48,:33]=.29
    glints.append(metallic);mat.append(shine)
    def low(a):
        x=np.vstack(a)
        y=x.reshape(SIZE[1]//4,4,SIZE[0]//4,4).mean(axis=(1,3))
        return np.round(y*24)/24
    # Assign a neutral solid and a brass swatch.
    finish[0][:13,:13]=255
    glints[0][:13,:13]=0
    return Pixels(quantise(np.vstack(finish))),matte(low(mat),metal=low(glints))

@lru_cache
def russet():
    return cloth()
