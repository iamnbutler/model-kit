"""Split ash. One strain of wood along the split and across both ends.

Evaluate the annual rings in three dimensions, including the flares
of branch collars on each side. The bark is raised on its own strip.
Local arguments in mm. No photographs, baked lights or world inputs.
"""
from mesh import rgb
from finish import Surface,Pixels,normals
from scipy.ndimage import gaussian_filter,map_coordinates
from functools import lru_cache
from math import sin,cos,pi,tau
from PIL import Image
import numpy as np
WIDTH=512
LEFT,RIGHT=8.,504.
BARK=(6.,147.)
CUTS=[(158.,253.),(265.,360.)]
HUB=498.
ZOOM=1.073
KEY='lb-split-ash'
# Thickness to bark, angle in the cut, length, rotation of the
# thinner split face. The other face is the flat base at Y zero.
SECTIONS=[
 (110.61,1.649,418.,.0),(92.7,2.267,433.,.0),(78.7,2.821,392.,.0)]
def low(v):return np.clip(v,.0,1.)
def step(v):
    a=low(v)
    return a*a*(3.-2.*a)
def mix(a,b,u):
    return a+u*(b-a)
def field(u,s,r):
    a=r.normal(size=u.shape).astype('f')
    a=gaussian_filter(a,s,mode='wrap')
    return a/a.std()
def grade(t,colors,marks):
    v=np.array([rgb(c)for c in colors])
    return np.stack([np.interp(t,marks,u)for u in v.T],axis=2)
def growth(x,y,z,l):
    d,a,w,_=SECTIONS[l]
    # The centre wanders a little through the cut. A ray from the
    # pith curves around branch unions. Match the veins at each end.
    u=x+1.009*np.cos(.026*z+.05*y)+2.583*np.sin(.019*z-.027*y)+3.8*l
    v=y+3.711*np.sin(.0142*z+.005*x-.56*l)+2.87
    h=0.
    for i in (0,1,2):
        b=((.614*i+.36*l+.055)%1.)*a
        x0=np.cos(b)*u+np.sin(b)*v
        y0=np.cos(b)*v-np.sin(b)*u
        z0=z-w*((.442*i+.771*l+.297)%1.-.5)
        m=np.hypot(y0,z0-.117*x0)
        r=step((x0-17.)/52.)
        h=h+r*np.exp(-(m/6.737)**2)*(1.+.214*np.cos(m*2.42))
        u=u-9.871*r*np.exp(-(m/18.1)**2)*np.cos(b)
        v=v-9.871*r*np.exp(-(m/18.1)**2)*np.sin(b)
    rr=np.hypot(u,v)
    phase=rr+.396*np.sin(.116*rr+z*.067)+.377*np.sin(.114*u-.174*v)+.173*np.sin(.323*v+.074*u+.113*z)
    # Narrow latewood line along a much lighter field.
    ring=phase*(.2661-.0163*l)+.181*np.sin(.365*phase)+.065*np.cos(.86*phase)+.039*np.sin(.132*z-.638*v)
    late=np.cos(tau*(ring+.4))
    pores=.321*late+.488*step((late-.49)*2.68)+.173*np.cos(ring*2.127)
    rays=np.angle((u+1j*v)**1)
    fleck=step((np.cos(181*rays+.046*rr)+.36*np.sin(311.*rays)-.669)*2.2)
    heart=step((d*.678-rr)/23.)
    sap=step((rr-d*.774)/9.3)
    return .371-.121*pores-.408*h+.058*fleck-.086*heart+.148*sap,pores,h
def surface(x,y,z,i,r,end=False):
    a,g,k=growth(x,y,z,i)
    rub=field(x,(.423,1.037)if end else(.423,7.482),r)
    patch=field(x,(2.156,4.117)if end else(1.3,21.),r)
    grain=field(x,.378,r)
    amount=.49+a*.911+.037*patch+.029*grain+.032*rub
    if end:
        rho=np.hypot(x,y)
        theta=np.arctan2(y,x)+.004*rub
        amount+=.028*np.sin((.046*z+.763*x+.07*y)*2.17)
        # Split ends take a little more tone around the cracks.
        amount-=.027*step((rho-56.)/28.)
        for h in [.204,.849,1.231,1.779,2.138,2.593]:
            t=h+(.113 if z[0,0]<0 else .0)+.017*np.sin(.157*rho)
            amount-=step((rho-54.-18.*sin(66*h))/18.)*.291*np.exp(-np.square((t-theta)*87.))
    tone=grade(amount,['35231c','82553a','ae7548','cc996c','ecbd83','fce7b6'],[.204,.377,.526,.673,.846,1.05])
    height=.092*rub-.059*g+.051*grain-.151*k
    rough=(.69+.059*patch+.067*grain).clip(.504,.895)
    return tone,height,rough
