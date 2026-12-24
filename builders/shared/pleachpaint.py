"""A clipped lime's leaves, twigs, bark and seed bracts. Original
pigments and outlines. One opaque colour atlas for all the stems and
foliage. No dependence on the view or on a sprite facing the camera.
All atlas coordinates are given before the room-scale reduction."""
from functools import lru_cache
from dataclasses import dataclass
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from math import sin,cos,tau,pi
import numpy as np
S=3
CROWN=(9,9,376,404)
BARK=(405,10,96,491)
GREEN=(10,432,83,72)
GOLD=(104,432,83,72)
SEED=(198,432,83,72)
WHITE=(331,471)
def rgb(c):return np.array(list(bytes.fromhex(c)) if isinstance(c,str)else c,float)
def dye(c):return tuple(np.clip(np.rint(c),0,255).astype(int).tolist())
def colour(a,b,t):return (1.-t)*rgb(a)+t*rgb(b)
def grain(r,w,h,period,offset):
    g=gaussian_filter(r.standard_normal((h,w)),period,mode='wrap')
    return g/np.std(g)*offset
def leaf_shape():
    # Heart-shaped, with one lobe a little higher than the other and
    # a long pointed tip. The coordinates refer to the midrib.
    return np.array([(0.,.0),(-.23,-.046),(-.354,.072),(-.39,.245),
        (-.36,.39),(-.393,.421),(-.312,.498),(-.332,.56),(-.241,.61),(-.253,.666),
        (-.156,.703),(-.18,.75),(-.067,.825),(.0,1.04),
        (.075,.798),(.177,.732),(.152,.709),(.287,.618),(.254,.587),
        (.345,.495),(.322,.462),(.396,.343),(.37,.311),
        (.386,.133),(.32,.005),(.153,-.096)])
@lru_cache(None)
def plate():
    q=leaf_shape()
    # Cache each separate paint pass so a softly scaled atlas still
    # shows the curve of the midrib and the change of tone at its edge.
    return [q,q[13:],np.array([(0.,.0),(-.023,.398),(.018,.692),(.0,.978)])]
def draw_leaf(d,root,U,V,col,depth=1.,veins=False):
    leaf,lit,mid=plate()
    A=np.array([U,V])
    def points(p):return [tuple(q) for q in np.rint(p@A+root).astype(int)]
    tone=rgb(col)*depth
    d.polygon(points(leaf),fill=dye(tone*.884))
    d.polygon(points(np.vstack([(0.,0.),lit])),fill=dye(tone*1.067))
    width=np.linalg.norm(V)
    if width>=18:
        d.line(points(mid),fill=dye(tone*1.137+rgb('100b02')),width=max(1,int(width*.033)))
    if veins:
        for s in (-1,1):
            for t in (.031,.214,.356,.5,.635):
                x=s*(.765-t*.784)*.421
                d.line(points(np.array([(0.,t),(x*.681,t+.114),(x,t+.216)])),fill=dye(tone*1.122),width=max(1,int(width*.011)))
def bract(d,p,a,w,light,detail=False):
    u=np.array([cos(a),sin(a)])*w
    v=np.array([-sin(a),cos(a)])*w
    def line(x0,y0,x1,y1,h,col):
        d.line([tuple(p+u*x0+v*y0),tuple(p+u*x1+v*y1)],dye(col),max(1,round(h*w)))
    pale=colour('c99042','dfd36c',light)
    leaf=p+np.array([[.0,.0],[.16,-.082],[.82,-.171],[1.04,-.068],[.91,.047],[.346,.03]])@np.stack([u,v])
    d.polygon(list(map(tuple,leaf)),dye(pale))
    line(.0,.0,.816,-.082,.027,pale*1.21)
    line(.276,.0,.38,.523,.032,pale*.772)
    for x,z in [(.182,.657),(.498,.694),(.367,.81)]:
        line(.38,.523,x,z,.022,pale*.779)
        c=p+u*x+v*z
        size=.082*w
        d.ellipse([*(c-size),*(c+size)],dye(pale*.827))
        if detail:
            d.ellipse([*(c-size*.769),*(c+size*.172)],dye(pale*1.196))
