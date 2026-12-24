"""Oak staves and forged hoops. A 512 px square covers the whole prop.

Eight distinct quartersawn boards are read from both ends around the
barrel. Long pores bend round branch scars. The last strip contains
the end grain, the wrought iron and a few broad constant samples for
the tap. All pigments and height fields are generated here.
"""
from mesh import V,rgb,blend,tint
from finish import normals,matte,Pixels,Surface
from PIL import Image
from functools import lru_cache
from scipy.ndimage import gaussian_filter,map_coordinates
import numpy as np
SIZE=512
NATIVE=(512,224,96,48)
TOP=7.
FOOT=388.
SUN=404.
RAIN=417.
LEAD=433.
DENT=470.
IRIS=491.
GOLD,BLUE,RUST,TAR,DARK=49.,142.,233.,332.,445.
def saturate(a):return np.clip(a,0.,1.)
def ease(q,a,b):
    u=saturate((q-a)/(b-a))
    return u*u*(3.-2.*u)
def patch(q,t,color):
    return q+(rgb(color)-q)*t[...,None]
def mix(a,b,t):
    return a+(b-a)*t
def field(x,y,seed,grain):
    rng=np.random.default_rng(seed)
    out=np.zeros_like(x,float)
    for dx,dy,w in grain:
        a=256
        z=rng.normal(0.,1.,(a,a))
        out+=w*map_coordinates(z,[y/dy,x/dx],order=3,mode='grid-wrap')
    return (out-out.mean())/max(1.e-6,out.std())
