"""Linen from a hand mill. The shoulder pleats converge under the cord.
Lower corners take the weight. Paint is one continuous grain-side repeat.
"""
from mesh import *
from colors import *
from mortar import white,paste,grit
from plaster import field
from build import part
from finish import Pixels
from scipy.ndimage import gaussian_filter
import random

@lru_cache(None)
def ticking():
    p=Paint(256,256)
    q=random.Random(591)
    seed=np.random.default_rng(2)
    a=Paint(236,210,ss=3,bg='dfcba3')
    for j in range(2):
        u=j*118
        for k in (-1,1):
            for b,w,c in [(25,4.6,'ad5945'),(20,1.6,'9d5043'),(30,1.24,'b35e4d'),(17,.98,'967460')]:
                x=u+59+k*b
                a.line([(x+sin(y*.072+b*.199)*.318,y) for y in range(0,217,3)],c,w)
    for x in [0,118,236]:
        for t,w,c in [(-1,3,'a98a6a'),(1,3,'f1deb7'),(1,.8,'967252')]:
            a.line([(x+t,0),(x+t,211)],c,w)
        for y in range(1,210,5):
            a.line([(x-2,y),(x+2,y+1)],'fcdfae',1.21)
    # Small raised side creases painted longitudinally and across the bias.
    for j in range(110):
        x=q.uniform(0,236)
        y=q.uniform(0,202)
        l=q.uniform(2,14)
        a.line([(x,y),(x+q.uniform(-.16,.16),y+l)],q.choice(['dac298','f7e6be','b7a283']),q.uniform(.36,.61))
    for j in range(20):
        x=q.randrange(0,119)+118*(j%2)
        y=q.uniform(12,196)
        u=q.uniform(-6,6)
        for k,c in [(.88,'c4ae89'),(0,'f7e9c5')]:
            pts=[(x+u*i/15+k+sin(i*.333),y+i) for i in range(16)]
            a.line(pts,c,.614)
    im=np.array(a.image().convert('RGB'),dtype=float)
    v,u=np.mgrid[:210,:236]
    # Darker at the heel, scattered dust and faint horizontal bands.
    z=field(210,236,seed)
    leak=np.clip((1+z*.47)*(v/210)**7,0,1)
    weave=.029*np.cos(pi*v+.71*np.cos(.88*u))+.043*np.cos(pi*u+.94*np.sin(v*1.2))
    im*=np.clip(1+weave+seed.normal(size=(210,236))*.037+z*.041-.328*leak,.584,1.24)[:,:,None]
    dust=np.clip((field(210,236,seed)-1.16)*.34,0,.747)
    im+=(rgb('ffeed1')-im)*dust[:,:,None]
    paste(p,Image.fromarray(np.rint(im).clip(0,255).astype('uint8')),14,7,pad=3)
    # A cord spun from three distinct bundles of fibre.
    for j in range(3):
        y=225+8*j
        p.grad((4,y,252,y+7),'cca577','9f744c')
        for x in range(5,249,6):
            p.line([(x+j,y+7),(x+3+j,y)],'674630',1.42)
            p.line([(x+j+2,y+7),(x+5+j,y)],'e1cf9b',1.04)
    return p

