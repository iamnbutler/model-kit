"""Small transfer prints for the pottery. All marks are drawn here."""
from mesh import *
from colors import *
from botany import blade
import random
wash='8496bf'
soft='4d69a1'
inkblue='183876'
darkblue='192d5d'
milk='fff9e9'
linegold='bd8435'

def swallow(p,x,y,size=1,angle=0,mirror=1):
    a=radians(angle)
    def pt(u,v):
        return (x+size*(mirror*u*cos(a)-v*sin(a)),y+size*(mirror*u*sin(a)+v*cos(a)))
    def shape(c,*q):p.poly([pt(*v) for v in q],c)
    # Long forked tail, short bill and swept, tapering wings.
    shape(soft,(-1,-3),(4,-14),(12,-22),(28,-28),(18,-20),(13,-12),(9,-1))
    shape(inkblue,(-15,0),(-11,-4),(-7,-5),(0,-4),(6,-3),(14,0),(33,-7),
          (20,1),(31,10),(11,4),(2,5),(-6,4),(-12,2),(-19,1))
    shape(darkblue,(-6,-2),(-4,-10),(6,-26),(19,-35),(13,-24),(10,-14),(6,-6),(3,-2))
    shape(soft,(-2,-7),(1,-14),(13,-27),(8,-16),(5,-10))
    shape(inkblue,(-6,1),(-2,12),(10,22),(26,27),(16,18),(7,5),(5,2))
    shape(wash,(-6,3),(-3,11),(6,19),(18,23),(8,16),(2,8))
    shape(milk,(-10,1),(-5,2),(-2,6),(8,11),(1,4))
    shape(milk,(-6,-2),(2,-6),(8,-13),(5,-8))
    shape(soft,(3,1),(8,3),(18,2),(10,0))
    shape(darkblue,(-13,0),(-22,1),(-15,2))
    p.oval((*pt(-11.6,-2),*pt(-9.6,.4)),milk) if mirror==1 and abs(angle)<10 else p.line([pt(-11,-1.2),pt(-10,-1)],milk,1.26*size)

def twig(p,x,y,length,angle,k=1):
    a=radians(angle)
    d=V(cos(a),sin(a))
    v=V(-sin(a),cos(a))
    def f(t):return (x,y)+length*(d*t+.088*k*v*sin(t*4))
    p.line([f(t) for t in np.linspace(0,1,13)],inkblue,max(.58,.026*length))
    for j,t in enumerate(np.linspace(.148,.78,6)):
        s=-1 if j%2 else 1
        r=(1-t*.28)*length
        blade(p,f(t),f(t)+r*(s*v*.224+d*.18),.067*r,[inkblue,soft,inkblue,wash,blue,soft][j],vein=wash)
        if j in [2,5]:
            a,b=f(t)+r*(s*v*.09+d*.247)
            p.oval((a-1.45,b-1.45,a+1.45,b+1.45),soft)
    blade(p,f(.87),f(1)+d*.111*length,.049*length,inkblue)

def rosette(p,x,y,r):
    for i in range(7):
        a=tau*i/7
        u=V(cos(a),sin(a))
        blade(p,(x,y),(x,y)+r*u,r*.23,soft if i%2 else blue)
    p.oval((x-r*.21,y-r*.21,x+r*.21,y+r*.21),linegold)

def band(p,x,y,w):
    for j in range(2):
        p.line([(x,y+j*6),(x+w,y+j*6)],soft if j==0 else inkblue,1.06)
    for i in range(26):
        t=i*w/26
        p.poly([(x+t,y+3),(x+t+w/52,y+.9),(x+t+w/26,y+3),(x+t+w/52,y+5.1)],inkblue if i%2 else soft)

