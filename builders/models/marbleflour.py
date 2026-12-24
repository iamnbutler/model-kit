"""Burnished lime and marble flour.

Skim successive crescents across a rough base. A steel float lightly
polishes the ridges and leaves hollows in the grain. All brush fields
are periodic in both axes. The damp state meets a skirting board.
"""
from mesh import Mesh,V,X,Y,Z,unit,rgb,uvbox
from finish import Surface,Pixels,normals,matte
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from functools import lru_cache
import numpy as np
from math import pi,tau
SIZE=.569
N=768
NAME='lb-sage-skim'
def step(x):
    t=x.clip(.0,1.)
    return t*t*(3.-2.*t)
def fibre(shape,dev,gen):
    if np.isscalar(dev):scale=[dev,dev]
    else:scale=dev
    h,w=[max(4,round(n/max(.423*k,1.)))for n,k in zip(shape,scale)]
    e=gen.standard_normal((h,w),dtype='f')
    k=np.maximum(.0,np.asarray(scale)*[h,w]/np.asarray(shape))
    n=gaussian_filter(e,k,mode='wrap')
    if (h,w)!=tuple(shape):
        y,x=np.mgrid[:shape[0],:shape[1]]
        n=map_coordinates(n,[y*h/shape[0],x*w/shape[1]],order=3,mode='grid-wrap')
    return (n-n.mean())/n.std()
def stroke(q):
    z=np.zeros((N,N),dtype='f')
    for j in range(181):
        # Put the curved edge of each float in a local square.
        a,h=q.uniform(18.,126.),q.uniform(4.,24.)
        theta=q.choice([.627,.291,1.195,.96])+.156*q.normal()
        d=(N//2) if a>N*.41 else int(np.ceil(a+h*1.163))
        y,x=np.mgrid[-d:d,-d:d]
        p=x*np.cos(theta)-y*np.sin(theta)
        t=(x*np.sin(theta)+y*np.cos(theta)-q.uniform(.04,.12)*p*p/a)/h
        active=np.clip(1.-(p/a)**2,.0,1.)
        low=step((1.-abs(t))/.59)*active
        line=np.exp(-np.square((t-.017)*h/1.667))*active
        height=-q.uniform(.027,.081)*line+q.uniform(.014,.193)*low
        iy=(y+q.integers(0,N))%N
        ix=(x+q.integers(0,N))%N
        z[iy,ix]=z[iy,ix]*(1.-.486*low)+height
    return z
@lru_cache
def base():
    q=np.random.default_rng(26594)
    grid=(N,N)
    y,x=np.mgrid[:N,:N].astype('f')
    def fuzz(n):return fibre(grid,n,q)
    brush=stroke(q)
    lifted=map_coordinates(brush,[y+2.*fuzz(13.)+.34*fuzz(2.),x+1.428*fuzz(21.)+.21*fuzz(.94)],order=1,mode='grid-wrap')
    coarse=fuzz(52.)
    mid=fuzz(12.)
    fine=fuzz(2.3)
    grit=fuzz(.48)
    air=fuzz(1.22)
    smooth=step(.43+.43*lifted/.151+.14*fine)
    dust=step((.621*air+.233*grit-.226*fine-1.008)*1.88)
    scratched=step((fuzz((1.25,.52))+.33*mid-1.8)*1.3)
    rough=(.872-.169*smooth+.027*grit+.031*fine+.093*dust)
    # Height in mm. Vary both hue and value across the lime.
    z=(.076*air+.042*fine+.052*grit)*(1.-.577*smooth)+.087*mid+lifted-.348*dust-.181*scratched
    tone=(4.16*coarse+2.924*mid+1.76*fine-9.47*dust-.884*grit+2.79*smooth-9.427*scratched)
    sage=step(.316+.278*fuzz(32.)+.163*mid)
    paint=np.array([177.,173.,147.],dtype='f')+sage[...,None]*[-11.,-6.,-4.]+tone[...,None]
    return paint,z,rough,smooth
def compress(a,k):
    return Image.fromarray(a.clip(0.,255.).round().astype('u1')).quantize(k,dither=Image.Dither.NONE)
def reduce(a,n):
    return np.array(Image.fromarray(np.float32(a)).resize((n,n),Image.Resampling.LANCZOS))
@lru_cache
def sheets(damp,l):
    c,z,r,g=base()
    if damp:
        q=np.random.default_rng(52937)
        y,x=np.mgrid[:N,:N]
        def fuzz(k):return fibre(y.shape,k,q)
        m=step((y/N-.768+.061*fuzz(36.)+.031*fuzz(17.)+.008*fuzz(2.9))/.118)
        m=step(m*(1.124+.071*fuzz((31.,3.71)))+.031*fuzz(2.1))
        c=c*(1.-m[...,None]*[.416,.374,.319])
        r=r*(1.-.444*m)
        z=z-.034*m
    size=[N,160,48][l]
    col=compress(np.stack([reduce(a,size)for a in c.transpose(2,0,1)],axis=-1),[51,36,21][l])
    if l:return col,None,None
    orm=matte((reduce(r,N//4).clip(.484,.953)*23.).round()/23.)
    norm=normals(z*.001,SIZE/N,.576,True).convert('RGB')
    norm=compress(np.asarray(norm.resize((N//2,N//2),Image.Resampling.LANCZOS)),64)
    return col,norm,orm
def coat(damp=False,l=0):
    col,normal,orm=sheets(damp,l)
    m=Surface(rough=.785 if not damp else .652,paint=Pixels(col),normal=normal,
         orm=orm,repeat=True,relief=1.058)
    m.plane(np.zeros(3),SIZE,SIZE,'ffffff',normal=Z,right=X,uv=uvbox(0,0,*col.size))
    return m
def make(add):
    add('sage-skim','Sage skim coat','Architecture',
          'lime marble mineral wall plaster texture float pale burnished interior plasterwork green sage damp finish',
          'A fine plaster finish with short marks from the float. One 569 mm square, facing +Z with the pivot in the centre. Tile the dry coat in either direction.',
          coat,(9.,14.),base=('dry','Dry'),summary='Use in front of a wall or as its inner face. Set adjacent origins 569 mm apart. The damp version repeats along X at floor level.',
          states=[('room','Across the room','Pale wash with a reduced sheet of colour.',lambda:coat(False,1)),
                  ('distant','Distance','A small tile for the opposite lane.',lambda:coat(False,2)),
                  ('damp','Rising damp','The bottom fifth darkens near the floor. Set the centre 284.5 mm above the floor.',lambda:coat(True)),
                  ('damp-room','Damp at room scale','A small water stain in the colour layer.',lambda:coat(True,1))])
