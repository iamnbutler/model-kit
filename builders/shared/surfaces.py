"""Small painted surfaces for interiors. Everything here is drawn at build time."""
from mesh import *
from colors import *
from joinery import grain
import random

def board(p,rect,c,rng,knots=1,ends=False,nails=()):
    a,b,w,h=rect
    p.grad((a,b,a+w,b+h),tint(c,1.055),tint(c,.92))
    centres=[]
    for i in range(knots):
        x=rng.uniform(a+.11*w,a+.89*w)
        y=rng.uniform(b+.29*h,b+.71*h)
        r=rng.uniform(.041,.115)*h
        centres.append((x,y,r))
    for i in range(int(h*1.17)):
        x0=rng.uniform(-.75*w,w*.97)
        x1=min(w-.5,x0+rng.uniform(.24,1.25)*w)
        y0=rng.uniform(b+1,b+h-.9)
        t=rng.uniform(0,tau)
        ps=[]
        for u in np.arange(max(.2,x0),x1+1,3):
            x=a+min(u,x1)
            y=y0+sin(t+x*.022)*.41+sin(t*3+x*.065)*.587
            for px,py,r in centres:
                y+=.77*(y0-py)*max(0,1-abs(y0-py)/(.32*h))*max(0,1-abs(x-px)/(r*9))
            ps.append((x,y))
        if len(ps)>=2:p.line(ps,tint(c,rng.uniform(.86,1.126)),rng.uniform(.3,1.1))
    for x,y,r in centres:
        for j,k,l in [(1.89,2.38,.94),(1.54,2.3,1.056),(1.09,2.2,.91),(.7,2.1,.8),(.4,1.6,.74)]:
            p.oval((x-r*j*k,y-r*j,x+r*j*k,y+r*j),tint(c,l))
        p.line([(x-3*r,y-.8),(x+r,y-.1),(x+4*r,y+.9)],tint(c,.83),.52)
    p.line([(a,b+.7),(a+w,b+.7)],tint(c,1.18),1)
    p.line([(a,b+h-1.1),(a+w,b+h-1.1)],tint(c,.84),.68)
    p.line([(a,b+h),(a+w,b+h)],tint(c,.42),1.2)
    if ends:
        for x in [a,a+w]:
            p.line([(x,b),(x,b+h)],tint(c,.43),1.23)
        for i in range(3):
            x=a+rng.uniform(0,3)
            y=b+rng.uniform(h*.1,h*.9)
            p.line([(x,y),(x+rng.uniform(4,16),y+rng.uniform(-.8,.8))],tint(c,.75),.56)
    for x in nails:
        for y in (b+.22*h,b+.78*h):
            q=x+rng.uniform(-.5,.5)
            p.oval((q-1.42,y-1.48,q+1.42,y+1),tint(c,.7))
            p.oval((q-1,y-.82,q+1,y+1.23),'4a3940')
            p.line([(q-.67,y+.78),(q+.3,y+.84)],'cd8f4d',.54)

def stain(p,rng,x,y,r,c):
    # Broken, doubled tide marks left by the foot of a wet pot.
    for z in range(3):
        q=r+rng.uniform(-1,.9)
        i=rng.random()*3
        while i<tau+.4:
            d=i+rng.uniform(.4,2.9)
            pts=[(x+q*cos(a),y+q*sin(a)) for a in np.arange(i,d,.145)]
            p.line(pts,tint(c,rng.uniform(.9,1.12)),rng.uniform(.35,1.16))
            i=d+rng.uniform(.026,2.04)
    for i in range(21):
        a=rng.uniform(0,tau)
        b=r*rng.uniform(.66,1.36)
        u,v=x+b*cos(a),y+b*sin(a)
        q=rng.uniform(.25,1.55)
        p.oval((u-q,v-.73*q,u+q,v+.93*q),tint(c,rng.uniform(.86,1.15)))

def inset(p,rect,c,edge=gold,style=0):
    # Rails, bevels, shadow and a fine fillet.
    x,y,w,h=rect
    p.fill((x,y,x+w,y+h),c)
    for i,k in [(1,.85),(2,1.25),(4,1.035),(7,.61),(8,1.15),(10,.76),(12,.85),(15,1)]:
        p.fill((x+i,y+i,x+w-i,y+h-i),tint(c,k))
        if i in (2,7,12):
            p.line([(x+i,y+h-i),(x+w-i,y+h-i),(x+w-i,y+i)],tint(c,.72 if i!=12 else 1.21),.86)
    p.grad((x+15,y+15,x+w-15,y+h-15),tint(c,.828),tint(c,1.093))
    for a,b in [(-1,-1),(-1,1),(1,-1),(1,1)]:
        u=x+(w-1)/2+a*(w/2-5)
        v=y+(h-1)/2+b*(h/2-5)
        p.oval((u-1,v-1,u+1,v+1),edge)
    if style:
        line=[(x+5,y+5),(x+w-5,y+5),(x+w-5,y+h-5),(x+5,y+h-5),(x+5,y+5)]
        p.line(line,edge,.84)

def sheet(w=512,h=512):
    p=Paint(w,h)
    p.im.paste(grain().im)
    return p

def arc(m,pts,c,r=.004,n=5,**kw):
    m.pipe(pts,r,c,n,smooth=True,caps=False,**kw)

@lru_cache(None)
def shop_top():
    p=sheet()
    rng=random.Random(235)
    p.fill((0,256,512,512),'61352b')
    # The working ledge receives the afternoon light, with a stained patch on one end.
    for j,c in enumerate(['ac6944','be794a','b87446','c48651','c68e57','ae7245']):
        board(p,(1,258+j*34,509,34),c,rng,rng.randrange(2),nails=[48,463])
    for i in range(145):
        x=rng.uniform(37,485)
        y=rng.uniform(301,416)
        a=rng.uniform(-1,1)
        l=rng.random()**3*34+3
        p.line([(x,y),(x+l*cos(a),y+l*sin(a))],tint(rng.choice(['d29867','dca26a','84583b','eaaf70']),rng.uniform(.84,1.07)),rng.uniform(.35,1.05))
    for x,y,r,c in [(61,296,21,'d6a875'),(105,328,16,'bb8559'),(147,311,23,'d1a16a'),(363,398,24,'bf8953'),
                    (432,367,37,'e1ae73'),(472,298,22,'ce9156'),(72,411,21,'c27e4c')]:
        stain(p,rng,x,y,r,c)
    board(p,(2,465,508,44),'a0653d',rng,2)
    # A few dark pinholes and pegs break up the board ends.
    for x in (18,57,174,334,453,491):
        p.oval((x-4,483,x+4,491),walnut)
        p.oval((x-3.3,484,x+3.3,490),plank)
    inset(p,(260,0,250,63),'225155',straw,1)
    inset(p,(260,65,250,67),'7b422c',plank)
    inset(p,(260,135,250,119),'244a4b',plank,1)
    return p
