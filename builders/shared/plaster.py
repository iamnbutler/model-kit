"""Exterior render, lime plaster, beaded panelling and paint from one small atlas."""
from mesh import *
from colors import *
from scipy.ndimage import gaussian_filter
from surfaces import inset
import random

def field(n,m,rng):
    base=rng.normal(0,1,(n,m))
    def noise(d):
        a=gaussian_filter(base,d,mode='wrap')
        return a/a.std()
    return noise(.7)*.39+noise(2)*.54+noise(7)*.44+noise(19)*.69

def lime(p,rect,rng,seed,colors,cold='696252'):
    x,y,w,h=rect
    r=np.random.default_rng(seed)
    n=field(h,w,r)
    a=field(h,w,r)
    Y,X=np.mgrid[0:h,0:w]
    t=np.clip(n*.248+.465,0,1)
    col=rgb(colors[0])+(rgb(colors[1])-rgb(colors[0]))*t[:,:,None]
    # Trowel marks and a bloom of wear above the plinth.
    water=np.clip(a-.42,0,1)
    d=(Y/h)**6
    k=np.maximum(.3,1-.09*(1-Y/h)**5-.11*d-np.maximum(0,-n-1.6)*.023)
    col*=k[:,:,None]
    flake=np.maximum(0,.016-(n+3.21)*.19)+d*water*.2
    col+=(rgb(cold)-col)*np.clip(flake,0,.86)[:,:,None]
    im=Image.fromarray(np.rint(col).clip(0,255).astype('uint8'))
    s=p.scale
    p.im.paste(im.resize((s*w,s*h),Image.Resampling.BILINEAR),(s*x,s*y))
    for i in range(w*2):
        u=rng.uniform(x+3,x+w-3);v=rng.uniform(y+3,y+h-3)
        a=rng.uniform(.14,.74)
        p.oval((u-a,v-a,u+a,v+a),tint(rng.choice(colors),rng.uniform(.77,1.06)))
    # Dried hairline cracks start under the cornice, stop long before the floor.
    for t in range(4):
        u=rng.uniform(x+48,x+w-48)
        v=y
        pts=[(u,v)]
        for j in range(rng.randint(4,15)):
            u+=rng.uniform(-3.4,3.3)
            v+=rng.uniform(1.9,8)
            pts.append((u,v))
        p.line(pts,tint(colors[0],.758),.39)
        p.line([(u+.54,v) for u,v in pts],colors[1],.35)

def enamel_strip(p,x,y,w,h,dark,med,light,rng):
    p.grad((x,y,x+w,y+h),med,dark)
    for j in range(85):
        u=rng.uniform(x+1,x+w-4)
        v=rng.uniform(y+2,y+h-2)
        p.line([(u,v),(min(x+w-1,u+rng.uniform(3,57)),v+rng.uniform(-.58,.6))],
              tint(med,rng.uniform(.85,1.18)),rng.uniform(.25,.89))
    for d,c in [(1,light),(3,dark),(h-4,light),(h-2,dark)]:
        p.line([(x,y+d),(x+w,y+d)],c,1)
    for j in range(70):
        u=rng.uniform(x+2,x+w-9)
        v=y+rng.choice([rng.uniform(.8,3.3),h-rng.uniform(1,4)])
        p.line([(u,v),(u+rng.uniform(.48,7),v+.29)],rng.choice([dark,med,light,'bb824e','80563a']),rng.uniform(.4,1.57))