def sack(opened=False,far=False):
    m=Mesh(ao=.052 if not far else 0,rough=.93,paint=ticking())
    n=8 if far else 12
    # Height, half width and depth, lateral and rear shift, pinch, shading.
    rows=[(0,209,152,-6,1,3,.814),(38,254,189,-6,2,11,.91),(119,269,204,1,1,14,1),
          (224,261,207,-1,5,12,1),(247,256,201,-2,4,16,.913),
          (289,268,206,-4,5,12,1.04),(421,258,194,-8,-3,14,1)]
    if not opened:
        rows+=[(516,246,164,-16,-12,16,.976),(584,201,139,-24,-14,27,1.01),
          (657,131,87,-31,-31,23,1),(705,67,60,-35,-34,0,.83),
          (737,64,59,-35,-34,0,.864),(783,101,70,-14,-17,15,1.055),
          (820,130,73,16,-11,27,1),(817,105,58,16,-11,20,1),
          (782,64,37,-13,-17,6,.813),(743,32,23,-35,-34,2,.52)]
    else:
        rows+=[(502,246,192,-16,-7,21,1.029),(556,234,182,-21,-9,23,.854),
               (559,265,216,-23,-8,16,.85),(612,259,198,-25,-14,17,1.048),
               (659,227,164,-31,-17,21,1),(651,211,149,-31,-17,21,.894),
               (592,208,143,-24,-14,22,.911),(529,213,166,-18,-9,17,.867)]
    if far:rows=[rows[i] for i in ([0,2,6,9,10,11,13] if not opened else [0,2,6,9,11,14])]
    def ring(row,j):
        y,rx,rz,x0,z0,pinch,t=row
        pts=[];cs=[]
        for i in range(n):
            a=i*tau/n
            u=y/820
            # A pair of flattened seams and four broad folds at the neck.
            v=a+u*.13*sin(3*a-.4)+.031*sin(4*a+j*.41)
            fold=sin(5*a+u*3.35)+.44*cos(3*a+3.75)-.127*sin(7*a+1.621)
            wool=pinch*fold
            if y<140:
                wool+=17*abs(cos(a))**7
            d=min(1.0,abs(y-235)/100)
            bias=sin(3*a+1.77)*13+12*sin(a+.99)
            h=y if not y else y+min(1,y*.027)*(
                (1-d)*bias*1.57+sin(2*a+u*2)*7.71+7*cos(a+u*.634))
            if not opened and 699<y<750:h=y;v=a
            if not opened and y>780:h=y+(y-772)*.33*cos(a+.4)+11*sin(5*a)
            if opened and y>=500:h=y+14*sin(2*a+.22)+24*cos(a+.93)-24*max(sin(a),0)**5
            p=V(x0+(rx+wool)*cos(v),h,z0+(rz+wool*.84)*sin(v))
            pts.append(p*.001)
            cs.append(tint('fffefb',t*max(.68,.981+.074*fold)))
        return pts,cs
    circles=[ring(row,j) for j,row in enumerate(rows)]
    for j in range(len(circles)-1):
        a,c=circles[j];b,d=circles[j+1]
        target=0 if far else (len(circles)-5 if opened else len(circles)-4)
        if not opened and rows[j][0]==705:
            if far:
                for i in range(n):
                    k=(i+1)%n
                    m.face([a[i],b[i],b[k],a[k]],'835739',smooth='band')
                continue
            bands=[a]+[[mix(u,v,t)+V(cos(i*tau/n),0,sin(i*tau/n))*e for i,(u,v) in enumerate(zip(a,b))] for t,e in [(.36,.008),(.61,.0055)]]+[b]
            for r,(v,w) in enumerate(zip(bands,bands[1:])):
                for i in range(n):
                    k=(i+1)%n
                    uv=uvbox(6+i*240/n,225+(2-r)*8,240/n,7)
                    m.face([v[i],w[i],w[k],v[k]],white,uv=[uv[t] for t in (0,3,2,1)],smooth='band')
            continue
        for i in range(n):
            k=(i+1)%n
            x=14+236*i/n
            w=236/n
            coords=lambda t:214-203*(rows[t][0]/(660 if opened else 820))
            uv=uvbox(x,coords(j+1),w,coords(j)-coords(j+1))
            m.face([a[i],b[i],b[k],a[k]],[c[i],d[i],d[k],c[k]],uv=[uv[t] for t in (0,3,2,1)],smooth='heel' if not target or j<target else 'hem')
    def cap(row,c):
        centre=sum(row)/len(row)
        for i in range(n):m.face([row[i-1],row[i],centre],c,-Y)
    cap(circles[0][0],'886343')
    if not opened:
        a=circles[-1][0]
        for i in range(n):m.face([a[i],sum(a)/n,a[i-1]],'87654c' if far else '362c31',Y)
        if not far:
            a=V(-.023,.721,.031)
            m.box(a,(.028,.034,.025),'a27449',R=rot(17,Z))
            for i in [-1,1]:
                path=[a,V(-.019+.017*i,.717,.044),V(-.017+.032*i,.691,.058),
                       V(-.015+.049*i,.651,.089),V(-.015+.053*i,.615 if i==1 else .633,.132)]
                m.pipe(path,[.007,.008,.007,.007,.004],'b48351' if i<0 else 'e2bf7e',5)
    else:
        border=circles[-1][0]
        mid=V(.024,.576,.021)
        inner=[mix(mid,p,.652)+Y*.018 for p in border]
        dip=V(.049,.523,.014)
        for i in range(n):
            k=(i+1)%n
            m.face([border[i],inner[i],inner[k],border[k]],['bc9c70','fff3d1','ffe8cd','b49a76'],Y,smooth='flour')
            m.face([inner[i],dip,inner[k]],['fff1dd','dab788','fceed6'],Y,smooth='flour')
    if far:
        m.paint=Pixels(ticking().image().convert('RGB').resize((64,64),Image.Resampling.LANCZOS).quantize(82,dither=Image.Dither.NONE))
        for f in m.faces:f[2][:]*=.25
    return m
def make(add):
    add('mill-sack','Gathered mill sack','Containers','flour mill grain ticking salt delivery produce linen dry goods trade sack bag shoulder fibre twine cord',
        'Linen with two worn stripes each side. Set the broad, compressed foot on the floor. The mouth gathers under a three-strand tie, or folds back over a scoop of flour.',
        sack,(31,18),base=('tied','Tied'),states=[
          ('flour','Flour','Cuff rolled back over a shallow hollow in the flour.',lambda:sack(True)),
          ('distant','Distant tied','Plain cord with a creased silhouette.',lambda:sack(far=True))])
