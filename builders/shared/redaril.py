"""A winter yew in four pieces of foliage. Draw fine, flat needles
on alternate sides of the young stems. Fold a lighter strip back
along each leaf. Fill the margins of the mask but keep the trees
free of painted lighting. Every colour is a material colour.
"""
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
from math import sin,cos,pi,tau,hypot
from mesh import V,rgb,tint,unit
from functools import lru_cache
from finish import Surface,Pixels
import numpy as np
import random
from hearthgrain import field,grade,step
N=512
CELL=232
ROW=256
def flip(q):return V(-q[1],q[0])
def pixel(c):return tuple(np.clip(np.rint(rgb(c)),0,255).astype(int))
def point(v):return tuple(map(float,v))
SS=3
def panicle(k):
    r=random.Random(42989+53*k)
    w,h=CELL,ROW
    sheet=Image.new('RGBA',(SS*w,SS*h),(48,72,62,0))
    g=ImageDraw.Draw(sheet)
    def area(q,c):
        a=np.array(q)*SS
        g.polygon([point(v)for v in a],fill=pixel(c))
    def seed(p,rad,hue):
        def berry(z,rx,ry,c):
            a=z*SS
            v=V(rx,ry)*SS
            g.ellipse([point(a-v),point(a+v)],pixel(c))
        berry(p,rad,rad*1.133,'85321e')
        berry(p-.314,rad*.879,rad*.942,hue)
        berry(p+V(.376,.628),rad*.524,rad*.521,'773420')
        berry(p+V(.342,.773),rad*.385,rad*.371,'472b1e')
    def leaf(q,p,width,blade):
        a=p-q
        b=unit(flip(a))*width
        w=r.uniform(.37,.89)
        j=r.uniform(-.372,.372)*b
        vals=[q,q+.187*a-.74*b,q+.583*a-.876*b+j,p-.146*a-.611*b+j,p,
              p-.136*a+.583*b+j,q+.477*a+b+j,q+.146*a+.771*b]
        area(vals,blade)
        edge=tint(blade,r.uniform(1.07,1.227))
        area([q,q+.364*a+.186*b+j*.45,q+.81*a+.107*b+j*.876,p,
             p-.128*a+.531*b+j,q+.473*a+.591*b+j],edge)
    def spray(a,b,width,index,depth,tone,count):
        d=b-a
        rgt=unit(flip(d))
        curl=r.uniform(-.202,.202)*np.linalg.norm(d)
        def at(t):
            return a+t*d+curl*t*(1.-t)*rgt
        for j in range(5):
            t=j/5.;u=(j+1)/5.
            p=at(t);q=at(u)
            z=width*(1.-.779*t)*rgt
            area([p+z,p-z,q-.781*z,q+.781*z],tone)
        buds=[]
        for j in range(count):
            frac=(j+r.uniform(.232,.76))/count
            s=-1. if j%2 else 1.
            t=.041+frac*.956
            q=at(t)
            along=unit(d+rgt*curl*(1.-2.*t))
            if depth:
                length=(24.4+40.81*sin(pi*t)**.711)*(1.-.361*t)*r.uniform(.863,1.221)
                length*=min(1.,np.linalg.norm(d)/132.)
                p=q+unit(flip(along)*s*r.uniform(.524,.993)+along*r.uniform(.671,1.314))*length
                blade=tint(r.choice([tone,'485833','5c613b','485035']),r.uniform(.881,1.122))
                spray(q,p,width*.492,index,depth-1,blade,max(8,int(length*.56)))
            else:
                yaw=r.uniform(.673,1.461)*(1.-.392*t)
                scale=(.738+sin(pi*t)*.461)*r.uniform(.865,1.307)
                length=scale*r.uniform(9.16,14.866)
                p=q+(s*flip(along)*sin(yaw)+along*cos(yaw))*length
                c=['384e38','3e5d48','4d7150','406554','2c5748','536445','49583a','455f45','526c53','465e41']
                tone0=tint(r.choice(c),r.uniform(.78,1.243)+.054*t+(k==3)*.128)
                leaf(q,p,scale*r.uniform(.936,1.696),tone0)
                if k in (0,3) and frac<.66 and r.random()<.0121:
                    buds.append(q+flip(along)*s*4.1)
        for p in buds:seed(p,r.uniform(2.13,3.21),r.choice(['b14630','bc4026','bc5334','a93b20']))
    start=V(w*.5,h-7.)
    # The spray may bend either way and forks differ. Young leaves
    # splay broadly then point towards the tip of the leader.
    stems=[(-53.,68.,.083,26), (61.,79.,.134,28),
           (-9. if k%2 else 12.,41.,.0,42)]
    for j,(x,y,fork,count)in enumerate(stems):
        a=start
        p=V(w*.5+x+r.uniform(-8.,8.),y+r.uniform(-4.,5.))
        spray(a,p,1.619+(.512 if j==2 else .0),j,1,'775437'if j!=2 else'88633c',count)
    # Millimetres vary with the length of the branch which carries
    # the spray. Leave a clear margin on the side curls in every case.
    a=sheet.getbbox()
    span=a[2]-a[0]
    box=sheet.crop(a)
    y1=7*SS;y2=249*SS
    xspan=min(span,(w-12)*SS)
    off=(w*SS-xspan)//2
    final=Image.new('RGBA',sheet.size,(0,0,0,0))
    final.paste(box.resize((xspan,y2-y1),Image.Resampling.LANCZOS),(off,y1))
    return final
