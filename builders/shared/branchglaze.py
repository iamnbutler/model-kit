"""Pearlware wash, two underglaze impressions and a gilded edge.

Paint with two masks. A slight bleed and a dark rim suggest pigment
on damp slip. Keep diffuse colour independent of studio illumination.
Tangent normals, roughness and partial metal draw the fine curves.
"""
from boughform import *
from finish import Surface,Pixels,matte,normals
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter
import cobaltbow as strokes
SIZE=[(1136,448),(608,202)]
TILE=[
    dict(side=(16,12,1104,228),bill=(16,255,264,178),grip=(307,255,181,178),line=(524,257,144,27),
      blue=(530,323,91,64),gold=(656,323,93,64),cream=(808,323,118,75),biscuit=(959,323,106,75),wash=(812,253,251,42)),
    dict(lid=(16,12,576,112),line=(19,150,144,27),blue=(189,149,73,31),gold=(289,149,64,31),
         cream=(384,149,72,31),biscuit=(488,149,80,31))]
PLAIN=np.array([248.,243.,232.])
FALLOW=np.array([219.,197.,165.])
GROUND=np.array([11.,49.,102.])
BLUE=np.array([8.,33.,78.])
OR=np.array([232.,184.,109.])
CAMEL=np.array([186.,121.,49.])
def tint(a,b,t):
    return a+(b-a)*np.clip(t,.0,1.)[...,None]
def grain(a,scale):
    d=gaussian_filter(a,scale)
    return d/max(d.std(),.00001)
@lru_cache
def sheet(cap=False):
    shape=SIZE[cap]
    w,h=shape
    ink=np.zeros((h,w))
    gold=ink.copy();foot=ink.copy();wash=ink.copy()
    for section,(x,y,u,v)in TILE[cap].items():
        dst=(slice(y-7,y+v+7),slice(x-7,x+u+7))
        if section in ('cream','biscuit','blue','gold','wash'):
            if section=='blue':ink[dst]=.923
            if section=='gold':gold[dst]=1.
            if section=='biscuit':foot[dst]=1.
            if section=='wash':wash[dst]=1.
        else:
            paint=dict(side=strokes.main,lid=strokes.bonnet,bill=strokes.pour,grip=strokes.strip,line=strokes.yarn)
            a,b=paint[section]()
            for m,j in [(ink,a),(gold,b)]:
                assert j.size==(u,v)
                m[dst]=np.pad(np.asarray(j,float)/255.,7,mode='edge')
    t=np.random.default_rng(413 if cap else 2127).standard_normal((h,w))
    detail=grain(t,(.973,.681))
    tooth=grain(t,(2.316,3.195))
    fibre=grain(t,(1.138,6.71))
    bark=grain(t,(.41,.0))
    stone=grain(t,(13.72,11.36))
    # A very fine pooling at the lower edge of a brushstroke, and a
    # second, much weaker colour around the core. Avoid black outlines.
    bleed=gaussian_filter(ink,1.027)
    rim=maximum_filter(ink,3)-bleed
    strength=np.clip(.965*ink+.116*bleed+.0746*rim,.0,1.)
    co=np.clip(strength*(.963+.0361*detail+.0384*tooth+.0143*bark+.037*fibre),.0,1.)
    co=co**.831
    pigment=tint(GROUND,BLUE,.376+.27*tooth+.141*detail+.127*bark)
    cobalt=tint(PLAIN,pigment,np.minimum(1.,co*1.051))
    # Preserve mottling in the stroke. Keep the bare slip calm.
    # A steady field also compresses well in the game atlas.
    cobalt+=(.319*stone+.215*tooth+.088*detail+.441*co*bark-.944*wash)[:,:,None]
    spark=tint(OR,CAMEL,.237-.091*detail-.109*stone-.058*bark)
    metal=gold*(.841+.0376*detail+.067*tooth)
    rgb=tint(tint(cobalt,FALLOW,foot*.871),spark,gold)
    rough=np.clip(.207+.092*foot+.017*co-.0316*gold+.0152*fibre+.014*tooth+.011*detail,.139,.396)
    height=.017*co+.041*gold+.00273*tooth+.00223*detail+.000524*bark
    return np.clip(rgb,.0,255.),rough,height,metal
@lru_cache
def maps(l,cap):
    rgb,rough,h,metal=sheet(cap)
    sc=[1.,.5,.25][l]
    src=Image.fromarray(np.rint(rgb).astype('u1'))
    def reduce(image,n):
        if sc!=1.:
            dest=tuple(round(u*sc)for u in image.size)
            image=image.convert('RGB').resize(dest,Image.Resampling.LANCZOS)
        return image.quantize(n,dither=Image.Dither.NONE)
    photo=reduce(src,[157,102,49][l])
    # The normal and surface maps vary slowly compared with the
    # illustration. Keep their sampling charts registered while
    # cutting both resolutions. Quantise after reducing.
    def small(pic,colours,n):
        size=tuple(round(q*n)for q in src.size)
        return pic.convert('RGB').resize(size,Image.Resampling.BOX).quantize(colours,dither=Image.Dither.NONE)
    glaze=small(matte(rough,metal=metal),[28,20,14][l],sc*.5)
    normal=small(normals(h,.378,.57,False),42,.5) if not l else None
    boxes={k:np.array(v,float)*[photo.width/src.width,photo.height/src.height,photo.width/src.width,photo.height/src.height]
          for k,v in TILE[cap].items()}
    return photo,glaze,normal,boxes
def material(l,top):
    image,orm,norm,boxes=maps(l,top)
    pot=Surface(rough=.224,paint=Pixels(image),orm=orm,normal=norm,relief=.91,repeat=False)
    return (cover(l)if top else body(l)).into(pot,boxes)