def mass():
    w,h=CROWN[2:]
    rng=np.random.default_rng(483172)
    base=grain(rng,w,h,13.,.095)+grain(rng,w,h,4.7,.068)+grain(rng,w,h,1.2,.046)
    body=rgb('555f30')*(1.+base[...,None])
    img=Image.fromarray(np.uint8(np.clip(body,0,255))).resize((w*S,h*S),Image.Resampling.BICUBIC)
    ink=ImageDraw.Draw(img)
    # Leaf sprays run out from a thin twig. Earlier layers use cool
    # greens and close value steps. Pale new growth sits on top.
    for layer,count in enumerate([517,383,256,121]):
        def random(lo,hi):return rng.uniform(lo,hi)
        for i in range(count):
            x=random(.0,w);y=random(.0,h)
            a=random(-1.39,1.33)+(.84 if layer==1 else .0)
            if rng.random()<.147:a+=pi
            span=random(11.,23.)*(1.19-.072*layer)
            scale=random(.632,1.355)
            branch=span*np.array([sin(a),cos(a)])
            start=np.array([x,y])
            key=base[round(y)%h,round(x)%w]
            depth=random(.891,1.06)+max(-.213,min(.182,key))*.578
            palette=[('2d492c','6a7137'),('40592c','89913e'),('4a662f','99a343'),('64772d','bca74a')][layer]
            tone=colour(*palette,rng.random())*depth
            group=[]
            for k in range(6):
                sign=(-1)**k
                s=.12+.145*k
                b=a+sign*random(.431,1.277)*(1.311-s*.677)
                U,V=np.array([cos(b),-sin(b)]),np.array([sin(b),cos(b)])
                reach=random(5.71,10.39)*scale*(1.103-.023*k)
                group.append((start+branch*s,U*reach*random(.81,1.17),V*reach,
                        tone*random(.842,1.167)+(k/5.)*np.array([5,5,0])))
            metal=layer>1 and rng.random()<.154
            # Stamp the same spray across the vertical seam of the crown.
            copies=[.0]
            if x<49.:copies.append(w)
            if x>w-49.:copies.append(-w)
            # One tint for the entire spray, including its seam copy.
            sun=rng.random()if metal else .0
            for dx in copies:
                translate=np.array([dx,0.])
                ink.line([tuple((start+translate)*S),tuple((start+translate+branch)*S)],dye(tone*.727+rgb('110601')),width=2)
                for origin,u,v,c in group:
                    draw_leaf(ink,(origin+translate)*S,u*S,v*S,c)
                if metal:bract(ink,(start+translate+.791*branch)*S,a*.872,10.*S,sun)
    return img.resize((w,h),Image.Resampling.LANCZOS)
def bark():
    w,h=BARK[2:]
    rng=np.random.default_rng(1931)
    y,x=np.mgrid[0:h,0:w]
    g=grain(rng,w,h,(37.,6.1),.104)+grain(rng,w,h,(8.7,1.37),.057)+grain(rng,w,h,(1.7,.37),.036)
    a=(x*10./w+.31*np.sin(tau*y/137.)+.46*np.cos(tau*x/w+y*.0174)+.481*g)*tau
    d=g+.067*np.sin(a)-.155*np.maximum(.0,np.cos(a+.37*np.sin(a*3.)))**11
    q=np.clip(rgb('776049')*(1.+d[...,None]),0,255)
    img=Image.fromarray(np.uint8(q)).resize((S*w,S*h),Image.Resampling.BICUBIC)
    ink=ImageDraw.Draw(img)
    for i in range(226):
        x=rng.uniform(-4.,w);y=rng.uniform(-12.,h)
        n=rng.integers(4,17)
        path=np.cumsum(rng.normal((.0,1.54),(.559,.414),size=(n,2)),0)
        path+=np.array([x,y])
        width=rng.uniform(.33,1.218)
        dark=colour('4c4035','71563d',rng.random())
        ink.line(list(map(tuple,(path+[.74,.0])*S)),dye(dark*1.673),max(1,int(width*S)))
        ink.line(list(map(tuple,path*S)),dye(dark*.916),max(1,int(width*S)))
    for i in range(49):
        x=rng.uniform(4.,w-5.);y=rng.uniform(.0,h)
        col=colour('696553','938255',rng.random())
        for j in range(7):
            x+=rng.normal()*.622;y+=rng.normal()*1.243
            a=rng.uniform(.32,2.54)
            ink.ellipse([(x-a)*S,(y-a)*S,(x+a)*S,(y+a)*S],dye(col*rng.uniform(.93,1.159)))
    return img.resize((w,h),Image.Resampling.LANCZOS)
def panel(base,box,img,border=7,loop=False):
    x,y,w,h=box
    q=np.pad(np.asarray(img),((0,0),(border,border),(0,0)),mode='wrap'if loop else'edge')
    base.paste(Image.fromarray(np.pad(q,((border,border),(0,0),(0,0)),mode='edge')),(x-border,y-border))
@lru_cache(None)
def summer():
    plate=Image.new('RGB',(512,512),'#ffffff')
    panel(plate,CROWN,mass(),8,True)
    panel(plate,BARK,bark())
    for box,index in [(GREEN,0),(GOLD,1),(SEED,2)]:
        x,y,w,h=box
        col=['8f9f46','b2ac46','858341'][index]
        q=Image.new('RGB',(w*S,h*S),dye(rgb(col)*.776))
        pen=ImageDraw.Draw(q)
        if index<2:
            draw_leaf(pen,np.array([w*.494*S,8.*S]),np.array([w*S*1.378,0.]),np.array([.0,h*S*.871]),col,veins=True)
        else:bract(pen,np.array([.064*w*S,.194*h*S]),.036,w*S*.83,np.random.default_rng(1935).random(),True)
        panel(plate,box,q.resize((w,h),Image.Resampling.LANCZOS),4)
    return plate
@dataclass(frozen=True)
class Paint:
    level:int
    def image(self):
        img=summer()
        if self.level:
            return img.resize((256,256),Image.Resampling.LANCZOS).quantize(144,dither=Image.Dither.NONE)
        return img.quantize(246,dither=Image.Dither.NONE)
def st(box,u,v):
    x,y,w,h=box
    return (x+w*u,y+h*v)
