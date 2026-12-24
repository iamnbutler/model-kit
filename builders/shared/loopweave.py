"""Flax with a looped end.

A single atlas supplies a tightly drawn field of alternating plain
weave and a hem of loose loops. Warp threads twist along each curve.
Weave, height and cutouts come from the same strand coordinates.
Nothing is photographed. Repeat in U. Positions used for drafting
the fringe are mm. Use the normal scale only on the near object.
"""
from mesh import V,rgb,tint
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates,gaussian_filter,maximum_filter
from math import pi,tau
from functools import lru_cache
import numpy as np
W=768
H=1024
R=108.
ENDS=88
PICKS=224
LOW=16.
HIGH=791.
BIND=815.
LOOPS=850.
LIMIT=1017.
LOOSE=18.
FIELD=308.
def clamp(x):return np.clip(x,.0,1.)
def ramp(x):
    t=clamp(x)
    return t*t*(3.-2.*t)
def noise(size,s,g):
    v=g.normal(size=size).astype('f')
    if np.max(s)>.0:
        v=gaussian_filter(v,s,mode='wrap')
    return v/np.std(v)
def section(n,m):
    y,x=np.mgrid[:m,:n].astype('f')+.5
    return x,y
def field():
    r=np.random.default_rng(751)
    x,y=section(W,H)
    x0=x*ENDS/W
    y0=(y-LOW)*PICKS/(HIGH-LOW)
    gap=.021*noise(x.shape,(17.,1.85),r)
    fx=noise(x.shape,(39.,4.),r)
    fy=noise(x.shape,(2.,16.),r)
    a=x0+.087*fx+.055*noise(x.shape,16.,r)+gap
    b=y0+.086*fy+.049*noise(x.shape,(12.,41.),r)+gap
    # A horizontal tuck crosses the twill at the edge. Keep the
    # narrower picks and a double cord visible in profile.
    lock=ramp((y-HIGH+8.)/19.)
    b=b*(1.-lock)+lock*(y-HIGH+PICKS*4.)*.25
    signx=np.cos(pi*a)
    signy=np.cos(pi*b)
    warp=np.abs(signx)**.746
    weft=np.abs(signy)**.758
    choice=signx*signy
    g1=noise(x.shape,(1.336,.427),r)
    g2=noise(x.shape,(.416,1.621),r)
    tooth=noise(x.shape,.491,r)
    soft=noise(x.shape,6.1,r)
    wx=.247*warp+.233*choice+.023*fx+.017*g1
    wy=.249*weft-.232*choice+.019*fy+.018*g2
    j=ramp(.5+(wx-wy)/.055)
    v=(wx*j+wy*(1.-j))
    # Wound strands vary at different rates down and across the web.
    ret=j*(.041*np.cos(tau*(a*2.+b*.418))+.041*g1+.026*fx+.011)
    ret+=(1.-j)*(.057*np.cos(tau*(b*1.81+a*.417))+.049*g2+.027*fy)
    tone=.807+.32*(v-.194)+ret+.021*soft+.023*tooth
    bind=np.sin((y-HIGH)*pi*.257)
    dry=(.873+.032*tooth+.051*bind+.046*np.cos(a*tau*1.5)+.028*fx)
    tone=tone*(1.-lock)+dry*lock
    z=(v+.012*tooth+.021*soft+.131*ret)*(1.-lock)+(.339+.074*bind+.123*warp)*lock
    # A few tiny knots take light across the flat surface.
    knot=ramp((.5*soft+.53*tooth+.38*g1-1.97)/.817)
    z+=knot*.264
    tone+=.119*knot
    return tone,z
