"""Colouring a six-panel pressed-glass bowl. Work in the developed
surface of one petal. The brass tracery follows the flutes between
panels. Keep the reflector, cap and stem on separate chart islands.
"""
from mesh import *
from finish import Pixels,Surface
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from functools import lru_cache
S=192
SIZE=(224,208)
# Four end swatches. The first two are gilded copper and enamel.
SWATCHES=[('daa45d',.271,.784),('557c76',.396,.182),('2f494a',.391,.433),('edd196',.39,.159)]
LIT=(.864,.661,.40)
def swatch(p,t,u):return V(210.+t*5.,30.+48.*p+u*7.)
def bowl(s,t):return V(4.+S*s,5.+S*t)
def close8(a):return np.clip(a+.5,.0,255.).astype('u1')
def layer(c,maxcolors):
    return Image.fromarray(close8(c)).quantize(maxcolors,dither=Image.Dither.NONE).convert('RGB')
def pattern(n=4):
    w,h=SIZE
    out=Image.new('L',(w*n,h*n))
    d=ImageDraw.Draw(out)
    def poly(k,xy,c):
        return [(lambda p:tuple(int(round(z*n))for z in p))(bowl(.5+k*v,t))for v,t in xy]
    def line(k,xy,c=235,r=.006):
        d.line(poly(k,xy,c),fill=c,width=max(1,round(n*S*r)),joint='curve')
    def leaf(k,p,a,b,r,c):
        t=np.linspace(.0,1.,29)
        q=np.array(p)[None]*(1.-t[:,None])**2+np.array(a)[None]*2.*t[:,None]*(1.-t[:,None])+np.array(b)[None]*t[:,None]**2
        n=np.diff(q,axis=0,prepend=q[:1])
        norm=np.column_stack([n[:,1],-n[:,0]])/np.maximum(.001,np.linalg.norm(n,axis=1)[:,None])
        x=norm*(r*np.sin(pi*t)**.761)[:,None]
        d.polygon(poly(k,np.vstack([q+x,(q-x)[::-1]]),c),fill=c)
    for k in (-1.,1.):
        # Low shoulders and paired leaves on the crown, with a
        # smaller bud pointing towards the brass finial.
        line(k,[(.49,.0),(.489,.155),(.44,.26),(.377,.367),(.345,.474),(.368,.594),(.431,.711),(.493,.819),(.497,1.)],163,.016)
        for j in [0.,1.]:
            y=.251+j*.371
            stem=[(.498,y),(.413,y+.074),(.304,y+.122),(.154,y+.148),(.0,y+.177)]
            line(k,stem,171,.011)
            leaf(k,(.379,y+.091),(.247,y+.053),(.234,y-.057),.037,134)
            leaf(k,(.272,y+.124),(.179,y+.051),(.061,y+.041),.039,113)
        for t,r in [(.476,.041),(.505,.012)]:
            d.polygon(poly(k,[(.0,t-r),(.047,t),(.0,t+r)],222),fill=222)
        leaf(k,(.01,.472),(.071,.411),(.151,.25),.024,193)
        leaf(k,(.026,.479),(.184,.49),(.239,.417),.027,161)
        leaf(k,(.019,.522),(.069,.631),(.164,.661),.029,146)
    return np.asarray(out.resize(SIZE,Image.Resampling.LANCZOS),float)/255.
@lru_cache
def sheets(l):
    w,h=SIZE
    y,x=np.mgrid[:h,:w]+.5
    u=np.clip((x-4.)/S,.0,1.)
    v=np.clip((y-5.)/S,.0,1.)
    a=pattern()
    seam=np.maximum(.0,np.cos(tau*u))**95.
    vein=np.maximum(.0,.517+.455*np.cos(8.*pi*u))**17.
    a=np.maximum(a,seam)
    g=.437+.473*np.cos(tau*(v-.413))
    raw=rgb('e3e9d5')+g[:,:,None]*V(19.,3.,-13.)-np.cos(tau*u)[:,:,None]*V(9.,6.,4.)
    back=rgb('53978d')*(1.-.087*np.cos(tau*3.*u))[:,:,None]
    metal=rgb('d39a53')*(1.+.154*np.cos(25.*u+17.*v))[:,:,None]
    pattern0=back+(metal-back)*np.clip((a-.379)/.511,.0,1.)[:,:,None]
    coverage=np.clip(a*1.839,.0,1.)[:,:,None]
    col=raw+(pattern0-raw)*coverage
    e=np.clip(.517+g*.437-.052*vein-.861*a,.0,.969)**.537
    orm=np.dstack([np.ones_like(x),.323+.064*vein+.042*(1.-a),.014+.712*a])
    for j,(paint,r,f)in enumerate(SWATCHES):
        active=(x>=201)&(abs(y-(30.+48.*j))<=24.)
        col[active]=rgb(paint)
        orm[active]=[1.,r,f]
    e[x>=201]=.0
    trim=gaussian_filter(a+.286*vein+seam,1.156)
    trim[x>=199]=.0
    gy,gx=np.gradient(trim)
    nrm=np.dstack([-gx*1.627,gy*1.627,np.ones_like(e)])
    nrm/=np.linalg.norm(nrm,axis=2)[:,:,None]
    result=[layer(col,136),Image.fromarray(close8(e*255.)).convert('RGB'),layer(orm*255.,64),layer((nrm+1.)*127.5,101)]
    wh=[SIZE,(112,104),(56,52)][l]
    return [v.resize(wh,Image.Resampling.LANCZOS)if v.size!=wh else v for v in result]
def body(l,on):
    col,em,orm,bump=sheets(l)
    paint=Pixels(col)
    if on:paint.light=Pixels(em)
    return Surface(rough=.338,metal=.217,paint=paint,glow=LIT if on else None,repeat=False,
        normal=bump if not l else None,orm=orm if l<2 else None,relief=.667)
