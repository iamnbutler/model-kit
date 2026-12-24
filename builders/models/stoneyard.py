"""Freestone and a low worn nose. A step at a garden entrance.

Place the origin at the middle of the rear bottom edge. The top flat
meets the same 114 mm sill along its entire length. The fall towards
the visitor makes a worn run for rain. Cut past the side arrises at
a low angle rather than shading a perfect block.
"""
from mesh import Mesh,V,X,Y,Z,unit,tint,rgb,blend
from finish import Surface,Pixels,normals,matte
from freestone import bedding
from PIL import Image
from functools import lru_cache
import numpy as np
from math import exp,cos,sin,tau
from scipy.ndimage import gaussian_filter,map_coordinates
NAME='lb-worn-doorstone'
W=1.264
D=.372
H=.114
L=.788
STATES=['near','room','distant']
def step(t):
    a=np.clip(t,.0,1.)
    return a*a*(3.-2.*a)
def boot(x,z):
    k=np.exp(-((x-.054+z*.171)/.346)**2)
    a=.764*k+.246*np.exp(-((x+.162+(z-.235)*.921)/.149)**2)
    return step((z-.043)/.389)*a
def sample(im,x,z):
    a=np.array(im.convert('RGB'),float)
    coords=np.vstack([z.ravel(),x.ravel()])*a.shape[0]/L
    w=np.column_stack([map_coordinates(a[:,:,k],coords,order=1,mode='grid-wrap')for k in range(3)])
    return w.reshape(x.shape+(3,))
