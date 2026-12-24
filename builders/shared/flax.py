"""The same unbleached flax on a roll, a cushion or a thrown cloth.
Thread relief is in tangent space. All edge wrinkles are in the surface.
"""
from closework import plane_field,fabric_orm
from pavers import Ground,Pixels,cloud,ramp,normals
from floors import quantise
from mesh import *
@lru_cache
def slub():
    size=384
    rng=np.random.default_rng(9293)
    y,x=np.mgrid[:size,:size]+.5
    # Rough spun thread, with a slub where the fibres meet.
    r=plane_field(size,634,[(.445,.64,5.56),(.415,2.23,28.1),(.486,6.5,34.78)])
    s=plane_field(size,401,[(.455,3.66,.496),(.532,13.1,1.77),(.398,36.7,6.021)])
    warp=plane_field(size,443,[(.342,2.78,.48),(.814,13.,.41),(.253,36,1.33)])
    weft=plane_field(size,781,[(.547,.63,4.99),(.771,.34,18.1),(.199,1.41,36.1)])
    fuzz=cloud(size,411,[(.744,.37),(.449,1.419),(.31,5.1),(.563,18.1)])
    u=(x+.472*s)/4
    v=(y+.41*r)/4
    i=np.floor(u).astype(int)%96
    j=np.floor(v).astype(int)%96
    a=(u%1-.5)/(rng.uniform(.411,.525,96)[i]+.039*warp)
    b=(v%1-.5)/(rng.uniform(.406,.535,96)[j]+.041*weft)
    twist=(i+j)%2
    wx=(1.-np.clip(a*a,0,1))**.453
    wy=(1.-np.clip(b*b,0,1))**.41
    height=np.maximum(wx*(.76+.236*twist),wy*(.8+.208*(1-twist)))
    weft_colour=.047*weft+.043*rng.normal(size=96)[j]
    warp_colour=.046*warp+.053*rng.normal(size=96)[i]
    main=wx+wy
    dye=(wx*warp_colour+wy*weft_colour)/np.maximum(.072,main)
    contrast=.284*(height-.748)+dye+.038*fuzz
    nap=.000264*height+.000052*fuzz+.000052*dye
    return contrast,nap,fuzz,u,v
@lru_cache
def linen(tone='eadcc5',style='plain'):
    d,z,f,u,v=slub()
    body=rgb(tone)
    vcolor=body*(1+d[:,:,None])
    if style=='ticking':
        dist=abs((v+48)%96-48)
        # Ticking stripes run lengthways. Two single tracer threads follow
        # a heavier, double-woven wale, with undyed thread between.
        wash=(1-ramp(dist,3.23,4.22))*.798
        wash+=.494*(1-ramp(abs(dist-8.5),.3,.84))
        wash+=.529*(1-ramp(abs(dist-15.5),.525,1.19))
        vcolor+=(rgb('615b50')-body)*(wash*(1.+d*.34))[:,:,None]
    elif style=='damask':
        # Tiny alternating diamonds in the direction of the fall.
        a,b=(u+v)/8,(u-v)/8
        k=(np.floor(a)+np.floor(b))%2
        stripe=.038*np.cos(tau*(a*.18))+.029*(k-.5)
        vcolor+=stripe[:,:,None]*body
        z=z+.000057*k
    elif style=='twill':
        line=np.sin(tau*(u+.67*v)/8)
        vcolor+=line[:,:,None]*body*.021
        z=z+line*.000037
    return quantise(vcolor),normals(z,pixel=.146/384,sigma=.684),fabric_orm(.846-.017*f,.968+d*.057)

@lru_cache
def yarn(tone,style,level):
    col,norm,orm=linen(tone,style)
    if level==1:
        col=col.convert('RGB').resize((192,192),Image.Resampling.LANCZOS).quantize(97,dither=Image.Dither.NONE)
        norm=orm=None
    return Pixels(col),norm,orm
def cloth(level=0,style='plain',tone='ebdfcf',both=False):
    if level>=2:
        m=Mesh(rough=.836,both=both)
        m.base=tone
        m.density=1.
    else:
        col,norm,orm=yarn(tone,style,level)
        m=Ground(paint=col,normal=norm,orm=orm,rough=.833,both=both,occlusion=orm is not None)
        m.base='ffffff'
        m.density=col.image().width/.146
    m.level=level
    return m
