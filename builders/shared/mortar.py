"""Paint the coursing once. Use parts of the same sheet on trims and reveals.
One 512² colour sheet for solid masonry, tiled plaster and cut dressed stone.
"""
from mesh import *
from colors import *
from plaster import field
import random
from scipy.ndimage import gaussian_filter

white='ffffff'
def grit(p,box,stone,seed=551,k=.09):
    x,y,w,h=box
    rng=np.random.default_rng(seed)
    t=field(h,w,rng)
    g=field(h,w,rng)
    a=np.clip((1+.307*t),0,1)[:,:,None]
    c=(rgb(stone[0])+a*(rgb(stone[1])-rgb(stone[0])))
    c+=rng.normal(0,k*32,(h,w,1))+g[:,:,None]*k*81
    s=p.scale
    im=Image.fromarray(np.rint(c).clip(0,255).astype('uint8'))
    p.im.paste(im.resize((w*s,h*s),Image.Resampling.BILINEAR),(x*s,y*s))

def coursework(w,h,length,rows,palette,mortar,seed,bond=False,wide=False):
    rng=random.Random(seed)
    r=rng.uniform
    # Draw over a surround, then copy matching edges to close the U seam.
    p=Paint(w*3,h+32,ss=3,bg=mortar)
    for row in range(rows):
        y=16+row*h/rows
        a=y+h/rows
        phase=-(row%2)*length*.5+(r(-.12,.12)*length if not bond else 0)
        n=round(w/length)
        if wide:n+=rng.randint(-2,1)
        widths=[r(.63,1.35) if wide else 1.0 for _ in range(n)]
        u=phase
        for i,l in enumerate(widths):
            le=w*l/sum(widths)
            end=u+le
            c=tint(rng.choice(palette),r(.9,1.06))
            top,bottom=y+r(.44,1),a-r(.41,1.1)
            x1,x2=u+r(.53,.94),end-r(.42,.92)
            if wide:
                pts=[(x1,top+r(.32,1.85)),(x1+r(.25,2.3),top),(x2-r(.92,1.62),top+r(-.38,.4)),
                    (x2,top+r(1,3)),(x2+r(-.2,.5),bottom-r(.5,2.3)),(x2-r(.9,1.4),bottom),
                    (x1+r(.4,2.7),bottom+r(-.25,.37)),(x1,bottom-r(.59,2.3))]
            else:
                pts=[(x1,top+.4),(x1+.4,top),(x2-.5,top),(x2,top+.6),(x2,bottom-.7),
                    (x2-.4,bottom),(x1+.7,bottom),(x1,bottom-.64)]
            bits=[]
            for _ in range(int(le*(bottom-top)*.028)):
                px=r(x1+.72,x2-1);py=r(top+.7,bottom-.7)
                bits.append((px,py, min(x2-px,r(.08,3.17)),r(.28,1.02),tint(c,r(.64,1.24))))
            for shift in (0,w,2*w):
                points=[(x+shift,y) for x,y in pts]
                p.poly(points,c)
                p.line(points[-2:]+points[:4],tint(c,r(1.084,1.187)),1.05)
                p.line(points[3:7],tint(c,.675 if wide else .762),r(.7,1.23))
                for px,py,span,h1,color in bits:p.oval((px+shift,py,px+shift+span,py+h1),color)
            u=end
    s=p.scale
    im=p.im.crop((w*s,16*s,2*w*s,(16+h)*s)).resize((w,h),Image.Resampling.LANCZOS)
    t=field(h,w,np.random.default_rng(seed))
    k=1+.048*t[:,:,None]
    return Image.fromarray(np.round(np.asarray(im)*k).clip(0,255).astype('uint8'))