def scans(x,y):
    def dust(seed,*g):return field(x,y,seed,g)
    width=64.
    i=np.floor(x/width).astype(int)
    u=x%width-32.
    v=(y-TOP)/(FOOT-TOP)
    z=dust(171,(12.,105.,.85),(22.,44.,.53),(5.4,21.,.292))
    wear=dust(2509,(14.,41.,.48),(5.61,6.9,.37),(2.9,3.46,.15))
    wind=dust(645,(19.,84.,.51),(23.,41.,.34),(47.,17.,.32))
    dry=dust(256,(3.23,71.,.68),(1.41,58.,.512),(1.092,7.65,.36))
    grit=dust(818,(1.355,1.035,.472),(1.121,3.551,.327))
    rind=dust(902,(14.33,2.88,.12),(2.7,.837,.077))
    twig=dust(2727,(7.74,37.,.53),(3.1,29.,.148))
    wave=(np.sin(x*.072+y*.005)*2.731+.807*z+1.76*twig)
    track=x+wave+.157*wind+.173*dry
    knot=np.zeros_like(x)
    rings=np.zeros_like(x)
    ink=np.zeros_like(x)
    for col,t,dx,r,bow in [
            (0,.277,6.,5.17,-.17),(1,.603,-11.,7.4,.121),(2,.422,12.,4.44,.087),
            (2,.468,8.,2.451,.17),(4,.172,-3.4,6.83,-.078),(4,.813,6.,3.79,.045),
            (5,.379,-12.,4.92,.043),(6,.568,9.,6.987,-.128),(7,.691,-.1,3.316,-.145)]:
        gy=(v-t)*(FOOT-TOP)
        gx=x-(col+.5)*width-dx+gy*bow+.471*dry
        y1=gy+.371*wind+.417*wear
        d=np.hypot(gx,y1*.63)
        w=np.exp(-np.hypot(gx*.79,gy*.45)/r)
        track-=gx*w*1.142
        knot+=1.-ease(d,.0,r*1.27)
        rings+=np.cos(d*2.615+.186*wear)*np.exp(-np.abs(d-r)/(.52*r))
        ink+=1.-ease(abs(d-.81*r-.331*dry),.0,1.58)
    # The compressed latewood bands and longer capillaries live in
    # the same deformed board coordinates.
    phase=track*1.157+.339*dry+twig+.042*wear
    broad=np.cos(.313*track+z+.054*dry)
    grain=np.maximum(.0,np.cos(phase))**5.2
    pores=field(track,y,24,[(.94,8.732,.313),(.582,3.914,.176)])
    pore=ease(pores+.27*dry,1.,2.54)
    fleck=ease(rind+.532*dry+.247*wear,1.218,2.183)
    joint=32.-np.abs(u)
    notch=ease(np.abs(twig)*.45+wear-.4,1.37,2.411)
    seam=1.-ease(joint,.877+notch*1.828,2.817+notch*2.411)
    bruise=np.exp(-np.square((joint-3.61)/1.614))
    runoff=ease(twig+.437*dry+.311*z,1.023,1.87)*ease(v,.37,.12)
    moss=ease(v+.035*wind+.034*dry+.018*wear,.833,1.039)
    bleached=ease(-wind+.261*dry+.5*z+.761*(.5-v),.62,1.86)
    # Keep the visual weight of water near the foot. Let water and
    # sunlight vary the response of a surface instead of baking a
    # single specular highlight.
    cast=np.asarray([rgb(c)for c in ['a66f43','895939','bd884f','a76b3d','b37e50','935b36','a06842','ae6e41']])[i]
    oak=patch(cast,.437*bleached,'bca68a')
    oak=patch(oak,.719*moss,'484632')
    oak=patch(oak,saturate(knot*.783),'3d241c')
    oak=patch(oak,runoff*.39,'55382c')
    tone=(1.+.047*z+.057*broad+.043*dry+.029*grit+.061*wear+.137*fleck-.143*grain
         -.137*pore+.122*rings-.192*ink-.548*seam+.079*bruise)
    pigment=oak*tone[...,None]
    height=(.000178*z+.000204*dry-.000124*grain-.000152*pore+.000139*broad
        +.000126*rings+.000106*fleck-.000341*ink-.000427*knot-.00181*seam+.0001*notch+.000046*grit)
    rough=.632+.032*wear+.047*dry+.053*bleached-.156*moss-.129*runoff+.053*pore
    ao=1.-.329*seam-.061*ink-.063*pore-.036*grain
    metal=np.zeros_like(x)
    # A radial cut through the end of each stave. The top has an
    # exposed worn edge and lighter annual rings.
    cut=(y>=396)&(y<424)
    d=np.hypot((u-19.)*.658,y-448.)
    mark=np.exp(2.69*(np.cos(d*2.393+.672*grit)-1.))
    cap=patch(cast,.32+.042*grit,'dac196')
    top=cap*(1.079+.043*grit+.046*dry-.207*mark-.366*seam)[...,None]
    pigment[cut]=top[cut]
    height[cut]=(.000151*grit-.00012*mark-.000681*seam)[cut]
    rough[cut]=(.72+.051*dry)[cut]
    ao[cut]=(1.-.14*seam)[cut]
    # One scarfed lap and two peened rivets per hoop. Place the lap
    # on a different stave each time, with independent bloom.
    iron=(y>=424)&(y<479)
    rust=ease(.533*z+wear+.181*grit-.461*wind,.653,1.89)
    edge=ease(abs(y-(DENT+LEAD)*.5),13.,19.)
    grey=rgb('475050')*(1.+.084*grit+.139*wear+.102*rind+.469*edge)[...,None]
    strap=patch(grey,rust*.84,'92512c')
    pigment[iron]=strap[iron]
    height[iron]=(.000136*grit+.000172*rind+.000223*wear+.000231*rust-.000191*edge)[iron]
    rough[iron]=(.471+.14*rust-.091*edge+.039*wear+.041*grit)[iron]
    metal[iron]=(.716-.515*rust+.047*edge)[iron]
    ao[iron]=1.
    join=np.exp(-((x-65.+.071*(y-451.))/.976)**2)*iron
    pigment=patch(pigment,.784*join,'261810')
    height+=.001128*(1.-ease(x,59.,66.))*iron-.000622*join
    ao-=.191*join
    for x0,y0 in [(45.267,452.167),(86.047,452.36)]:
        r=np.hypot(x-x0-.218*wear,y-y0+.127*grit)
        spot=(1.-ease(r,4.27,5.81))*iron
        skirt=np.exp(-((r-5.718)/1.278)**2)*iron
        pigment=patch(pigment,.582*skirt,'150e0c')
        pigment=patch(pigment,.877*spot,'807160')
        height+=spot*np.maximum(.0,1.-.0174*r*r)*.00322-.000347*skirt
        metal=mix(metal,.829,spot)
        ao=mix(ao,.762,skirt)
        rough=mix(rough,.436,spot)
    for x0,m,r in [(GOLD,.871,.264),(BLUE,.514,.478),(RUST,.261,.617),(TAR,.046,.371),(DARK,.0,.709)]:
        con=(abs(x-x0)<60.)&(y>=479)
        pigment[con]=255.
        height[con]=.0
        rough[con]=r
        ao[con]=1.
        metal[con]=m
    brass=(x<192.)&(y>=479.)
    brown=ease(wear+.638*dry+.299*grit,1.16,2.117)
    pit=ease(grit+.366*dry,1.461,2.704)
    key=rgb('fffce3')*(.963+.034*grit+.029*wind-.137*pit)[...,None]
    key=patch(key,brown*.634,'80a2a1')
    pigment[brass]=key[brass]
    height[brass]=(.000088*grit-.00043*pit-.00012*brown)[brass]
    rough[brass]=np.clip(rough+.073*brown+.071*dry+.123*pit,.142,.734)[brass]
    return pigment,height,np.stack([ao,rough,metal],axis=2).clip(.0,1.)
