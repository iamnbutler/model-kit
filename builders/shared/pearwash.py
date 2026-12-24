"""A small bark repeat with cool streaks of lichen and raised scales.

The long cracks share their height field with the albedo. The sides
of the branch collars have their own UV chart. Young shoots keep
their warmer vertex colour when the distant version loses the map.
"""
from finish import Pixels,Surface,normals,matte
from mesh import Mesh,V,rgb
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
import numpy as np
from functools import lru_cache
SIZE=(192,384)
def sat(t):return np.clip(t,0.,1.)
def step(t):
    q=sat(t)
    return q*q*(3.-2.*q)
def mix(a,b,t):return a+(b-a)*t[...,None]
def quantize(q,n):
    return Image.fromarray(q.clip(0.,255.).round().astype('u1')).quantize(n,dither=Image.Dither.NONE)
@lru_cache
def stain():
    w,h=SIZE
    y,x=np.mgrid[:h,:w]
    rand=np.random.default_rng(900876)
    def grain(dx,dy=None):
        a=gaussian_filter(rand.normal(size=x.shape),(dy or dx,dx),mode='wrap')
        return a/a.std()
    patch=grain(4.71,6.12)
    wet=grain(14.3,23.4)
    charcoal=grain(1.16,4.482)
    dust=grain(.589)
    speck=grain(.731,1.142)
    u=x+grain(3.1,16.41)*1.951+.646*grain(1.282,7.43)
    v=y+grain(5.21,13.72)*4.381+1.617*grain(2.46,4.34)
    def warp(dx,dy):
        return map_coordinates(grain(dx,dy),[v,u],mode='grid-wrap',order=1)
    scales=warp(2.167,14.11)
    track=warp(1.076,9.417)
    water=warp(6.,17.6)
    groove=step((.769*scales+.542*track+.479*charcoal+.161*dust-1.054)*1.845)
    crack=step((track+.439*charcoal+.279*speck-1.149)*1.484)
    lichen=step((patch+.527*wet+.339*charcoal+.41*dust-.681)*1.828)
    pale=step((-.346*charcoal+.417*speck-.234*water-.233*dust-.452)*2.4)
    dry=step((wet-.573*scales+.386*patch+.116*speck-.532)*1.2)
    val=.957+.093*water+.046*scales+.031*patch+.14*dry+.062*track+.081*speck+.041*dust
    oak=rgb('857b7b')*val[...,None]
    oak=mix(oak,rgb('bbada2'),.389*pale)
    oak=mix(oak,rgb('393438'),.76*groove+.171*crack)
    coat=rgb('acbba0')*(.912+.148*speck+.163*dry)[...,None]
    oak=mix(oak,coat,lichen*.878)
    depth=.423*scales+.267*track+.173*charcoal+.116*speck+.038*dust+.289*lichen-1.332*groove-.47*crack
    color=quantize(oak,81)
    n=normals(depth,1.003,.732,True).convert('RGB')
    return color,n.resize((128,256),Image.Resampling.LANCZOS).quantize(59,dither=Image.Dither.NONE)
def surface(l):
    if l>=2:return Mesh(rough=.793,ao=.0)
    a,b=stain()
    if l:a,b=a.convert('RGB').resize((64,128),Image.Resampling.LANCZOS).quantize(48,dither=Image.Dither.NONE),None
    return Surface(paint=Pixels(a),normal=b,rough=.724,repeat=True,relief=.865)