def render(w,h,seed):
    rng=np.random.default_rng(seed)
    q=random.Random(seed)
    plaster=field(h,w,rng)
    t=field(h,w,rng)
    m=field(h,w,rng)
    z,x=np.mgrid[0:h,0:w]
    d=z/h
    fine=gaussian_filter(rng.normal(size=(h,w)),(6,.7),mode='wrap')
    # Deep weathering below eaves, frost and salt at foot, rust streaks.
    f=np.clip(plaster*.32+.6,0,1)[:,:,None]
    col=rgb('cfbca3')+(rgb('f6e3c7')-rgb('cfbca3'))*f
    col*=np.maximum(.53,1-(.204+t*.036+fine*.23)*(1-d)**8-(.143+t*.034)*d**5+.017*m)[:,:,None]
    stain=np.clip((1.5+t+fine*4)*(1-d)**4*.162,0,.53)
    col+=(rgb('806052')-col)*stain[:,:,None]
    peel=np.clip((m+.753*plaster-2.568+.81*d**6)*.88,0,1)
    col+=(rgb('a2836b')-col)*peel[:,:,None]
    p=Paint(w,h,ss=3)
    p.im.paste(Image.fromarray(np.rint(col).clip(0,255).astype('uint8')).resize((w*3,h*3),Image.Resampling.BILINEAR))
    for i in range(7):
        x=q.uniform(15,w-15)
        y=q.uniform(-2,4) if i<5 else h
        s=1 if i<5 else -1
        ps=[(x,y)]
        for j in range(q.randint(4,17)):
            x+=q.uniform(-3.51,4.36)
            y+=s*q.uniform(.6,5.86)
            ps.append((x,y))
        p.line(ps,'8a7064',.35)
        p.line([(x+.37,y) for x,y in ps],'fceacf',.25)
    return p.im.resize((w,h),Image.Resampling.LANCZOS)

def paste(p,image,x,y,pad=3):
    d=np.pad(np.array(image),[(pad,pad),(pad,pad),(0,0)],mode='edge')
    a,b=image.size
    s=p.scale
    p.im.paste(Image.fromarray(d).resize(((a+pad*2)*s,(b+pad*2)*s),Image.Resampling.BICUBIC),((x-pad)*s,(y-pad)*s))

@lru_cache(None)
def yardstone():
    p=Paint(512,512,ss=2)
    paste(p,render(240,236,241),14,14)
    paste(p,coursework(248,248,38,13,['ac9780','9e8671','b09981','c2ad90','a59078'],'776358',101,wide=True),260,4)
    paste(p,coursework(248,248,23,21,['9c4f3e','ae5a3f','b66644','8d493c','a94b36','9a584a'],'cfa987',83,bond=True),260,260)
    paste(p,coursework(248,132,43,6,['9b8267','927862','97745d','ac8969','9d816d'],'5b4d42',79,wide=True),4,260)
    grit(p,(1,396,253,116),('9a8370','c6aa8a'))
    return p
def stone(m,at,size,c='ffffff',style='cut',skip='',rng=None,**kw):
    x,y,w,h={'cut':(5,400,244,108),'block':(5,260,245,132),'sandstone':(260,4,248,248),
              'brick':(260,260,248,248),'render':(14,14,240,236)}[style]
    uvs={}
    for k,u,v in [('Z',0,1),('z',0,1),('X',2,1),('x',2,1),('Y',0,2),('y',0,2)]:
        if k in skip:continue
        # Keep a common texel scale on the returns of projecting bands.
        rw,rh=min(w,size[u]*90),min(h,size[v]*90)
        ux=x+(rng.random() if rng else .5)*(w-rw)
        uy=y+(rng.random() if rng else .5)*(h-rh)
        uvs[k]=uvbox(ux,uy,rw,rh)
    m.box(at,size,c,skip=skip,uvs=uvs,**kw)

# Atlas coordinates for wall surfaces. U repeats around corners in world units.
def facade(m,origin,right,w,h,tone=white,style='render',splits=None,flip=False):
    x,y,a,b={'render':(14,14,240,236),'sandstone':(260,4,248,248),'brick':(260,260,248,248),
             'block':(4,260,248,132),'cut':(5,400,244,108)}[style]
    k=splits or max(1,round(w/(2.41 if style=='block' else 2.97)))
    for i in range(k):
        p=origin+right*(i*w/k)
        r=right*(w/k);q=Y*h
        uv=uvbox(x,y,a,b if style not in ('block','cut') else min(b,96*h))
        if flip:uv=[uv[1],uv[0],uv[3],uv[2]]
        m.face([p,p+r,p+r+q,p+q],tone,np.cross(right,Y),uv=uv)