def compress(a,count=164):
    return Image.fromarray(a.clip(0,255).round().astype('uint8')).quantize(count,dither=Image.Dither.NONE)
@lru_cache
def family():
    y,x=np.mgrid[:SIZE,:SIZE]+.5
    return scans(x,y)
def distance(color,orm,l):
    # A sub-pixel iron return is represented in the same albedo and
    # packed response atlas. The old wood behind it needs no copy.
    color=color.copy()
    orm=orm.copy()
    for n,(a,b)in enumerate([(56.,96.),(239.,277.),(555.,593.),(714.,752.)]):
        bot=round(FOOT-(FOOT-TOP)*a/800.)
        top=round(FOOT-(FOOT-TOP)*b/800.)
        samples=np.linspace(LEAD,DENT,bot-top).round().astype(int)
        cols=np.arange(SIZE)
        cols=(cols*[1,-1,-1,1][n]+[47,322,179,388][n])%SIZE
        for q in (color,orm):
            q[top:bot,:]=q[samples[:,None],cols]
        color[top:bot]*=(.924 if l==1 else .726)
        color[bot:bot+2]*=.671
        color[top-2:top]*=.796
        if l==1:color[top:top+1]*=1.291
    return color,orm
@lru_cache
def prepare(l):
    color,h,orm=family()
    if l:color,orm=distance(color,orm,l)
    n=NATIVE[l]
    def shrink(a,res):
        return np.asarray(Image.fromarray(a.clip(0,255).round().astype('uint8')).resize((res,res),Image.Resampling.LANCZOS)).astype(float)
    c=compress(shrink(color,n),[222,173,75,46][l])
    # Crop no transparent margins. Staves almost fill the sheet.
    tangent=None if l else normals(h,.00217,.47,False)
    mix=compress(shrink(orm*255,n//2),[134,82,34][l]) if l<2 else None
    return c,tangent,mix
def material(l):
    c,t,k=prepare(l)
    return Surface(normal=t,orm=k,paint=Pixels(c),repeat=False,
                 relief=.752,occlusion=True,rough=.621)
