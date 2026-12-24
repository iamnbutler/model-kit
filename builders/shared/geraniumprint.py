"""Zonal geranium with a horseshoe in the blade. The leaf and flower
sheets are made from pen strokes, radial fields and height derivatives.
Alpha coverage survives downsizing thanks to padding round each outline.
"""
from broadleaf import bleed,Surface,Pixels
from mesh import *
from finish import normals
from pavers import cloud,ramp
from scipy.ndimage import gaussian_filter,distance_transform_edt
W=192
START=V(.5,.338)
def ink(a,b,q):return rgb(a)+(rgb(b)-rgb(a))*q[:,:,None]
def grid(n,origin=V(.5,.5)):
    y,x=(np.mgrid[:n,:n]+.5)/n
    x-=origin[0];y-=origin[1]
    return x,y,np.hypot(x,y),np.arctan2(x,y)
def leaf(k,n):
    q=np.random.default_rng(802+k)
    x,y,r,v=grid(n,START)
    haze=cloud(n,199+k,[(.57,18),(.69,8.2),(.49,2.3),(.31,.82)])
    skin=cloud(n,690+k,[(.55,.343),(.6,.85),(.33,1.76)])
    # Five primary blades and two shallower basal ears. The very last
    # tooth turns back into the central insertion of the stalk.
    phase=v+.051*np.sin(v*3+.52*k)+.022*np.sin(6.*r+k)
    base=.403+.169*np.cos(v)-.007*k+.021*np.sin(2*v+1.79*k)
    notch=np.exp(-((pi-abs(v))/(.18-.079*k))**2)
    wide=1.-np.cos(7*phase)
    boss=np.exp(-6.3*(1.+np.cos(7.*phase)))
    scallop=.00863*np.cos(33*v+.61*np.sin(7*v))+.0064*np.cos(21*v-.93)
    edge=(base-.0243*wide-.0231*boss+scallop+.0033*np.sin(94*v+k+.58*haze))*(1.-.935*notch)
    border=1.-ramp(r-edge,-.00247,.00187)
    t=r/np.maximum(.011,edge)
    # Seven pale ribs bifurcate near the scallops. Small side veins
    # fork off at irregular angles between them.
    arc=((phase+pi/7)%(tau/7)-pi/7.)
    a=abs(arc*r+.00146*haze)
    stem=1.-ramp(a,.00097,.00729-.0026*np.clip(t,0,1))
    stems=1.-ramp(a,.0012,.015)
    lines=t*7.41-5.67*a-.83*abs(arc)-.043*haze
    angle=abs(np.sin(pi*lines))
    side=(1-ramp(angle,.049,.162))*ramp(a,.0038,.0167)*(1.-ramp(abs(arc),.313,.433))
    side*=ramp(t,.16,.31)
    hairs=1.-ramp(abs(np.sin(t*71.46-arc*6.319+.66*haze)),.035,.174)
    # The darker broken band is wider at the ends of the main ribs.
    zone=t+.018*haze+.076*wide+.006*skin
    crescent=ramp(zone,.623,.76)*(1-ramp(zone,.813,.92))*ramp(pi-abs(v),.58,.99)
    fade=1-ramp(a,.027,.074)
    young=ramp(t,.261,.994)
    basis=ink('546228' if k else '5b702c','a1a542' if k else '759344',young)
    basis+=(rgb('733326' if k else '4f3821')-basis)*(.511*crescent)[:,:,None]
    basis+=(rgb('c0bb63')-basis)*(.41*stem+.29*side+.123*hairs)[:,:,None]
    dry=ramp(skin-.263*haze,2.147,2.992)
    lit=(.873+.097*fade+.037*skin+.087*haze+.061*stems-.09*dry-.036*side-.054*wide)
    basis*=lit[:,:,None]
    basis+=V(31,26,1)*ramp(t,.914,.998)[:,:,None]
    z=.00019*stems+.000092*stem+.000057*side+.000012*hairs-.000043*dry+.000025*haze+.000017*skin
    return np.dstack([basis,255*border]),z,.119/n
