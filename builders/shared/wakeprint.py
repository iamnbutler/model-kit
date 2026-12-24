"""A cream dial in millimetres. Numerals drawn for this dial, with
heavier downstrokes and round terminals. The minute dots and the
seconds scale have their own pitches. No type or image files.
"""
import math
from math import pi,sin,cos,tau,radians
from PIL import Image,ImageDraw
import numpy as np
from functools import lru_cache
from mesh import V,hexrgb
NAME='lb-enamel-alarm'
SEA='153a39'
BLACK='22202c'
COPPER='a5592c'
BRICK='ac3623'
PAPER='f5e6bf'
MIST='e9d8ad'
CREAM='fff4d8'
WIDTH=46.0
# Unit dial coordinates, zero at twelve o'clock.
def point(deg,r):
    return V(sin(radians(deg)),-cos(radians(deg)))*r
def shade(color):
    return tuple(map(int,hexrgb(color)))
# Large central field. A small white area above the cylinder carries
# a handful of different roughness levels in the metal map.
SIZE=[512,192,64]
R=.426
Y=.544
@lru_cache(None)
def metal(l):
    n=[128,64,32][l]
    im=Image.new('RGB',(n,n),(255,175,0))
    d=ImageDraw.Draw(im)
    for i,(rough,metallic)in enumerate([(79,218),(95,8),(113,68),(165,1)]):
        d.rectangle((n*i//4,0,n*(i+1)//4-1,n*3//32-1),(255,rough,metallic))
    return im
def glaze(kind):
    return (0.125+.25*kind,.046875)
def printed(uv):return (np.array(uv)*V(1.,-1.)*(R/WIDTH)+V(.5,Y))
class Dial:
    def __init__(self,size):
        self.size=size
        self.ss=5 if size>=512 else 7
        n=size*self.ss
        self.mid=V(.5*n,Y*n)
        self.res=R*n/WIDTH
        self.im=Image.new('RGB',(n,n),'white')
        self.d=ImageDraw.Draw(self.im)
    def at(self,p):return tuple(np.rint(self.mid+self.res*np.array(p)).astype(int))
    def line(self,points,w,c):
        pts=[self.at(p)for p in points]
        self.d.line(pts,fill=shade(c),width=max(1,round(w*self.res)),joint='curve')
    def oval(self,p,r,c):
        if np.isscalar(r):r=V(r,r)
        a=np.array(p)-r;b=np.array(p)+r
        self.d.ellipse([self.at(a),self.at(b)],fill=shade(c))
    def poly(self,p,c):self.d.polygon([self.at(a)for a in p],shade(c))
    def circle(self,p,r,w,c):
        self.line([p+point(a,r)for a in np.linspace(0.,360.,289)],w,c)
def figure(d,no,pos,c,s=1.0):
    def p(x,y):return pos+V((x-3.15)*.849,(y-5.)*.907)*s
    def seg(path,w=.8):
        last=None
        for e in path:
            if len(e)==2:
                q=p(*e)
                if last is not None:d.line([last,q],w*s,c)
                last=q
            else:
                x,y,u,v,k,z=e
                a,b,q=p(x,y),p(u,v),p(k,z)
                curve=[]
                for t in np.linspace(.0,1.,19):
                    h=1.-t
                    curve.append(last*h**3+3*a*h*h*t+3*b*h*t*t+q*t**3)
                d.line(curve,w*s,c)
                last=q
    def bead(x,y,r=.854):d.oval(p(x,y),r*s,c)
    def poly(*a):d.poly([p(*v)for v in a],c)
    def ring(x,y,rx,ry,g=.65):
        # Add a little more weight to the two sides.
        t=np.linspace(0,tau,77)
        a=[p(x+(rx+.23)*sin(h),y+ry*cos(h))for h in t]
        b=[p(x+(rx-g-1.03)*sin(h),y+(ry-g)*cos(h))for h in t]
        d.poly(a+b[::-1],c)
    if no=='0':ring(3.15,5.,2.78,5.)
    if no=='1':
        poly((.91,1.54),(2.98,.36),(3.89,-.02),(3.89,8.88),(5.69,9.39),(5.69,9.93),
             (.69,9.93),(.69,9.39),(2.33,8.88),(2.33,1.96),(.91,2.41))
    if no=='2':
        seg([(.79,2.72),(.92,.33,3.98,-.92,5.28,1.51),
             (6.77,4.05,2.34,6.14,.548,9.616)],.827)
        seg([(4.60,.947),(5.91,2.32,4.79,4.29,3.23,5.74)],1.283)
        bead(1.19,2.65)
        poly((.18,9.96),(.771,8.54),(4.84,8.54),(5.85,7.52),(6.15,7.64),(5.68,9.96))
    if no=='3':
        seg([(.814,2.23),(1.06,-.36,5.42,-.4,5.21,2.18),
             (5.19,4.15,3.42,4.14,2.369,4.942),(4.08,4.63,5.60,5.29,5.60,7.085),
             (5.65,10.19,1.25,10.74,.82,8.22)],.732)
        seg([(4.16,.797),(5.95,1.71,4.36,3.83,3.15,4.14)],1.157)
        seg([(4.41,5.4),(5.51,6.08,5.9,7.89,4.49,9.095)],1.275)
        bead(1.13,2.402);bead(1.057,8.095)
    if no=='4':
        seg([(4.43,.19),(.215,6.768),(6.571,6.768)],.782)
        poly((3.40,2.1),(4.61,-.052),(5.128,-.052),(5.128,8.997),(6.125,9.36),(6.125,9.96),
             (2.144,9.96),(2.144,9.36),(3.548,8.997))
    if no=='5':
        poly((1.24,.18),(5.78,.18),(4.986,1.61),(1.809,1.61),(1.461,4.212),(.68,4.786))
        seg([(1.083,4.412),(4.522,2.69,6.078,5.53,5.397,7.42),
             (4.501,10.33,1.588,10.36,.765,8.375)],.788)
        seg([(2.142,4.11),(4.67,3.81,6.203,6.248,4.586,8.152)],1.224)
        bead(1.071,8.156)
    if no in '69':
        # Rotate the loop as a whole for the nine, including its serif.
        if no=='9':
            old=p
            p=lambda x,y:old(6.3-x,10.-y)
        seg([(5.71,.17),(2.327,.781,.55,3.41,.601,6.789)],.744)
        seg([(2.331,2.45),(1.404,3.566,.99,5.071,1.131,6.77)],1.259)
        ring(3.24,6.88,2.621,3.183,.789)
    if no=='7':
        poly((.53,.0),(6.13,.0),(5.48,1.53),(1.71,1.53),(.51,2.42),(.146,2.42))
        seg([(5.897,.236),(4.173,3.791,2.307,5.653,1.856,9.477)],.836)
        seg([(3.03,5.064),(2.289,6.24,1.876,7.955,1.876,9.547)],1.347)
        bead(1.876,9.352,.735)
    if no=='8':
        seg([(3.326,4.737),(.25,3.505,.904,.222,3.065,.338),(5.831,.227,6.515,3.132,3.106,4.82),
             (-.977,6.876,.307,9.785,3.175,9.721),(6.591,9.635,6.917,6.261,3.326,4.737)],.709)
        seg([(1.437,1.361),(.416,4.17,5.959,4.877,5.425,7.943)],1.176)
def scale(d,l):
    mid=V(0,0)
    d.oval(mid,47.82,PAPER)
    d.circle(mid,45.4,.57,COPPER)
    d.circle(mid,44.61,.162,COPPER)
    d.circle(mid,43.6,.29,SEA)
    for k in range(60):
        a=k*6
        if k%5:
            if l<2:d.line([point(a,41.82),point(a,43.55)],.342 if not l else .56,SEA)
            continue
        t=point(a+90.,.55)
        v=point(a,1.)
        d.poly([v*39.4,v*40.46-t,v*43.4-t,v*43.4+t,v*40.46+t],BRICK if k==0 else SEA)
        if k%15==0:d.oval(v*41.283,.314,CREAM)
    for k in range(1,13):
        pt=point(k*30,33.561)
        n=str(k)
        for j,letter in enumerate(n):
            centre=pt+V((j-.5*(len(n)-1))*6.464,0.)
            figure(d,letter,centre,BRICK if k==12 else BLACK,.991 if l==0 else 1.054)
    if l==2:
        for angle,length,width in [(216.5,24.9,5.2),(78.,38.3,3.83)]:
            a=point(angle,1.)
            d.line([-4*a,a*length],width,BLACK)
        d.oval(mid,2.36,COPPER)
        return
    d.circle(mid,26.73,.132,COPPER)
    d.circle(mid,26.38,.169,COPPER)
    # Small seconds, with a twelve-division inner ring and a red marker.
    sec=V(0.,15.74)
    d.oval(sec,10.79,MIST)
    d.circle(sec,10.59,.31,COPPER)
    d.circle(sec,9.61,.19,SEA)
    d.oval(sec,7.937,CREAM)
    for j in range(60):
        if j%5 and l:continue
        a=j*6
        d.line([sec+point(a,7.81 if j%5 else 7.01),sec+point(a,9.64)],.126 if j%5 else .384,
               BRICK if j%15==0 else SEA)
    if l:
        a=point(228.,1.)
        d.line([sec-2.4*a,sec+8.88*a],.931,BRICK)
        d.oval(sec,1.183,COPPER)
    # The alarm setting is indicated by a single, recessed red pip.
    mark=point(210.,26.53)
    d.oval(mark,1.19,BRICK)
    d.oval(mark,.523,PAPER)
    # An eight-ray sunrise, with two ruled bars. Stamped at the pinion.
    center=V(0.,-13.868)
    for j in range(-4,5):
        w=2.-abs(j)*.111
        a=j*19.48
        d.line([center+point(a,4.27),center+point(a,4.27+w)],.47 if not j%2 else .246,COPPER)
    d.poly([center+point(a,3.268)for a in np.linspace(-90.,90.,37)],BRICK)
    for j,w in enumerate([8.25,4.461,1.323]):
        z=center+V(0.,.14+1.125*j)
        d.line([z-V(w,0),z+V(w,0)],.44 if not j else .31,SEA)
@lru_cache(None)
def face(l):
    size=SIZE[l]
    d=Dial(size)
    scale(d,l)
    img=d.im.resize((size,size),Image.Resampling.LANCZOS)
    return img.quantize([136,90,43][l],dither=Image.Dither.NONE)
