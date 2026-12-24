"""The soft oak and hammered iron share three channels of relief.
Wrap only in U, parallel to the grain. Two unused strips separate the
materials in the early mip levels."""
from finish import *
from pinework import aged
from PIL import Image
from scipy.ndimage import gaussian_filter
from functools import lru_cache
@lru_cache
def atlas():
    w=384
    A,N,P=[np.array(im.convert('RGB').resize((w,w),Image.Resampling.LANCZOS)).astype(float)for im in aged()]
    rng=np.random.default_rng(1882)
    def noise(s):
        a=gaussian_filter(rng.standard_normal((80,w)),s,mode='wrap')
        return a/np.std(a)
    wide=noise(6.)
    small=noise(.91)
    dust=noise(.34)
    divot=np.zeros_like(small)
    y,x=np.mgrid[:80,:w]+.5
    for i in range(93):
        r=rng.uniform(2.2,11.)
        v=rng.uniform(0.,80);u=rng.uniform(0.,w)
        d=np.sqrt(((y-v)*1.18)**2+(((x-u+w*.5)%w)-w*.5)**2)
        divot+=np.maximum(1.-(d/r)**2,0.)**2
    bloom=np.clip((wide+.71*small+.32*dust-1.477)*.672,0.,1.)
    z=V(178,185,189)+wide[...,None]*7.31+small[...,None]*15.+dust[...,None]*9.
    z+=V(23.,-32.,-58.)*bloom[...,None]-divot[...,None]*13.6
    dx=.000043*small+.000071*wide-.00035*divot+.000037*dust
    nm=normals(dx,.00082,.741)
    orm=np.dstack([.997-np.minimum(.27,.091*divot),.448+.039*small+.224*bloom,.82-.073*divot-.644*bloom])
    A[-80:]=z
    N[-80:]=np.asarray(nm.convert('RGB'))
    P[:304,:,2]=0.
    P[-80:]=255.*orm
    def indexed(v,n):
        return Image.fromarray(v.round().clip(0.,255.).astype('uint8')).quantize(n,dither=Image.Dither.NONE)
    return indexed(A,220),indexed(N,194),indexed(P[::2,::2],152)
def blank(l):
    if l==2:m=Mesh(rough=.69,ao=.128);m.tile=1;return m
    a,n,p=atlas()
    if l:
        a=a.convert('RGB').resize((128,128),Image.Resampling.LANCZOS).quantize(113,dither=Image.Dither.NONE)
        n=p=None
    m=Surface(paint=Pixels(a),normal=n,orm=p,rough=.657,occlusion=p is not None)
    m.tile=a.width
    return m
def dress(m,l):
    for pts,c,uv,n,s,_ in m.faces:
        metal=pts[:,1].max()<.14
        if l==2:
            c[:]=c*(V(.69,.71,.731)if metal else V(.638,.473,.333))
            continue
        if np.ptp(uv)<1.e-8 or metal:
            # Straight laterals along the moulding. The side of the nut,
            # the end grain on a dowel and the uneven peened head.
            major=np.argmax(abs(s));i,j=[(2,1),(0,2),(0,1)][major]
            uv[:]=pts[:,[i,j]]*m.tile/.313
        v=uv[:,1]/m.tile
        width=max(np.ptp(v),1.e-5)
        if metal:
            v=344./384+(v-v.mean())*min(.433,.129/width)
            v+=max(.83-np.min(v),.0)+min(.961-np.max(v),.0)
        else:
            a=(v.min()*.869)%1.
            # Keep the start and pitch of adjacent stopped chamfers
            # identical where their width changes at the two stops.
            if width<.698:v=.046+a*.147+(v-v.min())*.788
            else:v=.039+a*(.717-min(width*.791,.717))+(v-v.min())*min(.791,.717/width)
        uv[:,1]=m.tile*v
        assert v.min()>0 and v.max()<1.,(v.min(),v.max())
    return m
