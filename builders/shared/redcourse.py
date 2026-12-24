"""Half-round pantiles. One twelve-column bay, ten courses from the
ridge to an eave. Catch wear, dark water tracks and moss at the laps.
Pigment is shared, the oversized half cylinders are real silhouettes."""
from colors import *
from closework import *
from build import part
BAY=2.928
RUN=1.9
HALF=BAY*.5
PITCH=.49
EAVE=.314
WALL=1.708
COL=.244
ROW=.19
CROWN=EAVE+RUN*PITCH
EXT=.488
GUTTER=1.961
THROAT=.95
def deck(z):return CROWN-abs(z)*PITCH
def base(z):return deck(z)-.104
@lru_cache(None)
def colour():
    n=448
    v,u=np.mgrid[:n,:n]+.5
    q=np.random.default_rng(9846)
    aged=cloud(n,83,[(.453,.62),(.31,2.77),(.379,5.13),(.36,12.83)])
    wind=plane_field(n,533,[(.61,.73,9.4),(.44,2.99,17.),(.41,5.7,28.6)])
    speckle=cloud(n,418,[(.48,.37),(.27,.61),(.26,1.09)])
    moss=cloud(n,782,[(.49,.61),(.647,1.61),(.41,3.87),(.617,7.44),(.31,17.7)])
    xs=(u-20.+.232*wind+.186*speckle)/34
    ys=(v-21.+.397*aged+.243*wind+.165*speckle)/36.
    ix=np.floor(xs).astype(int)%12
    iy=np.floor(ys).astype(int)%10
    tint=np.array([rgb(c)for c in ['b95837','af5034','b7623e','cd663e','af4933','a94d35','bf5f38','a24631','b94c2e','cc6742']])
    tile=tint[q.integers(len(tint),size=(10,12))[iy,ix]]
    # Asymmetric S in cross-section. The narrow rolled top on the
    # right overlaps the flat of the following tile.
    x=xs%1
    y=ys%1
    crown=np.exp(-((x-.757)/.119)**2)
    hollow=np.exp(-((x-.233)/.171)**2)
    seam=abs(x-.942)
    dark=1.-ramp(seam,.004,.062)
    chips=ramp(-aged-.46*wind-.78*speckle,1.11,2.33)
    edge=np.abs((ys+.5)%1-.5)
    joint=1.-ramp(edge,.006,.043+.026*chips)
    up=ramp(y,.88,.96)
    scarf=np.exp(-((y-.929)/.044)**2)
    scale=ramp(moss*.927+aged*.36+1.04*dark+.424*hollow+.412*joint+.19*ys/10.,1.937,2.482)
    wet=ramp(aged+.66*wind+.19*speckle+.61*hollow,.718,1.77)
    fade=.981+.066*aged+.069*speckle+.04*wind+.108*crown-.164*hollow-.192*dark-.453*joint+.167*scarf-.164*wet-.21*chips
    pigment=tile*fade[:,:,None]+scarf[:,:,None]*V(9,17,17)
    put=rgb('898452')*(.938+.137*speckle+.055*moss)[:,:,None]
    pigment+=scale[:,:,None]*(put-pigment)
    h=.0051*y+.0028*up-.0054*joint+.00041*aged+.00029*speckle+.00034*wind-.0021*chips+.0036*scale-.004*dark
    rough=.708+.054*speckle+.042*wind-.161*wet+.154*scale-.12*scarf
    ao=1.-.21*dark-.273*joint-.17*chips
    # Edge and end materials use vertex pigments, plus a narrow strip
    # of streaks in the same map. Keep (6,6) blank for solid fasteners.
    mask=v>396
    plank=plane_field(n,489,[(.54,11.5,.74),(.25,16.,1.9),(.42,3.65,.47)])
    pigment[mask]=(rgb('fcfaf4')*(.919+.043*speckle+.068*plank+.043*aged)[:,:,None])[mask]
    h[mask]=(.00038*plank+.00026*wind+.00027*speckle)[mask]
    rough[mask]=(.704+.064*aged)[mask]
    ao[mask]=1.
    for field,value in [(pigment,255),(h,0.),(rough,.534),(ao,1.)]:field[:14,:14]=value
    def low(a,s=18):return np.rint(a.reshape(224,2,224,2).mean((1,3))*s)/s
    return quantise(pigment),normals(h,BAY/408,.472,False),matte(low(rough),low(ao,11))
class Tile(Ground):
    def __init__(self,l=0):
        img,n,o=colour()
        k=[1.,.5,.25][l]
        if l:
            size=round(k*448)
            img=img.convert('RGB').resize((size,size),Image.Resampling.LANCZOS).quantize(132 if l==1 else 74,dither=Image.Dither.NONE)
            n=o=None
        super().__init__(paint=Pixels(img),normal=n,orm=o,repeat=False,
            rough=.742,relief=.92,occlusion=not l,ao=.086 if not l else 0)
        self.k=k
        self.l=l
    def face(self,p,c,side=None,uv=None,**kw):
        if uv is None:uv=np.full((len(p),2),6.*self.k)
        super().face(p,c,side,uv=uv,**kw)
    def cast(self,start,mode='oak'):
        for p,c,uv,norm,N,s in self.faces[start:]:
            if mode=='iron':
                uv[:]=6*self.k;continue
            a,b=np.argsort(np.ptp(p,axis=0))[-2:]
            w=p[:,[b,a]]
            w=w-w.min(axis=0)
            uv[:]=self.k*(np.array([21,402])+w*np.minimum(np.array([397.,39.])/np.maximum(.001,w.max(axis=0)),133.))
    def facecap(self,p,c='ffffff',side=Y,o=0.):
        p=np.asarray(p)
        u=(p[:,0]+o+HALF)/COL
        v=abs(p[:,2])/ROW
        uv=np.column_stack([20.+u*34.,21.+v*36.])
        assert uv.min()>12 and uv.max()<437
        self.face(p,c,side,uv=uv*self.k)
def profile(l):
    if l==2:return [(0.,0.),(1.,0.)]
    if l==1:return [(0.,.0),(.31,-.009),(.752,.027),(1.,.0)]
    return [(0.,.0),(.192,-.009),(.385,-.007),(.548,.003),(.664,.024),(.757,.032),(.86,.025),(.933,.008),(1.,0.)]
def stations(x,n,l):
    return [(x+COL*(i+t),h)for i in range(n)for t,h in profile(l)[:-1]]+[(x+COL*n,0.)]