@lru_cache(None)
def workshop():
    p=Paint(512,512,ss=3,bg='f2dfb7')
    rng=random.Random(57)
    lime(p,(0,0,256,298),rng,65,('d7bf98','fae5c3'),'83694f')
    lime(p,(256,0,256,298),rng,87,('b69364','d9c19a'),'584e43')
    # Wainscoting with deep joints and a fine bead. Keep a square of clean white.
    p.fill((0,299,257,322),'ffffff')
    for i in range(16):
        x=i*16
        c=tint('405a50',rng.uniform(.89,1.06))
        p.grad((x,324,x+16,434),c,tint(c,.697))
        p.line([(x+1,324),(x+1,434)],'57766a',1.19)
        p.line([(x+14,324),(x+14,434)],'1a3533',1.22)
        p.line([(x+12,324),(x+12,434)],'52695c',1.12)
        for j in range(16):
            u=x+rng.uniform(3,14)
            v=rng.uniform(327,432)
            p.line([(u,v),(u+rng.uniform(-.3,.3),max(325,v-rng.uniform(2,67)))],tint(c,rng.uniform(.63,1.03)),rng.uniform(.25,.74))
    p.fill((0,436,256,512),'fffffe')
    enamel_strip(p,0,437,255,32,'23302e','3c554a','8f9870',rng)
    enamel_strip(p,0,471,255,39,'152932','245150','629385',rng)
    enamel_strip(p,257,298,253,31,'503333','965c3b','c99c64',rng)
    inset(p,(258,332,253,176),'2e5e57','b79b5d',0)
    # Relocate the flat colour swatch away from all mapped faces.
    p.fill((0,0,12,12),'ffffff')
    return p

white='ffffff'
def mould(m,at,size,tone='green',skip='',side=None,shade=1,**kw):
    x,y,w,h={'green':(3,473,248,35),'wood':(260,300,248,26),'moss':(2,439,249,27)}[tone]
    uvs={};tones={}
    for k,a,b in [('X',2,1),('x',2,1),('Y',0,2),('y',0,2),('Z',0,1),('z',0,1)]:
        if k in skip or (side and k not in side):continue
        pts=uvbox(x,y,min(w,max(19,h*max(size[a],size[b])/min(size[a],size[b]))),h)
        if size[a]<size[b]:pts=pts[1:]+pts[:1]
        uvs[k]=pts
        tones[k]=tint(white,shade)
    m.box(at,size,walnut if tone=='wood' else bottle,tones=tones,uvs=uvs,skip=skip,**kw)

def structure(m,cut=None,top=2.8):
    # Local room is +Z. The wall mass occupies -18 cm to zero.
    if cut:width,sill,head=cut
    else:width,sill,head=0,0,top
    def piece(a,b,y,h,skip):
        c=(a+b)*.5
        d=(h+y)*.5
        uv=uvbox(16+118*(a+1),3+(top-h)/top*290,(b-a)*118,(h-y)/top*290)
        back=uvbox(258+(1-b)*126,3+(top-h)/top*290,(b-a)*126,(h-y)/top*290)
        m.box((c,d,-.09),(b-a,h-y,.18),'a68966',uvs={'Z':uv,'z':back},tones={'Z':white,'z':white},skip=skip)
    if width:
        piece(-1,-width/2,0,top,'')
        piece(width/2,1,0,top,'')
        if sill>0:piece(-width/2,width/2,0,sill,'Xx')
        piece(-width/2,width/2,head,top,'Xx')
    else:piece(-1,1,0,top,'')
    def rail(a,b):
        x=(a+b)*.5;w=b-a
        m.box((x,.47375,.0085),(w,.6835,.017),spruce,uvs={'Z':uvbox((a+1)*128,326,w*128,106)},tones={'Z':white},skip='zyY')
        mould(m,(x,.066,.0205),(w,.132,.041),'moss',skip='z')
        mould(m,(x,.846,.0325),(w,.061,.065),'moss',skip='z')
        mould(m,(x,.793,.03),(w,.024,.026),'wood',skip='z')
    if width and sill==0:
        rail(-1,-width/2)
        rail(width/2,1)
    else:rail(-1,1)
    mould(m,(0,top-.026,.0375),(2,.052,.075),'wood',skip='z')
    mould(m,(0,top-.084,.0165),(2,.064,.033),'moss',skip='z')