def floret(k,n):
    x,y,r,a=grid(n)
    dust=cloud(n,42+k,[(.69,.411),(.61,2.1),(.21,6.15)])
    # Two marked standards, three smaller and more rounded wings.
    base=ink('821124','d42f19',ramp(r,.03,.391))
    m=np.zeros_like(x);z=np.zeros_like(x)
    for j in [4,0,1,3,2]:
        ang=(j-2)*tau/5 + (.571 if k else .019)+.069*sin(8.87*j+.43)
        l=(.461 if j in (0,4) else .419)*(1.+.031*cos(j*8.7))
        u=(x*cos(ang)-y*sin(ang))/l
        v=(y*cos(ang)+x*sin(ang))/l
        u+=.18*v*v-.093*v+.0093*dust
        tip=v-.027*np.cos(10*u)-.096*u*u+.0055*dust
        w=(.372+.178*tip+.083*sin(13.64+j))*(1.+.076*np.sin(5*tip+j))
        e=(u/w)**2+((tip-.55)/.495)**2
        edge=1.-ramp(e,.984,1.037)
        t=np.clip(v,.0,1.1)
        fold=np.sin(17.51*u+1.69*v+.41*dust)
        stripe=abs(np.sin(11*u/(t+.131)+.33*dust))
        vein=(1.-ramp(stripe,.032,.328))*(1.-ramp(t,.277,.852))
        shadow=1.-ramp((u-.21*t)**2+.32*(t-.34)**2,.0024,.0393)
        paint=ink('b51a21' if k else 'be1b16','fe6647' if k else 'f74421',ramp(v,.167,1.02))
        paint+=(rgb('640d27')-paint)*(.26*vein+.37*shadow)[:,:,None]
        paint+=V(18,27,11)*ramp(e,.862,.995)[:,:,None]
        paint*=np.clip(.969+.038*dust+.058*fold+.041*np.sin(v*7.314+2.587*j),.621,1.169)[:,:,None]
        base+=(paint-base)*edge[:,:,None]
        m=np.maximum(m,edge)
        h=.000079*fold+.000022*dust-.000054*vein+.00016*(1.-e)
        z+=(h-z)*edge
    core=1-ramp(r,.018,.137)
    base+=(rgb('7e1f20')-base)*core[:,:,None]
    m=np.maximum(m,core)
    for j in range(8):
        s=j*2.394;a=.045+.026*sin(j*4.35)
        e=np.hypot(x-a*cos(s),y-a*sin(s))
        cap=1-ramp(e,.009,.021)
        base+=(rgb('ffd279' if j%3 else 'efa13d')-base)*cap[:,:,None]
        z+=.00026*cap
    return np.dstack([base,m*255.]),z,.041/n
@lru_cache
def plants(lev=0):
    step=[W,90,42][lev];margin=[32,22,18][lev]
    s=2*W
    a=np.zeros((2*step,2*step+margin,4),np.uint8)
    N=np.full(a.shape[:2]+(3,),[128,128,255],np.uint8)
    a[:,:margin-2]=255
    for k in range(4):
        b,z,px=leaf(k,s) if k<2 else floret(k-2,s)
        rgba=Image.fromarray(np.clip(np.rint(b),0,255).astype('uint8'))
        c=np.asarray(rgba.resize((step,step),Image.Resampling.LANCZOS)).copy()
        c[:,:,3]=np.uint8(np.minimum(255,c[:,:,3]*[1.,1.123,1.262][lev]))
        j=margin+step*(k%2)
        i=step*(k//2)
        a[i:i+step,j:j+step]=c
        if lev==0:
            h=normals(z,px,.962,False).convert('RGB').resize((step,step),Image.Resampling.BICUBIC)
            N[i:i+step,j:j+step]=np.asarray(h)
    img=bleed(a,n=[172,136,73][lev])
    nr=Image.fromarray(N).quantize(129,Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) if not lev else None
    return img,nr,step,margin