A=512
B=256
ZOOM=389.
def xy(x,d):return V(.5*A+ZOOM*x,12.+ZOOM*d)
@lru_cache
def chart(wet):
    im,bump,orm=bedding()
    y,x=np.mgrid[:B,:A]+.5
    x=(x-.5*A)/ZOOM
    y=(y-12.)/ZOOM
    pat=sample(im,x+.322,y+.174)
    n=sample(bump,x+.322,y+.174)
    response=sample(orm,x+.322,y+.174)
    rng=np.random.default_rng(219933)
    def dust(s):
        q=gaussian_filter(rng.standard_normal(x.shape),s)
        return q/q.std()
    pore=dust(.472)
    sand=dust(1.36)
    earth=dust(4.49)
    flake=dust((5.622,1.163))
    broad=dust(8.9)
    wear=step(boot(x,y)*1.524+.067*pore+.061*sand+.04*earth)
    toe=step((y-.265-.021*earth-.011*sand)*8.171)
    melt=step((-.149+np.abs(x)-.153+.015*pore+.04*earth+.026*flake)*2.1)
    chip=step((2.74-np.abs(y-.363+.004*pore)*167.+1.127*flake)*.66)
    green=step(.735*earth+.71*flake+.347*pore-.314)*melt
    halo=step(.523*pore+.313*flake+.327*sand+.532*earth+.341*broad-.363)*melt
    grain=pat*(1.+.036*sand+.026*flake+.073*chip)[...,None]*V(.916,.942,1.015)
    grain=grain+(rgb('58624b')-grain)*.656*green[...,None]
    grain=grain+(rgb('b9ba94')-grain)*.659*halo[...,None]
    grain*=1.-(.107*wear+.089*melt)[...,None]
    n=n+(V(127.5,127.5,255.)-n)*(.636*wear)[...,None]
    response[:,:,1]=response[:,:,1]-.211*255.*wear+.044*255.*sand
    if wet:
        area=step(.874+.146*flake+.231*toe+.313*earth+.097*pore-.157*wear)
        grain*=1.-area[...,None]*.214
        response[:,:,1]*=1.-area*.677
    else:grain*=1.073
    def pack(c,T):
        a=Image.fromarray(np.clip(c,0.,255.).round().astype('u1'))
        if T!=A:a=a.resize((T,T//2),Image.Resampling.LANCZOS)
        return a.quantize(94 if T!=A else 132,dither=Image.Dither.NONE)
    return pack(grain,A),pack(n,256),pack(response,256)
def path(x,l):
    w=(abs(x)/(.5*W))**14
    chip=(.0018+.003*abs(cos(x*27.6))) if not l else .0014
    hollow=float(boot(x,D))
    m=.0066*hollow+.00093*abs(cos(x*17.73))
    z=D-.0107*w
    # Positive distance along the chart turns over both arrises.
    if l==0:
        return [(0.,0.,.582,'8a8072'),(D-.014-.016*w,0.,.514,'8b826e'),
            (z-.0032,.011,.488,'cbbca9'),
            (z,.083-m,.407,'e2d7ca'),
            (z-.0036,.096-m,.389,'fff4e2'),
            (z-.0114-chip,.104-m,.371,'f3e8d1'),
            (z-.0276,.1078-m,.346,'fff5e4'),
            (.202,H-.0031-.00371*float(boot(x,.202)),.202,'fff4e2'),
            (.039,H,.039,'fdede2'),(.0,H,.0,'d6caba')]
    if l==1:
        return [(0.,0.,.582,'988c7c'),(D-.016-.017*w,0.,.514,'ac9c83'),
            (z,.094-m,.393,'dbceb7'),(z-.019,.105-m,.356,'f3e9cf'),
            (.039,H,.039,'fff4e4'),(.0,H,.0,'d6cabc')]
    return [(0.,0.,.582,'7b7164'),(z,0.,.514,'766754'),(z,.089,.393,'9e8e74'),
        (z-.019,.105-m,.357,'aca080'),(.0,H,.0,'a1997e')]
def slab(l=0,wet=False):
    if l<2:
        pic,n,r=chart(wet)
        if l==1:
            pic=pic.convert('RGB').resize((160,80),Image.Resampling.LANCZOS).quantize(82,dither=Image.Dither.NONE)
            n=r=None
        a=Surface(paint=Pixels(pic),normal=n,orm=r,occlusion=r is not None,repeat=False,rough=.31 if wet else .693)
    else:a=Mesh(rough=.36 if wet else .727)
    if not l:u=[-.5,-.489,-.438,-.361,-.271,-.214,-.124,-.042,.048,.124,.221,.34,.417,.462,.49,.5]
    if l==1:u=[-.5,-.393,-.139,.066,.294,.46,.5]
    if l==2:u=[-.5,.019,.5]
    unitT=[1.,160./A,1./A][l]
    dark=.817 if l==2 and wet else 1.
    for pos,x in enumerate(np.array(u)*W):
        rec=path(x,l)
        m=len(rec)
        pts=np.stack([V(x,y,z)for z,y,d,col in rec])
        uv=np.stack([xy(x,d)*unitT for z,y,d,col in rec])
        col=np.stack([tint(c,dark)for z,y,d,c in rec])
        if pos in [0,len(u)-1]:
            flat=[xy(z-.206,.332-y)*unitT for z,y,d,c in rec]
            a.face(pts,col,(-X if not pos else X),uv=flat)
        if pos:
            for j in range(m):
                k=(j+1)%m
                q=[last[j],pts[j],pts[k],last[k]]
                normal=V(.0,pts[j,2]-pts[k,2],pts[k,1]-pts[j,1])
                if j==0 or j==m-1:
                    st=[xy(x,v)*unitT for x,v in zip([prev,x,x,prev],[.382,.382,.563,.563])]
                else:st=[ink[j],uv[j],uv[k],ink[k]]
                bevel=(1<=j<m-2) and j<(7 if not l else 3)
                a.face(q,[tones[j],col[j],col[k],tones[k]],normal,uv=st,smooth='roll'if bevel and not l else None)
        last=pts;prev=x;ink=uv;tones=col
    return a
def make(add):
    add('worn-doorstone','Worn doorstone','Architecture',
      'limestone threshold door sill porch garden entrance step rain wet dry stone worn',
      'A low outside tread with a hollow worn across the middle. Origin at the middle of the back edge at ground level. Height 114 mm at the door. Approach from +Z.',
      slab,(29.,32.),summary='Water runs off a rounded nose. Small shell marks, scratches and two bands of pale lichen share one stone surface.',
      states=[('room','From the gate','A light tread with a faceted front.',lambda:slab(1)),
              ('distant','From across the street','Simple edge in vertex colour.',lambda:slab(2)),
              ('wet','After rain','Polished in the middle. The exposed edges darken.',lambda:slab(0,True)),
              ('wet-room','Wet, from the gate','A darker stone with a damp sheen.',lambda:slab(1,True)),
              ('wet-distant','Wet, across the street','Wet facet in vertex colour.',lambda:slab(2,True))])
