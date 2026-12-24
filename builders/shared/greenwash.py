"""Banded stoneware, a small run of slip and the impressed arrowhead
plant on a jardinière. Repeat just one sector of the vessel. The
panel tapers as the body narrows. A separate patch on the same atlas
holds the granular surface of the compost and the unglazed foot.
"""
from finish import *
from PIL import ImageDraw
from scipy.ndimage import gaussian_filter
from functools import lru_cache
SIZE=(252,408)
SIZES=[SIZE,(126,204),(63,102),(42,68)]
SPAN=129.
PAD=4.
SCALE=.694
ORIGIN=398.
RIM=0
COPPER=1
INK=2
BISCUIT=3
BRASS=4
PEACOCK=5
SWATCHES=[('917340',.23,.089),('bf7b35',.237,.06),('153238',.219,.021),('c48753',.743,.0),('dc9d4c',.257,.613),('266360',.256,.032)]
def colour(u):return np.rint(u).clip(0.,255.).astype('u1')
def band(u,n=88):
    return Image.fromarray(colour(u)).quantize(n,dither=Image.Dither.NONE).convert('RGB')
@lru_cache(None)
def stencil():
    n=5
    out=Image.new('L',tuple(i*n for i in SIZE))
    d=ImageDraw.Draw(out)
    def xy(p,side=1.):
        return [((PAD+SPAN*(.5+u*side))*n,(ORIGIN-v*SCALE)*n)for u,v in p]
    def branch(pos,w,k=177,side=1.):
        d.line(xy(pos,side),fill=k,width=round(w*n),joint='curve')
    def arc(a,b,c):
        t=np.linspace(.0,1.,45)[:,None]
        return (1.-t)**2*a+2.*t*(1.-t)*b+t**2*c
    def blade(a,b,c,width,v,side=1.):
        t=np.linspace(.0,1.,45)
        u=arc(a,b,c)
        h=np.array([SPAN,SCALE])
        sub=np.gradient(u*h,axis=0)
        m=np.column_stack((sub[:,1],-sub[:,0]))
        vec=m/np.linalg.norm(m,axis=1)[:,None]
        vec*=width*(np.sin(pi*t**.871)**.594)[:,None]
        s=np.vstack((u+vec/h,(u-vec/h)[::-1]))
        d.polygon(xy(s,side),fill=v)
        branch(u[:-5],1.42,206 if v<170 else 81,side)
    for k in [-1.,1.]:
        branch(arc([.483,374],[.45,458],[.213,475]),2.71,111,k)
        branch(arc([.213,475],[.048,491],[.0,505.]),2.71,111,k)
        branch(arc([.468,421],[.414,502],[.0,507.]),1.8,183,k)
        branch([(.0,309.),(.0,417.),(.02,447.),(.15,483.)],3.72,137,k)
        blade([.039,349.],[.357,382.],[.351,444.],8.447,93,k)
        blade([.048,387.],[.251,404.],[.294,456.],5.36,183,k)
        blade([.056,335.],[.424,356.],[.441,397.],4.73,149,k)
        blade([.014,301.],[.381,315.],[.441,351.],7.371,67,k)
        for u,v,w in [(.354,462.,.027),(.302,474.,.014),(.383,473.,.014),(.41,451.,.018)]:
            d.polygon(xy([(u-w,v),(u,v-w*237.),(u+w,v),(u,v+w*237.)],k),fill=211)
        # The base carries a second, shallower version of the motif.
        blade([.0,101.],[.165,134.],[.434,133.],4.259,105,k)
        blade([.0,205.],[.39,238.],[.465,274.],4.391,187,k)
    blade([.0,368.],[.0,443.],[.0,461.],6.71,196)
    for x,y,r in [(.0,469.,.035),(.0,480.,.022),(.0,287.,.043),(.0,126.,.107)]:
        d.polygon(xy([(x-r,y),(x,y-r*213.),(x+r,y),(x,y+r*213.)]),fill=235)
    return np.asarray(out.resize(SIZE,Image.Resampling.LANCZOS),float)/255.
