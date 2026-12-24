"""Single timber and enamel trim sheet. Vertex colours supply the wood stain.
Metric dimensions, 256px square. The register marks and worn edges follow the
longest direction on each beam, never a world-space projection.
"""
from mesh import *
from colors import *
import random

@lru_cache(None)
def grain():
    p=Paint(256,256,ss=3)
    rng=random.Random(187)
    for i in range(6):
        h=i*29+1
        # uneven growth, a knot, the narrow light edge along a planed board
        knots=[(rng.uniform(33,224),h+rng.uniform(6,22),rng.uniform(2,3.1))]
        if i%2:knots=[]
        p.grad((15,h-1,256,h+28),'fff9eb','e4c8b9')
        for k in range(32):
            y=rng.uniform(h+1,h+26)
            x=rng.uniform(-110,232)
            col=rng.choice(['f5e2cd','fff6e3','cfb7a0','ffe8d8','f5d4b2','ead8be'])
            pts=[]
            for u in np.arange(x,min(255,x+rng.uniform(37,290)),4):
                if u<15:continue
                off=sum((y-b)*max(0,1-abs(u-a)/19)*max(0,(10-abs(y-b))/9) for a,b,r in knots)
                yy=y+off+sin(u/24+k)*.44+sin(u/16+k)*.35
                pts.append((u,yy))
            if len(pts)>1:p.line(pts,col,rng.uniform(.2,1.2))
        for x,y,r in knots:
            for j,c in [(1.47,'c6ab8e'),(1.22,'f9e1c7'),(.82,'b39a83'),(.51,'d1b297')]:
                p.oval((x-2.4*r*j,y-r*j,x+2.4*r*j,y+r*j),c)
        p.line([(15,h+1),(255,h+1)],'fffdf3',1.8)
        p.line([(15,h+25.5),(255,h+25.5)],'cdb29a',1)
    # One strip of chipped, painted trim and a pencil line.
    p.grad((12,175,256,212),'366663','18333e')
    for i in range(83):
        y=rng.choice([178,209])+rng.uniform(-2,2)
        x=rng.uniform(12,252)
        p.line([(x,y),(x+rng.uniform(.3,8),y+.35)],rng.choice([bark,cedar,verdigris,slate]),rng.uniform(.5,1.5))
    for y in [181,205]:
        p.line([(12,y),(255,y)],'dfa756',1.1)
    for x in [21,247]:
        p.oval((x-3.6,189,x+3.6,196),'1a3039')
        p.oval((x-2.9,189,x+2.9,195),gold)
        p.line([(x-1.5,193),(x+1.5,191)],bronze,1)
    # The second strip is suitable for the outside edge of a slip tray.
    p.grad((12,214,256,256),'cba175','764844')
    for i in range(180):
        x=rng.uniform(13,255)
        y=rng.uniform(218,251)
        r=rng.uniform(.4,1.6)
        p.oval((x-r,y-r,x+r,y+r),rng.choice(['dfb789','99734f','daac83','af7b5d']))
    for i in range(46):
        x=rng.uniform(13,255)
        r=rng.uniform(.6,3)
        p.line([(x,215),(x-.2,217+r*rng.uniform(1,4))],'edce9d',r)
        p.oval((x-r,212,x+r,219+r),'edce9d')
    p.line([(12,215),(255,215)],'edce9d',4)
    return p

def timber(m,at,size,c,strip=0,*,R=None,skip='',trim='',reverse='',sample=1,shade=True):
    uv={}
    tones={}
    for k,ax,u,v in [('X',0,2,1),('x',0,2,1),('Y',1,0,2),('y',1,0,2),('Z',2,0,1),('z',2,0,1)]:
        if k in skip:continue
        cols,rows=max(size[u],size[v]),min(size[u],size[v])
        if k in trim:
            pts=uvbox(15,178,238,31)
            tones[k]='ffffff'
        else:
            # Temper the sRGB stain when multiplying with the grain sheet.
            tones[k]=tint(c,1.09 if shade else 1)
            length=max(22,min(236,27*(cols/rows)**.84))*sample
            g=(strip+(1 if k.islower() else 0))%6
            x=17+((37*(strip+ax*3))%89)/89*(236-length)
            pts=uvbox(x,2+29*g,length,24)
        if size[v]>size[u]:pts=pts[1:]+pts[:1]
        if k in reverse:pts=pts[2:]+pts[:2]
        uv[k]=pts
    m.box(at,size,c,R=R,uvs=uv,tones=tones,skip=skip)

def strut(m,a,b,w,h,c,strip=0,ref=None,**kw):
    v=np.subtract(b,a)
    timber(m,mix(a,b,.5),(w,h,np.linalg.norm(v)),c,strip,R=basis(v,ref),**kw)
