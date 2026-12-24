"""Slip painting for the small pouring pot.

Draw on the curved coordinates of the belly. The two freehand
birds are separate impressions. Use round blossoms in reserve,
small barbed leaves, and a flick of gold at the beak and flower.
Leave a wash of bare glaze around the two clay joins.
"""
from PIL import Image,ImageDraw,ImageOps
import numpy as np
from math import sin,cos,atan2,pi,tau
from functools import lru_cache
from random import Random

def A(q):return np.asarray(q,float)
def unit(t):return A((cos(t),sin(t)))
def curve(ps,n=31):
    v=np.array(ps,float)
    t=np.linspace(0.,1.,n)[:,None]
    if len(v)==2:return v[0]+t*(v[1]-v[0])
    if len(v)==3:return v[0]*(1.-t)**2+v[1]*2.*t*(1.-t)+v[2]*t*t
    if len(v)==4:return v[0]*(1.-t)**3+3.*v[1]*(1.-t)**2*t+3.*v[2]*(1.-t)*t*t+v[3]*t**3
    raise ValueError(len(v))
class Brush:
    def __init__(self,w,h,s=3):
        self.s=s
        self.w=w
        self.h=h
        self.a=Image.new('L',(w*s,h*s))
        self.g=Image.new('L',(w*s,h*s))
        self.ink=ImageDraw.Draw(self.a)
        self.gold=ImageDraw.Draw(self.g)
    def stamp(self,v,tone=193,g=False):
        draw=self.gold if g else self.ink
        draw.polygon([tuple(q)for q in np.round(np.asarray(v)*self.s).astype(int)],fill=int(tone))
    def dot(self,x,r,tone=205,g=False):
        draw=self.gold if g else self.ink
        a=np.concatenate((A(x)-r,A(x)+r))
        draw.ellipse(tuple(np.round(self.s*a).astype(int)),fill=int(tone))
    def drag(self,p,width,tone=206,g=False):
        z=curve(p)
        x,y=np.gradient(z,axis=0).T
        t=np.linspace(0.,1.,len(z))
        if np.isscalar(width):r=np.full_like(t,width)
        else:r=np.interp(t,np.linspace(0.,1.,len(width)),width)
        d=np.column_stack((-y,x))*(.5*r/np.maximum(.01,np.hypot(x,y)))[:,None]
        self.stamp(np.vstack((z+d,(z-d)[::-1])),tone,g)
        if r[0]>.53:self.dot(z[0],r[0]*.5,tone,g)
        if r[-1]>.53:self.dot(z[-1],r[-1]*.5,tone,g)
    def reed(self,x,t,s,sign=1,shade=189):
        d=unit(t)*s;n=unit(t+sign*pi*.5)*s
        a=A(x)
        pts=[a,a+d*.26+n*.109,a+d*.684-n*.021,a+d]
        self.drag(pts,[.47,s*.186,s*.283,s*.142,.0],shade)
        self.drag([a,a+d*.463+n*.189,a+d*.91+n*.013],[.37,s*.041,.041],34)
        self.drag([a+d*.084,a+d*.519-n*.137,a+d*.847-n*.026],[.0,s*.046,.0],231)
    def sprig(self,p,d=1.,seed=1129):
        path=curve(p,121)
        q=Random(seed)
        self.drag(p,[2.989*d,2.523*d,1.679*d,.0],221)
        self.drag([path[2],*p[1:-1],path[-1]+A([.237,1.177])],[.0,.613*d,1.*d,.0],89)
        for j in range(12,100,11):
            v=path[j+2]-path[j-2]
            angle=atan2(v[1],v[0])
            for h in (-1.,1.):
                i=j+(2 if h>0 else -1)
                lean=q.uniform(.57,1.441)
                s=(1.146-.00431*j)*d*q.uniform(13.,26.)
                stem=path[i]
                if q.random()>.688:
                    self.drag([stem,stem+.576*s*unit(angle+h*.43),stem+s*unit(angle+h*lean)],1.29*d,184)
                    self.dot(stem+s*unit(angle+h*lean),q.uniform(1.34,2.37)*d,q.randint(185,232))
                else:self.reed(stem,angle+lean*h,s,h,q.randint(133,215))
    def bloom(self,x,n=5,t=.0,r=15.):
        a=A(x)
        # A petal has a divided tip. Retain the blue edging and
        # allow the cream ground to show through between stamens.
        for j in range(n):
            h=t+tau*j/n
            b=unit(h)
            d=unit(h+pi*.5)
            for scale,tone in [(1.1,214),(.92,9)]:
                for y in (-1.,1.):
                    p=a+b*.037*r
                    self.drag([p,a+r*(.423*b+.117*y*d),a+scale*r*(.823*b+.169*y*d)],
                                [.464*r*scale,.578*r*scale,.316*r*scale],tone)
        for j in range(n*2):
            h=t+pi*j/n
            b=unit(h)
            q=a+r*(.423 if j%2 else .593)*b
            self.drag([a,q+.063*r*unit(h+1.283),q],[1.71,.27],174)
            self.dot(q,max(.58,r*.071),213)
        self.dot(a,r*.19,242)
        self.dot(a,r*.109,232,True)
    def bird(self,x,angle=.0,scale=1.,turn=1.):
        m=A([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])
        def mark(p,s,w,g=False):
            q=A(p)*[1.,turn]*scale
            self.drag(A(x)+q@m.T,np.array(s)*scale,w,g)
        def d(p,r,w,g=False):
            self.dot(A(x)+m@(A(p)*[1.,turn]*scale),r*scale,w,g)
        # Tail fork, then the wing behind the body, the forward
        # wing with a few dry streaks at its tip, finally the eye.
        mark([(9,3),(28,4),(61,-7),(111,-31)],[8.4,9.9,4.8,2.1,.0],212)
        mark([(8,6),(32,6),(71,17),(99,27)],[8.,10.,4.6,1.94,.0],231)
        mark([(-18,4),(-24,-19),(1,-48),(57,-69)],[23.,28.,19.,10.,.0],216)
        for j in range(5):
            mark([(-9+j*1.3,3),(1+j,-28),(33+j*1.7,-42-j*2),(59-j*8,-70+6.4*j)],
                     [12.,8.,2.6,.0],153+j*18)
        mark([(-16,-4),(-9,-30),(21,-51),(44,-62)],[.0,1.61,1.12,.0],52)
        mark([(-12,-1),(-7,-19),(23,-39)],[.0,1.94,.0],97)
        mark([(-34,2),(-24,34),(22,49),(44,77)],[18.,24.1,21.,8.,.0],227)
        for j in range(6):
            mark([(-13,14),(-8+j*2,34),(4+j*3,42),(45-j*7.7,76-j*3.28)],
                     [9.4,8.,4.,.0],236-j*12)
        mark([(-25,14),(-16,37),(16,43),(28,62)],[.0,1.49,2.25,.0],36)
        mark([(-18,13),(-3,35),(15,40)],[.0,1.89,.0],78)
        mark([(-51,3),(-21,-3),(2,8),(40,4)],[11.,20.,19.,12.,.0],231)
        d((-45,3),9.83,238)
        mark([(-66,7),(-51,2),(-46,2)],[.0,5.,4.1],247)
        mark([(-46,9),(-31,2),(-12,15),(13,7)],[1.,9.,6.,.0],28)
        mark([(-15,-3),(-1,2),(17,3),(29,4)],[.0,1.733,.0],8)
        mark([(33,-.9),(57,-6),(69,-14)],[.0,1.83,.0],7)
        d((-48.,1.6),1.873,14)
        d((-48.,1.6),1.19,252)
        d((-49.,1.23),.625,255,True)
    def line(self,y,w=2,g=False,k=225):
        self.drag([(0,y),(self.w,y)],w,k,g)
    def finish(self):
        return [m.resize((self.w,self.h),Image.Resampling.LANCZOS)for m in (self.a,self.g)]
