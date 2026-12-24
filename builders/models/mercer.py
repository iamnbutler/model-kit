"""Small reel of button silk on a turned maple core. Wood and fibre
have different highlights. The two directions of winding form a herringbone.
"""
from closework import *
from metalpress import pressing

@lru_cache
def wind():
    h,w=216,256
    y,x=np.mgrid[:h,:w]+.5
    noise=np.random.default_rng(517)
    raw=noise.normal(size=(h,w))
    # cross wound thread passes back and forth twice per turn.
    lay=1.09*np.cos(x*tau*3/w)+.731*np.sin(tau*5*x/w+y*.053)
    faint=gaussian_filter(raw,(.444,5.3),mode='wrap')*7.2
    minor=gaussian_filter(raw,(2.1,9.4),mode='wrap')*20.
    step=(y+.32*lay)*.422
    weft=step+np.sin(x*tau*3/w+.22*y)*(1.1+.36*minor)
    woof=step+.78*np.sin(-x*tau*2/w+.157*y)
    f=(np.cos(weft*tau)+np.cos(woof*tau)+np.cos(step*tau))*.39
    slope=x/256.
    for i,(a,b) in enumerate([(34.1,33.27),(101.,-18.71),(41.,17.89),(127.4,-9.662),(15.9,-3.8)]):
        d=abs(y-a-b*np.sin((slope+i*.1)*tau))
        band=1.-ramp(d,.312,1.144)
        f=f*(1.-band)+band*1.27
    # wool catch-light and intermittent loose turns
    albedo=(1.+.121*f+.057*faint+.127*minor+.043*raw)[:,:,None]*rgb('282432')
    rough=.409+.055*faint+.046*minor-.083*f
    z=.000098*f+.000024*faint+.000044*minor
    ao=.922+.074*f
    # MAPLE END MAPS, including enough padding for mip maps.
    cap=y>=138
    s=(x+29.)/38.+.361*np.cos((y+1.8)*.023)
    t=(y-149.)/24.+.178*np.sin((x+125.)*.027)
    r=1.21*np.sqrt(4.*s*s+.344*t*t)+.046*np.sin(.43*y+.87*s)
    pulp=gaussian_filter(raw,(2.85,.45),mode='wrap')*4.96
    ear=np.sin(r*tau*1.86)
    z[cap]=(.000042*ear+.000012*raw+.000022*pulp)[cap]
    albedo[cap]=(rgb('bd8556')*(1.+.073*ear+.045*pulp+.027*raw+.067*np.sin(t*4.+s*5.))[...,None])[cap]
    rough[cap]=(.45-.048*ear+.027*pulp+.036*raw)[cap]
    ao[cap]=(.951+.043*ear)[cap]
    n=normals(z,pixel=.029/124,sigma=.453,wrap=True)
    return quantise(albedo),n,fabric_orm(rough,ao)

def reel(level=0):
    if not level:
        image,normal,orm=wind()
        m=Surface(paint=Pixels(image),normal=normal,orm=orm,occlusion=True,relief=1.153,ao=.0051)
    else:m=Mesh(rough=.45,ao=.0041)
    if not level:wood,heel,hole,band,hilt='fff8e9','f3e5d4','895949','fffdfa','b6abb1'
    else:wood,heel,hole,band,hilt='c18953','a8693b','5f392b','26212b','151317'
    # From bore across bottom to wound cylinder and then across top.
    rows=[(2.81,1.123,hole,181.),(3.41,0.,heel,191.),(11.087,0.,wood,166.),(11.952,.346,wood,163.),
          (12.153,1.116,wood,161.),(12.044,3.126,heel,154.),(11.63,3.362,heel,152.),
          (6.045,3.362,hole,176.),(5.642,3.472,hole,180.),
          (5.642,4.078,heel,182.),(8.211,4.267,hilt,130.),(10.34,4.66,hilt,128.),
          (10.74,5.21,band,125.),(10.611,12.704,band,92.),(10.863,20.672,band,55.),
          (10.793,27.949,band,21.),(10.56,29.881,band,13.),(9.842,30.427,hilt,10.),
          (5.633,30.681,hilt,8.),(5.61,30.781,wood,188.),(5.61,31.251,heel,186.),
          (6.18,31.347,hole,184.),(11.876,31.347,heel,161.),(12.099,31.688,wood,159.),
          (12.153,33.694,wood,148.),(11.84,34.251,wood,146.),(11.089,34.427,wood,144.),
          (3.344,34.427,wood,180.),(2.801,33.621,heel,183.),(2.801,32.61,hole,190.),
          (2.81,1.123,hole,209.)]
    keep=[list(range(len(rows))),[0,1,2,4,5,7,10,12,16,18,20,22,24,26,27,28,30],
          [1,2,5,11,16,22,26,27,1]][level]
    a=[rows[i] for i in keep]
    n=[16,10,7][level]
    pressing(m,a,n,ref=-Z,u=(0,256),crease=.685)
    if not level:
        # No blended grain between ends and silk. Map the annular
        # faces directly, keeping the grain across the turning.
        pos=[1,6,9,18,21,26]
        for i,(p,c,uv,*_) in enumerate(m.faces):
            j=i//n
            if j in pos:
                uv[:]=V(54. if j<15 else 179.,176.)+p[:,[0,2]]*2440
            elif 10<=j<=17:pass
            else:
                uv[:,1]=np.clip(uv[:,1],146.,209.)
                if j==17 or j==10:uv[:,1]=157.
                if j==29:uv[:,0]*=.246
    return m
def make(add):
    add('black-silk','Black button silk','Textiles',
        'button thread silk black sewing tailoring haberdashery embroidery maple bobbin reel spool mending',
        'Dark thread cross-wound over a maple spool. On end with a 5.6 mm bore along +Y and the origin directly under it.',
        reel,(33,32),base=('near','Close'),states=[
          ('room','Room','Ten sides. A plain winding and colour on the end grain.',lambda:reel(1)),
          ('distant','Distant','The reel and its two ends reduced to seven sides.',lambda:reel(2))],
        summary='The close reel has a small relief map for crossed turns of the silk and a second, rougher surface on the wood.')