@lru_cache
def masters():
    rng=np.random.default_rng(17471)
    w,h=SIZE
    y,x=np.mgrid[:h,:w]+.5
    u=np.clip((x-PAD)/SPAN,.0,1.)
    v=(ORIGIN-y)/SCALE
    def field(s):
        m=gaussian_filter(rng.normal(size=x.shape),s)
        return m/m.std()
    a=stencil()
    ripple=.009*np.cos(y*.666+1.317*np.sin(tau*u))
    hue=field((22.,3.3))
    line=field((2.3,15.))
    grain=field((1.14,1.07))
    wrap=np.sin(u*pi)**.418
    j=np.clip(.55+.12*hue*wrap+.026*line+.12*np.cos((v-436.)*.0413)-.186*np.cos(u*tau)+.011*grain+ripple,.0,1.)
    base=rgb('11333d')+(rgb('408a78')-rgb('11333d'))*j[:,:,None]
    edge=gaussian_filter(a,2.7)
    factor=.97-.461*np.minimum(1.,edge*2.19)+.076*grain*wrap
    celadon=rgb('85b096')*(.94+.027*grain)[:,:,None]
    gold=rgb('eac071')*(.934+.059*line+.043*hue)[:,:,None]
    inside=np.clip((a-.467)*4.361,.0,1.)
    c=celadon+(gold-celadon)*inside[:,:,None]
    shown=np.clip(a*3.73,.0,1.)[:,:,None]
    pick=base*factor[:,:,None]*(1.-shown)+c*shown
    orm=np.dstack([np.ones_like(x),.237+.027*grain+.051*edge,.015+.28*inside])
    mark=gaussian_filter(a,.93)+.44*edge+.019*grain+.013*hue
    # Fold the ridge into the glaze. The inside of the pot uses a
    # dark field of the same green above the firing ring.
    for i,(hex_,rough,metal)in enumerate(SWATCHES):
        k=(x>=139.)&(abs(y-176.-i*43.)<=21.5)
        pick[k]=rgb(hex_)*(.981+.026*grain[k]+.024*hue[k])[:,None]
        orm[k]=[1.,rough,metal]
        mark[k]=.016*grain[k]
    soil=(x>139.)&(y<=148.)
    grit=field(.373)
    black=field(2.113)
    compost=.031*black+.064*grain+.176*grit
    dirt=rgb('51352b')*(1.+compost)[:,:,None]
    flecks=grit*.68+.9*grain
    dirt[flecks>2.14]=rgb('ad8353')
    dirt[flecks<-1.934]=rgb('352225')
    pick[soil]=dirt[soil]
    orm[soil]=[1.,.936,.0]
    mark[soil]=compost[soil]
    # Normal map uses the same developing direction as the panel.
    gy,gx=np.gradient(mark)
    g=np.dstack([-gx,gy,np.ones_like(gx)*.65])
    g/=np.linalg.norm(g,axis=-1)[:,:,None]
    return band(pick,151),band(orm*255.,44),band(127.5*(1.+g),119)
@lru_cache
def finish(l):
    maps=masters()
    n=SIZES[l]
    if l==0:return maps
    return tuple(band(np.asarray(p.resize(n,Image.Resampling.LANCZOS)),[82,24,57][j])for j,p in enumerate(maps))
def vessel(l):
    tex,orm,bump=finish(l)
    return Surface(rough=.369,metal=.039,paint=Pixels(tex),orm=orm if l<2 else None,
        normal=bump if not l else None,relief=.782,repeat=False)
def panel(t,y):return V(PAD+SPAN*t,ORIGIN-y*SCALE)
def swatch(v,t,h):return V(151.+91.*t,165.+v*43.+h*21.)
def earth(a,b):return V(195.+48.*a,73.+48.*b)
