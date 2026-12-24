"""Damp Flemish clay, outside and on the coping.

The top stretchers continue over the rolled outer arris. Coarse
limestone pointing is packed nearly flush with the faces of the
brick. A second strip of the same sheet carries a winter loam with
pieces of gravel and a few fallen leaves.
"""
from mesh import V,Mesh,tint,rgb
from finish import Pixels,Surface,normals,matte
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
import numpy as np
from functools import lru_cache
from math import sin,cos,tau,pi
W=1024
H=256
RATIO=350.         # pixels per metre
BW=2.912/14.
ROW=.066
TOP=30.
END=TOP+4*ROW*RATIO
def ramp(v):
    a=np.clip(v,0.,1.)
    return a*a*(3.-2.*a)
def mix(a,b,t):
    return a+(b-a)*t[...,None]
def grit(seed,x):
    rng=np.random.default_rng(seed)
    def field(sigma):
        a=gaussian_filter(rng.standard_normal(x.shape),sigma,mode='reflect')
        return a/np.std(a)
    return field
def fired(y,x):
    # In the first course, negative height runs onto the top.
    r=np.random.default_rng(26431)
    field=grit(336293,x)
    shake=field(.638)
    sand=field(.372)
    air=field(1.06)
    broad=field(3.86)
    draw=field((4.11,1.17))
    trace=field((1.,7.13))
    pool=field(11.4)
    dark=ramp((y-END+29.-5.17*pool+3.41*broad+air*.643)/34.)
    salt=ramp((.638*trace-.37*air-.142*shake-.26*pool-.093*sand+.383*broad-.627)*1.07)
    moss=ramp((.618*pool+.419*broad+.161*trace+.349*draw-.34*sand-.367*shake-.55)*1.284)
    xx=(x-2.)+draw*.391+broad*.323+sand*.292
    up=(y-TOP)+trace*.527+.214*sand+.181*air
    d=up/(RATIO*ROW)
    k=np.clip(np.floor(d),0,3).astype(int)
    off=np.take([.0,.5,.0,.5],k)
    t=xx/(RATIO*BW)+off
    j=np.floor(t).astype(int)
    i=np.clip(k*20+j+1,0,79)
    sign=r.standard_normal(80)
    arm=r.random(80)
    # Hand-built courses are laid one at a time. The slope of
    # each course changes slightly under the weight of the next.
    s=t-j
    z=up-k*(RATIO*ROW)+sign[i]*(s-.5)*1.7
    a=RATIO*BW*(.5-abs(s-.5))
    v=np.minimum(np.where(k==0,68.,z),ROW*RATIO-z)
    q=np.minimum(a,v)-.344*ramp(1.54-air)
    crack=ramp((2.03-q+.493*shake+.284*air)*1.062)
    cove=ramp((3.375-q)*.54)
    brick=rgb('aa6445')+V(12.,9.,7.)*sign[i,...,None]+V(17.,32.,41.)*(arm[i,...,None]-.5)
    scale=1.+.068*pool+.047*trace+.062*shake+.073*sand+.053*air+.023*draw
    brick*=scale[...,None]
    bed=rgb('b1a18a')*(.94+.053*trace+.046*broad+.076*air+.067*sand)[...,None]
    pores=ramp((-.632*sand-.418*air-.57*shake-.973)*1.357)
    damage=ramp((.272*broad-.171*sand+.581*air-.741*draw-.834)*1.768)
    wet=dark*.347+.091*salt+.131*crack
    col=mix(brick,bed,crack)
    col=mix(col,rgb('e4c59b'),damage*.511)
    col=mix(col,rgb('c5be93')*(1.+.115*shake)[...,None],salt*.361)
    col=mix(col,rgb('718052')*(.918+.219*broad+.139*sand)[...,None],moss*(.457+.331*dark))
    col*=np.clip(1.-pores*.224-wet-.166*cove,.47,1.)[...,None]
    height=.216*trace+.063*air+.138*shake+.086*sand+.23*broad-.87*crack-.47*cove-.263*pores-.317*damage
    return col,height
def gravel(y,x):
    rng=np.random.default_rng(624401)
    field=grit(235639,x)
    grit0=field(.321)
    soil=field(.651)
    slope=field(1.431)
    lump=field(3.16)
    bed=field(12.81)
    # A few patches of green, with mineral spots in darker clods.
    val=.913+.121*bed+.147*slope+.166*soil+.112*lump+.083*grit0
    earth=rgb('584034')*np.clip(val,.49,1.42)[...,None]
    moss=ramp((.441*bed+.371*lump+.541*slope+.419*grit0+.398*soil-.717)*1.534)
    pale=ramp((grit0-.224*bed+.632*soil+.417*slope-1.543)*1.94)
    earth=mix(earth,rgb('788457'),moss*.81)
    earth=mix(earth,rgb('c2b69a'),pale*.749)
    height=bed*.45+.511*lump+.411*slope+.451*soil+.171*grit0+.37*pale
    for j in range(291):
        rock=j<258
        a,b=rng.integers(12,1012),rng.integers(148,242)
        h=rng.uniform(1.711,4.42)if rock else rng.uniform(5.18,13.712)
        d=h*rng.uniform(.571,.917)if rock else h*rng.uniform(.297,.437)
        e=rng.uniform(.0,tau)
        roi=np.s_[b-15:b+15,a-15:a+15]
        dx=x[roi]-a
        dy=y[roi]-b
        u=(dx*cos(e)-dy*sin(e))/h
        v=(dx*sin(e)+dy*cos(e))/d+.128*u*u
        a0=grit0[roi]
        q=u*u+v*v+.11*a0
        if rock:
            t=ramp((1.05-q)*2.624)
            s=np.sqrt(np.clip(1.-q,.0,1.))
            brown=rgb(['77665b','9e9488','9d816c','c3ae96'][j%4])
            col=brown*(.912+.083*a0+.151*s)[...,None]
            z=height[roi]+t*h*.49
        else:
            edge=np.abs(u)**1.73+v*v+.284*np.abs(u*v)+.051*a0
            t=ramp((1.-edge)*5.41)
            s=np.exp(-26.*v*v)
            shade=.88+.094*a0+.202*s+.071*v
            col=rgb(['725428','a47438','967a52','78522f','c49146'][j%5])*shade[...,None]
            z=.768*height[roi]+.713*t+1.253*s
        earth[roi]=mix(earth[roi],col,t)
        height[roi]+=t*(z-height[roi])
    return earth,height
@lru_cache
def plate():
    y,x=np.mgrid[:H,:W]+.5
    col,depth=fired(y,x)
    soil,h=gravel(y,x)
    col[130:]=soil[130:]
    depth[130:]=h[130:]
    base=Image.fromarray(np.rint(col).clip(0.,255.).astype('uint8'))
    bump=normals(depth,1.,.528,False)
    return base,bump.convert('RGB')
def colored(l):
    if l==2:return Mesh(rough=.821)
    a,b=plate()
    size=(W,H)
    if l:
        size=(320,80)
        a=a.resize(size,Image.Resampling.LANCZOS)
        b=None
    else:b=b.resize((768,192),Image.Resampling.LANCZOS).quantize(73,dither=Image.Dither.NONE)
    a=a.quantize(125 if l==0 else 62,dither=Image.Dither.NONE)
    return Surface(paint=Pixels(a),normal=b,rough=.793,repeat=False,relief=.829)
