"""Alder-grey timbers, an old zinc dress and rusted nail heads.
Keep real grain scale along a sloping cap, a post and a stretcher.
Re-use the oak fields in coopers, with a weathered green-grey cast.
"""
from coopers import family,compress,ease,field
from mesh import V,rgb,unit,mix
from finish import Surface,Pixels,normals,matte
from functools import lru_cache
from scipy.ndimage import gaussian_filter
from PIL import Image
import numpy as np
N=512
SIZES=[512,160,64]
# The final band is divided into returns, heads, four paint colours.
@lru_cache
def weather():
    pigment,h,m=(v.copy()for v in family())
    y,x=np.mgrid[:N,:N]+.5
    def w(seed,s0,s1,s2=0.,s3=0.):
        settings=[(s0,s1,.744)]
        if s2:settings.append((s2,s3,.366))
        return field(x,y,seed,settings)
    grit=w(903,.94,1.367,2.3,2.16)
    rain=w(245,1.86,19.,.568,11.)
    fleck=w(313,3.5,2.77,11.,9.36)
    haze=w(6671,21.,33.,4.3,6.13)
    pale=ease(fleck+.477*rain+.13*grit,1.091,2.526)
    dark=ease(rain+.611*haze+.277*grit+.109*fleck,1.314,2.484)
    medium=ease(.43*grit+.656*rain-.711*fleck+.161*haze,-2.551,1.789)
    v=pigment@[.28,.59,.13]
    pigment=mix(pigment,v[...,None]*V(1.078,.989,.877),.576)
    pigment=pigment*(.919+.09*medium-.23*dark+.022*grit)[...,None]
    pigment=mix(pigment,rgb('b5b6a1'),.392*pale[...,None])
    # Preserve a slight green stain at the edges. The darker paint
    # of the lintel and the backs of the boards is vertex tint.
    moss=ease(haze+.617*grit+.427*fleck,1.36,2.783)
    pigment=mix(pigment,rgb('60705a'),.661*moss[...,None])
    # Zinc slopes down the page, with rusty rainwater at the return.
    zinc=(y>=395.)&(y<=480.)
    strip=ease(abs(y-436.),29.,38.)
    rust=ease(fleck+.693*grit+.758*rain+strip*1.014,1.398,2.623)
    shine=.951+.073*haze+.056*rain+.055*grit+.086*fleck-.13*dark
    metal=mix(rgb('6b7d7c')*shine[...,None],rgb('9cb6aa'),.588*pale[...,None])
    metal=mix(metal,rgb('854b2a'),rust[...,None]*.812)
    pigment[zinc]=metal[zinc]
    h[zinc]=(.000204*grit+.000116*rain-.00049*rust+.000348*pale)[zinc]
    m[zinc]=np.stack([1.-.216*rust,.394+.221*rust+.037*grit+.046*haze,.582-.447*rust-.218*pale],2)[zinc]
    ends=y>480.
    pigment[ends]=(rgb('f0e7d8')*(.936+.083*grit+.094*fleck)[...,None])[ends]
    h[ends]=(.000264*grit+.00032*rain)[ends]
    m[ends]=V(1.,.643,.0)
    m[ends&(x>256.)]=V(.981,.428,.75)
    return pigment,np.asarray(h),m.clip(.0,1.)
def shrink(pic,s,levels):
    return pic.convert('RGB').resize((s,s),Image.Resampling.LANCZOS).quantize(levels,dither=Image.Dither.NONE)
@lru_cache
def pages(level):
    a,h,m=weather()
    pic=shrink(Image.fromarray(np.clip(a,0.,255.).round().astype('u1')),SIZES[level],[148,90,52][level])
    if level:return pic,None,None
    n=shrink(normals(h,.001794,.606,False),256,80)
    packed=shrink(matte(m[:,:,1],m[:,:,0],m[:,:,2]),256,68)
    return pic,n,packed
def foundation(level):
    a,b,c=pages(level)
    return Surface(paint=Pixels(a),normal=b,orm=c,occlusion=c is not None,rough=.663,repeat=False)
def stretch(index,length,level):
    if index>=24:
        return (292. if index>24 else 43.,486.,179.,21.)
    if index>=16:
        return (7.,402.,495.,68.)
    low=64.*(index%8)+5.
    height=min([356.,350.,345.][level],max(52.,length*.651))
    y=12.+(.19+.279*(index%3))*(361.-height)
    return low,y,54.,height