def skin(u,v,l,r):
    # Long furrows cross short breaks in the bark and curve around
    # the scars of knots along the length of the log.
    d,a,w,_=SECTIONS[l]
    warp=field(u,(9.,44.),r)*1.91+field(u,(1.982,15.),r)*.91
    mark=field(u,(3.12,4.21),r)
    ax=v+warp+.477*mark
    theta=a*(v-BARK[0])/(BARK[1]-BARK[0])
    x=np.cos(theta)*d;y=np.sin(theta)*d
    z=u*w
    _,pores,k=growth(x,y,z,l)
    ax-=12.183*k
    def stretch(h):
        return map_coordinates(field(u,h,r),[ax,np.arange(u.shape[1])[None,:]+u*.0],order=1,mode='grid-wrap')
    line=stretch((2.41,17.18))
    grit=stretch((.47,4.774))
    stain=stretch((7.,23.))
    chink=step((-line-.367*grit-.431*mark-.426)*1.376)
    ridge=np.sin(ax*2.27+.421*np.sin(z*.211)+.367*grit)
    ash=field(u,.67,r)
    scurf=step((.611*ash+.419*mark+.683*stain-1.221)*1.62)
    value=.59-.246*k+.06*grit+.047*ash+.061*line-.298*chink+.163*scurf+.053*stain+.037*ridge
    bark=grade(value,['1e1711','433329','725748','927762','b8a68a','dbc5a2'],[.026,.242,.432,.64,.823,.94])
    bark+=scurf[...,None]*[1.,14.,6.]
    z=.436*grit+.096*ash+.594*line-1.228*chink+.239*scurf+.127*ridge
    return bark,z,(.781+.086*grit+.06*stain).clip(.506,.956)
@lru_cache
def stock(i):
    w=WIDTH
    y,x=np.mgrid[:w,:w]+.5
    r=np.random.default_rng(858485+31*i)
    d,a,length,_=SECTIONS[i]
    color=np.zeros((w,w,3))
    height=np.zeros((w,w))
    rough=np.zeros((w,w))
    def put(active,f):
        c,h,g=f
        color[active]=c
        height[active]=h
        rough[active]=g
    # Pixel coordinates include gutters on either side of a cut.
    for l,u,band in [(0,153,-1),(153,259,0),(259,366,1)]:
        pick=np.s_[l:u,:]
        xx,yy=x[pick],y[pick]
        v=(xx-LEFT)/(RIGHT-LEFT)-.5
        if band<0:
            put(pick,skin(v,yy,i,r))
        else:
            low,high=CUTS[band]
            rr=d*(yy-low)/(high-low)
            b=a if band else .0
            put(pick,surface(rr*np.cos(b),rr*np.sin(b),length*v,i,r))
    for side in [0,1]:
        pick=np.s_[366:512,side*256:(side+1)*256]
        u=(x[pick]-128.-side*256.)/ZOOM
        v=(HUB-y[pick])/ZOOM
        put(pick,surface(u,v,.5*length*(1.-side*2.)+v*.0,i,r,True))
    return color,height,rough
def pack(v,n):
    return Image.fromarray(v).quantize(n,dither=Image.Dither.NONE)
def size(l):return [512,112,40][l]
@lru_cache
def sheet(i,l):
    c,h,g=stock(i)
    im=Image.fromarray(c.clip(0.,255.).round().astype('u1'))
    if l:im=im.resize((size(l),size(l)),Image.Resampling.LANCZOS)
    paper=im.quantize([108,72,33][l],dither=Image.Dither.NONE)
    if l:return paper,None
    t=normals(h,.976,.786,False).convert('RGB')
    return paper,t.resize((256,256),Image.Resampling.LANCZOS).quantize(78,dither=Image.Dither.NONE)
def blank(i,l):
    ink,bump=sheet(i,l)
    return Surface(rough=.73,normal=bump,paint=Pixels(ink),repeat=False,relief=.975)