@lru_cache(None)
def pottery():
    p=Paint(512,256,ss=4,bg=milk)
    p.fill((0,0,14,14),'ffffff')
    # Two flying birds framed with willow and lemon leaves.
    for x,mirror in [(64,-1),(192,1)]:
        swallow(p,x-2,65,.84,-9*mirror,mirror)
        twig(p,x-19,100,48,-116)
        twig(p,x+13,101,46,-46,-1)
        twig(p,x+9,95,29,145)
        rosette(p,x-30,43,8)
        rosette(p,x+36,48,6)
        p.oval((x-3,98,x+2,103),linegold)
    for x in range(10,256,16):
        p.oval((x,111,x+2.4,113.4),blue)
    for x in [7,123,246]:
        twig(p,x,45,41,80)
    p.line([(1,21),(254,21)],soft,1.3)
    p.line([(1,24),(254,24)],linegold,.87)
    band(p,1,116,252)
    # A second, continuous floral repeat. The bud jar uses this side.
    for i in range(8):
        x=i*31+16
        rosette(p,x,156+14*(i%2),8 if i%2 else 10)
        twig(p,x+4,213,33,-114 if i%2 else -73,1 if i%2 else -1)
    band(p,1,222,252)
    band(p,1,137,252)
    p.line([(1,236),(254,236)],linegold,2)
    p.line([(1,245),(254,245)],blue,4)
    # Saucer roundel and repeating rim. Centre under the cup's foot.
    for r,c,w in [(122,linegold,2),(117,inkblue,1.25),(90,soft,1.0),(84,wash,.82),(51,blue,.86),(48,soft,.84)]:
        p.line([(384+r*cos(t),128+r*sin(t)) for t in np.linspace(0,tau,129)],c,w)
    for j in range(14):
        t=j*tau/14
        x,y=384+101*cos(t),128+101*sin(t)
        rosette(p,x,y,9)
        for s in [-1,1]:
            d=V(-sin(t),cos(t))
            n=V(cos(t),sin(t))
            blade(p,(x,y)+s*8*d,(x,y)+s*20*d+n*7,3.8,inkblue,vein=wash)
            blade(p,(x,y)+s*6*d,(x,y)+s*19*d-n*7,3.4,soft)
    swallow(p,380,128,1.08,-19)
    twig(p,395,164,34,-173,-1)
    return p

@lru_cache(None)
def crossing():
    # A miniature willow, three arch bridge and rooftops in the same glaze family.
    p=Paint(256,256,ss=4,bg=milk)
    p.fill((0,0,14,14),'ffffff')
    for r,c,w in [(124,linegold,2.4),(119,blue,1.36),(95,wash,1.4),(92,soft,.68),(83,inkblue,1)]:
        p.line([(128+r*cos(t),128+r*sin(t)) for t in np.linspace(0,tau,161)],c,w)
    for j in range(16):
        t=tau*j/16
        x,y=128+106*cos(t),128+106*sin(t)
        rosette(p,x,y,8)
        d=V(-sin(t),cos(t));n=V(cos(t),sin(t))
        for i in range(3):
            blade(p,(x,y)+d*(7+i*8),(x,y)+d*(14.5+i*8)+n*(6 if i%2==0 else -6),2.82,soft if i%2 else blue)
    rng=random.Random(167)
    for j in range(2):
        low=131+j*7
        p.poly([(65,low),(83,86+j*17),(102,95),(121,82+j*24),(165,116),(185,103),(198,low)],blend(milk,wash,.23+j*.24))
    p.grad((59,137,196,167),'9faac8',milk)
    for j in range(67):
        x=rng.uniform(66,185);y=rng.uniform(139,172)
        p.line([(x,y),(x+rng.uniform(2,13),y)],rng.choice([milk,soft,wash]),.9)
    for j,(x,y) in enumerate([(118,111),(139,100),(161,115),(184,109)]):
        p.fill((x-8,y-6,x+8,129),milk)
        p.fill((x-8,y-6,x-3,129),wash)
        p.poly([(x-11,y-6),(x-5,y-15),(x+8,y-15),(x+11,y-6)],inkblue)
        if j==1:
            p.fill((x+1,y-20,x+6,y-11),soft)
            p.poly([(x,y-20),(x+5,y-42),(x+8,y-20)],inkblue)
        for i in (0,5):
            p.fill((x+i,y-3,x+i+2,y+2),blue)
    p.poly([(72,148),(73,126),(127,116),(193,123),(197,140),(176,139),(120,143)],inkblue)
    p.line([(72,126),(127,116),(193,123)],soft,2.7)
    p.line([(72,129),(127,119),(193,126)],milk,1)
    for x in [100,135,168]:
        y=126+abs(135-x)*.133
        p.oval((x-13,y,x+13,y+33),milk)
        p.oval((x-10,y+1,x+12,y+29),wash)
        p.oval((x-7,y+2,x+12,y+31),'c6cadb')
        p.line([(x-11,145),(x+17,145)],soft,1.2)
    p.poly([(53,146),(74,131),(110,149),(93,156),(80,159),(58,155)],soft)
    p.line([(76,144),(70,118),(82,89),(78,74)],inkblue,7)
    p.line([(67,149),(73,121),(91,82),(102,81)],blue,3.1)
    for j in range(26):
        x=rng.randint(59,112)
        y=73+(x-89)**2*.024+rng.randint(0,10)
        p.line([(85,101),(x,y),(x+2,y+19)],soft,1.1)
        for k in range(rng.randint(7,15)):
            blade(p,(x,y+2*k),(x+(2 if k%2 else -2.4),y+2*k+6.8),1.34,rng.choice([inkblue,blue,soft]))
    for x,y in [(149,63),(172,81),(114,76)]:
        swallow(p,x,y,.24,-18)
    for j in range(6):
        twig(p,104+j*7,194,27,-149+j*22,-1)
    return p