@lru_cache
def ink():
    im=Image.new('RGBA',(N*SS,N*SS),(0,0,0,0))
    for i in range(4):
        sprig=panicle(i)
        im.paste(sprig,((i%2)*CELL*SS,(i//2)*ROW*SS))
    # Low contrast bark. The last two metres of the trunk mostly
    # disappear behind the lower branches.
    rng=np.random.default_rng(11017)
    shape=np.zeros((N,N-2*CELL))
    v=field(shape,(12.99,1.46),rng)
    g=field(shape,(4.33,.592),rng)
    s=field(shape,(1.062,.449),rng)
    bark=grade(.469+.067*v+.053*g+.054*s-.161*step((-g-v-1.033)*1.82),
               ['2b221e','503631','654331','7a5142','927459','ada68b'],[.052,.315,.488,.563,.679,.923])
    swatch=Image.fromarray(np.clip(bark,0,255).astype('u1'))
    im.paste(swatch.resize(((N-2*CELL)*SS,N*SS),Image.Resampling.BILINEAR),(2*CELL*SS,0))
    return im
def bleed(picture,boost=.0):
    pix=np.array(picture)
    a=pix[:,:,3].astype(float)
    idx=distance_transform_edt(a<128.,return_indices=True,return_distances=False)
    c=pix[tuple(idx)][:,:,:3]
    c=np.array(Image.fromarray(c).quantize(106,dither=Image.Dither.NONE).convert('RGB'))
    strength=np.clip(a/255.,0.,1.)**(1.-boost)
    strength=np.clip(np.rint(strength*7.)*(255./7.),0,255).astype('u1')
    return Image.fromarray(np.dstack([c,strength]))
@lru_cache
def chart(l):
    s=[512,384,192][l]
    return bleed(ink().resize((s,s),Image.Resampling.LANCZOS),[.087,.116,.261][l])
def blank(l):
    return Surface(rough=.755,paint=Pixels(chart(l)),repeat=False,cut=True,both=True)
def uv(k,t,u,l):
    z=chart(l).size[0]/N
    return V((k%2+.5)*CELL+u*(CELL*.5-3.),(k//2+1)*ROW-5.-t*(ROW-10.))*z
def bark(u,y,l):
    return V(CELL*2+5.+38.*u,506.-y*111.)*(chart(l).size[0]/N)