def panel(i):
    b=Brush(552,228)
    if not i:
        b.sprig([(516,174),(431,144),(414,27),(325,32)],1.108)
        b.sprig([(467,125),(423,111),(423,83),(361,98)],.823,19)
        b.sprig([(85,129),(111,179),(193,171),(249,203)],1.19,7)
        b.sprig([(111,163),(164,188),(168,117),(212,127)],.813,93)
        b.bloom((428,106),5,.288,22.)
        b.bloom((407,73),5,1.154,13.)
        b.bloom((152,166),5,1.047,17.)
        b.bloom((182,144),5,.0,10.)
        b.bird((278.,104.),-.018,1.071)
    else:
        b.sprig([(89,179),(143,153),(128,41),(237,27)],1.092,84)
        b.sprig([(106,154),(158,151),(167,122),(193,96)],.881,63)
        b.sprig([(480,126),(418,188),(381,151),(339,203)],.913,38)
        b.bloom((155,95),5,1.1,19.)
        b.bloom((184,53),5,.28,12.)
        b.bloom((421,160),5,2.1,18.)
        b.bird((303.,117.),.19,1.046,-1.)
    for y,w,g in [(4.,3.13,True),(10.,2.47,False),(213.,1.94,False),(220.,3.14,True)]:
        b.line(y,w,g)
    return [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)for im in b.finish()]
def main():
    a,b=panel(0),panel(1)
    result=[]
    for i in range(2):
        m=Image.new('L',(1104,228))
        m.paste(a[i])
        m.paste(b[i],(552,0))
        result.append(m)
    return result

def bonnet():
    b=Brush(576,112)
    for i in range(8):
        x=72*i+36.
        b.sprig([(x-3.,25.),(x+18.,33.),(x+11.,63.),(x-18.,85.)],.732,i*7+14)
        b.bloom((x,54),5,1.716*i,14.)
        b.dot((x-7.,22.),2.54,238,True)
    for y,s,g in [(4.,3.74,True),(11.,3.23,False),(95.,1.97,False),(105.,4.,True)]:b.line(y,s,g)
    return b.finish()
def pour():
    b=Brush(264,178)
    for i in range(2):
        x=132.*i+16.
        b.sprig([(x+57.,166.),(x+82.,117.),(x-8.,112.),(x+11.,51.)],1.043,181+i)
        b.sprig([(x+64.,147.),(x+62.,117.),(x+92.,103.),(x+80.,83.)],.74,i+12)
        b.bloom((x+26.,106.),5,.471,13.)
    for y,d,g in [(5.,4.3,True),(14.,3.2,False),(21.,1.952,False)]:b.line(y,d,g)
    return b.finish()
def strip():
    b=Brush(181,178)
    for x in [43.,136.]:
        for d,w,g in [(-9.,1.893,False),(.0,4.641,True),(9.,1.893,False)]:
            b.drag([(x+d,1.),(x+d,177.)],[.327,w,w,w,.371],227,g)
    for j in range(6):
        y=32.+22.4*j
        b.reed((103.,y),-.291,17.,1)
        b.reed((77.,y),pi+.316,17.,-1)
    for y in [15.,162.]:
        b.line(y,3.821,True)
        b.line(y+(7. if y<30. else -7.),2.128)
    return b.finish()
def yarn():
    b=Brush(144,27)
    for h,w,g in [(3.1,2.76,False),(13.1,5.12,True),(24.,2.496,False)]:b.line(h,w,g)
    return b.finish()
