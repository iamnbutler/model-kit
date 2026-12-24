"""A trim sheet for small garden walls.

The two courses repeat every 1464 mm. The two faces use different
bonds. The capstones have their own bed and fascia on the same sheet.
Chisel strokes, mortar, uncut pockets and colonies of lichen share
one relief field. All measures except texels are in metres.
"""
from closework import *
from math import tau
from functools import lru_cache
TEXELS=512
LENGTH=1.464
GRAIN=LENGTH/TEXELS
DEPTH=.452
FIELD=.352
LEVEL=.474
RANGE=[
 ( .0, .352,130.,8.),
 ( .0, .352,265.,143.),
 (.352,.474,322.,280.),
 (-.226,.226,339.,497.),
]
def strip(index,y):
    a,b,low,high=RANGE[index]
    return low+(y-a)*(high-low)/(b-a)

def band(x,half=256.,phase=0.):
    return np.abs((x+phase+.5*half)%half-.5*half)
def chips(x,runs):
    q=x%512.
    index=np.searchsorted(runs,q,'right')
    values=[0.,*runs,512.]
    cut=np.asarray(values)
    dist=np.minimum(abs(q-cut[index]),abs(q-cut[index+1]))
    return dist,index
def wash(img,shade,weight):
    return img+(rgb(shade)-img)*np.clip(weight,0.,1.)[...,None]
def noise0(seed,*pairs):
    return cloud(512,seed,list(pairs))
@lru_cache
def parcel():
    n=TEXELS
    y,x=np.mgrid[:n,:n]+.5
    area=np.searchsorted([136.,273.,330.],y)
    wall=area<2
    ledge=area==2
    # Weather and deposits have quite different length scales.
    wind=noise0(7542,(.679,36.),(.526,17.),(.442,8.1),(.25,2.62))
    seam=noise0(532,(.385,21.),(.512,9.3),(.42,3.7),(.553,.893),(.27,.456))
    crust=noise0(912,(.391,2.18),(.372,.98),(.342,.424))
    grain=noise0(922,(.632,.41),(.321,.86),(.18,2.8))
    fig=noise0(7753,(.65,43.),(.47,15.8),(.49,3.1),(.3,1.1))
    mottled=noise0(1213,(.81,11.),(.66,3.8),(.52,.75),(.36,.56))
    drip=plane_field(n,115,[(.46,1.73,6.55),(.612,3.1,13.1),(.374,7.7,21.)])
    shale=plane_field(n,576,[(.55,34.,4.9),(.418,12.,2.6),(.452,3.8,.83),(.452,1.,.57)])
    sy=np.where(area==1,y-135.,y)
    # Two beds and a narrow levelling course at the top.
    horiz=sy+1.26*wind+.398*grain+.51*seam
    row=np.searchsorted([20.,74.],horiz)
    v=np.minimum(np.abs(horiz-20.),np.abs(horiz-74.))
    d=band(x,.5*n)+.12*seam
    c=np.ones_like(x)
    rng=np.random.default_rng(93515)
    for i,rules in enumerate([
      ([138.,365.],[49.,188.,273.,416.],[171.,322.,471.]),
      ([193.,411.],[145.,316.,433.],[75.,183.,274.,407.])]):
        for k,cuts in enumerate(rules):
            q=x+seam*.954+.44*crust+.234*grain+.34*shale
            dx,id=chips(q,cuts)
            variation=rng.uniform(.815,1.111,len(cuts)+1)
            test=(area==i)&(row==k)
            dd=np.minimum(dx,v)
            d[test]=dd[test]
            c[test]=variation[id][test]
    # A worn edge, then a thin seam below it. Deepest mortar is dark,
    # pale grit catches just above this in the receding lime.
    broken=d-.862*np.maximum(0.,.84*crust+.51*mottled+.357*wind-.21)
    joint=1.-ramp(broken,1.14,2.932)
    arris=1.-ramp(broken,1.33,5.713)
    pits=ramp(.59*grain-.63*crust+.418*shale+.46*fig,1.46,2.35)
    salt=ramp(.68*crust+.42*seam-.55*wind,1.12,2.24)
    tooling=(np.cos(tau*(x*.14-y*.141)+seam*.684)+1.)*.5
    tool=ramp(tooling,.736,1.)*ramp(shale+.46*crust,-.12,.65)
    # The bottom of the wall darkens. Spot growth is strongest on
    # colder edges or where an open joint traps moisture.
    soil=ramp(sy+wind*8.+mottled*4.1,86.,146.)*wall
    white=ramp(1.07*fig+.443*grain+.613*seam-.284*mottled,1.668,2.133)
    lichen0=.777*mottled+.53*wind+.471*crust+.36*drip+.191*grain+.542*soil+.225*arris
    colonies=ramp(lichen0,1.821,2.084)
    rind=colonies*(1-ramp(lichen0,2.084,2.372))
    stain=ramp(drip-.41*shale+.29*wind,.63,1.613)*(wall|ledge)
    value=ramp(.526*wind+.642*shale+.332*crust-.132*seam,-1.48,1.71)
    img=rgb('ae8a65')+(rgb('e0cdab')-rgb('ae8a65'))*value[...,None]
    img*=c[...,None]
    img=wash(img,'b97b51',ramp(.64*wind+.51*shale+.192*crust,.41,1.721)*.393)
    img=wash(img,'e7d6b7',.35*white+.15*tool)
    img=wash(img,'986644',.274*stain)
    img=wash(img,'6e6550',.227*soil+.141*arris)
    img=wash(img,'89725d',.796*joint)
    img=wash(img,'766735',.518*colonies)
    img=wash(img,'d1c878',.555*rind)
    color=1.+grain*.034+shale*.032+crust*.017+drip*.021-.212*pits+.052*salt-.069*tool-.131*joint-.112*arris
    img*=color[...,None]
    height=.00141*wind+.000716*shale+.00039*seam+.000345*crust+.000194*grain
    height+=.00041*salt-.00124*pits-.00031*tool-.0067*joint-.0051*arris+.0007*rind+.00046*colonies
    rough=np.clip(.721+grain*.052+(.62*crust-.57*wind)*.057+.109*joint+.075*colonies+.042*soil,.42,.97)
    ao=np.clip(1.-.127*pits-.281*joint-.146*arris-.049*soil,0.,1.)
    return quantise(img),normals(height,GRAIN,sigma=.517),fabric_orm(rough,ao)
def masonry(l):
    base,n,orm=parcel()
    if l:
        t=256 if l==1 else 128
        base=base.convert('RGB').resize((t,t),Image.Resampling.LANCZOS).quantize(140,dither=Image.Dither.NONE)
        n=orm=None
    m=Ground(paint=Pixels(base),normal=n,orm=orm,occlusion=orm is not None,rough=.806,ao=.064 if not l else 0.)
    m.tile=base.width/512.
    return m