def yarn():
    h=H-int(BIND)
    x,y=section(W,h)
    # Front face of the knotting. Curves start in a woven band and
    # overlap there. The loose tails have a smaller radius than a loop.
    g=np.random.default_rng(57144)
    depth=np.full(x.shape,-3.75)
    ink=np.zeros_like(depth)
    cover=np.zeros_like(depth)
    counts=[]
    def lay(points,w,tone,lead):
        p=np.asarray(points)
        s=np.r_[0.,np.cumsum(np.maximum(.002,np.linalg.norm(np.diff(p,axis=0),axis=1)))]
        t=np.linspace(.0,s[-1],max(16,round(s[-1]/.054)))
        c=CubicSpline(s,p,bc_type='natural')(t)
        tangent=np.gradient(c,axis=0)
        tangent/=np.maximum(1.e-10,np.linalg.norm(tangent,axis=1,keepdims=True))
        start=g.uniform(.0,6.28)
        period=g.uniform(2.11,3.23)
        phase=start+t*period
        u=t/s[-1]
        # Each candidate contributes only inside a local pixel box.
        # Use nearest centreline sample for the strand and its twist.
        left=int(np.floor(W/R*(c[:,0].min()-1.5)))
        right=int(np.ceil(W/R*(c[:,0].max()+1.5)))
        high=int(np.ceil((LIMIT-LOOPS)/LOOSE*(c[:,1].max()+1.2)+LOOPS-BIND))
        high=min(h,high)
        rows,cols=np.mgrid[:high,left:right]
        pt=np.stack([(cols+.5)*R/W,(rows+.5-LOOPS+BIND)*LOOSE/(LIMIT-LOOPS)],axis=-1)
        from scipy.spatial import cKDTree
        radius,idx=cKDTree(c).query(pt)
        drift=(pt-c[idx])*tangent[idx][...,::-1]
        q=(drift[:,:,0]-drift[:,:,1])/w
        twist=np.sin(1.216*phase[idx]-3.13*q)
        plies=(.86+.092*twist+.048*np.cos(phase[idx]*1.49-5.71*q))
        width=w*plies
        norm=(radius/np.maximum(width,.003))
        lifted=np.sqrt(np.maximum(1.-norm**2,.0))
        z=lead+lifted*width+.15*np.sin(phase[idx]*.274)+.041*twist
        light=(.613+.366*lifted+.064*twist+.036*g.normal(size=z.shape))*tone
        active=(norm<=1.)&(z>depth[rows,cols%W])
        xy=(rows[active],cols[active]%W)
        depth[xy]=z[active]
        ink[xy]=light[active]
        cover[xy]=1.
    # The inner side of the turn: shorter bunches run beneath
    # the large loops instead of ending on the same straight line.
    for i in range(ENDS):
        u=i*R/ENDS+g.uniform(-.446,.446)
        sink=7.2+1.88*np.sin(5*tau*u/R)+1.947*np.sin(2*tau*u/R)-g.uniform(-.45,2.54)
        drift=g.uniform(-3.08,3.11)
        path=[[u,-2.2],[u+.29*drift,1.46],[u+drift,sink*.821],
            [u+drift+.53,sink],[u+drift+1.713,sink*.727],
            [u+1.833+drift*.189,.921],[u+1.791,-1.46]]
        lay(path,g.uniform(.281,.59),g.uniform(.573,.863),g.uniform(-.912,-.63))
    for i in range(ENDS//2):
        u=i*2*R/ENDS+g.uniform(-.46,.46)
        offset=g.uniform(-4.662,4.38)
        turn=g.uniform(1.847,6.38)
        length=g.uniform(7.8,15.67)+1.14*np.sin(4*tau*u/R)
        tone=g.uniform(.849,1.136)
        base=g.uniform(-.142,.181)
        if i%6==2:
            path=[[u,-3.8],[u+offset*.3,3.1],[u+offset,7.6],
              [u+offset+2.67,length*.84],[u+offset+3.7,length]]
            lay(path,.337,tone,base)
            continue
        path=[[u,-3.6],[u+.164,2.1],[u+offset*.63,length*.528],
          [u+offset,length*.837],[u+offset+turn*.291,length],
          [u+offset+turn*.891,length*.947],[u+offset+turn,length*.728],
          [u+turn*.941+offset*.52,length*.393],[u+turn*.88,1.1],[u+turn*.86,-3.3]]
        lay(path,g.uniform(.396,.676),tone,base)
        if i%3!=1:
            thin=np.array(path)
            thin[1:-1]+=g.normal(size=(len(path)-2,2))*.652
            lay(thin,.174,tone,base+.271)
    # Pad the colour across the mask with the nearest visible sample.
    # Mip filtering keeps the light fibres clean on the dark shelf.
    from scipy.ndimage import distance_transform_edt
    valid=cover>0
    idx=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    return np.float32(ink[tuple(idx)]),np.float32(depth[tuple(idx)]),cover
def normal(height):
    # U and V have different scales on the working sheet.
    z=gaussian_filter(height,.417,mode='wrap')
    du=(np.roll(z,1,axis=1)-np.roll(z,-1,axis=1))/(2.*R/W)
    k=np.where(np.arange(H)<BIND,FIELD/(HIGH-LOW),LOOSE/(LIMIT-LOOPS))
    dv=-np.gradient(z,axis=0)/k[:,None]
    n=np.dstack([du,dv,np.ones_like(z)])
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    return np.clip(127.5*(1.+n),0.,255.)
def index(image,n,alpha=None):
    a=Image.fromarray(np.uint8(image.clip(.0,255.).round()))
    q=a.quantize(n,dither=Image.Dither.NONE)
    if alpha is None:return q
    assert n<255
    v=np.asarray(q).copy()
    v[~alpha]=n
    img=Image.fromarray(v).convert('P')
    img.putpalette(q.getpalette()[:n*3]+[197,176,142])
    img.info['transparency']=n
    return img
@lru_cache
def maps():
    base,z=field()
    a,b,c=yarn()
    i=int(BIND)
    y=np.arange(H-i)[:,None]+BIND
    t=ramp((y-LOOPS+7.)/9.)
    face=base.copy()
    face[i:]=(1.-t)*base[i:]+t*a
    z[i:]=(1.-t)*z[i:]+t*b
    x=np.arange(W)[None,:]
    edge=LOOPS+2.2*np.sin(.27*x)+.79*np.sin(.95*x)
    mask=np.ones(z.shape,bool)
    mask[i:]=(y<=edge)|(c>.0)
    cloth=np.asarray(rgb('f0d7ba'))[None,None,:]*face[...,None]
    colour=index(cloth,28,mask)
    raw=Image.fromarray(np.uint8(normal(z).round()))
    normal0=index(np.float32(raw.resize((W//2,H//2),Image.Resampling.LANCZOS)),51)
    return colour,normal0
