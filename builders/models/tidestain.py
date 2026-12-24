"""Soft edge overlays for old lime. The dark line is a tide mark left
behind as each edge dries. Hairline cracks carry the last bright glint
of fresh water. Registered on +Z with the origin at the surface behind."""
from mesh import *
from closework import Ground,Pixels,matte,normals,ramp
from revolving import split,join
from scipy.ndimage import gaussian_filter as blur
class Damp(Ground):
    def glb(self,name):
        g,b=split(super().glb(name))
        g['materials'][0].update(name='Water through lime',alphaMode='BLEND')
        return join(g,b)
def noise(q,sz):
    def normal(h,w):
        f=blur(q.normal(size=sz),(h,w),mode='reflect')
        return (f-f.mean())/f.std()
    return normal
def fracture(q,w,h,lines=5):
    p=Paint(w,h,ss=3,bg='000000')
    def draw(at,theta,length,thick,fork):
        count=max(2,int(length//4.1))
        a,b=at
        angle=theta
        for j in range(count):
            d=length/count
            delta=theta-angle
            angle+=.472*delta+q.normal(0,.397)
            x,y=a+cos(angle)*d,b+sin(angle)*d
            taper=(1-j/count)**.6
            p.line([(a,b),(x,y)],'ffffff',thick*taper+.14)
            if fork and (q.random()<.026 or j==count//2):
                draw((x,y),angle+q.choice([-1.,1.])*1.13,d*4.1+taper*length*.261,thick*taper*.57,False)
            a,b=x,y
    for j in range(lines):
        theta=q.uniform(-pi,pi)
        draw((w*(.5+q.uniform(-.053,.053)),h*(.5+q.uniform(-.054,.054))),theta,w*(.262+.194*q.random()),q.uniform(.81,2.07),True)
    return np.asarray(p.im.convert('L').resize((w,h),Image.Resampling.LANCZOS),float)/255.
def tiles(mark):
    if mark:return 224,224,.207
    return 480,384,1.6
@lru_cache(None)
def plate(mark):
    w,h,size=tiles(mark)
    q=np.random.default_rng(30297+int(mark))
    g=noise(q,(h,w))
    y,x=np.mgrid[:h,:w]+.5
    u=x/w*2.-1.;v=y/h*2.-1.
    edge=np.maximum(abs(v),abs(u))
    lead=g(14,32)
    haze=g(9,8)
    grit=g(.6,.64)
    rind=g(2,1.8)
    f=g(24,72)
    host=g(4.,18.)
    u+=haze*.027+lead*.071
    v+=haze*.047+lead*.039
    mask=np.hypot(.833*u,v*1.28)
    if not mark:
        lobes=[(-.437,.121,.28),(-.265,.11,.39),(.091,-.262,.238),(.48,.041,.27),
               (.142,.082,.44),(.182,.318,.232),(-.326,-.241,.193),(.011,-.114,.375)]
        soft=np.zeros_like(u)
        for a,b,s in lobes:
            soft+=np.exp(3.421*(s-np.hypot(u-a,v-b)))
        mask=.837-np.log(soft)/4.522+np.hypot(u,v)*.791
    irregular=.015*rind+.008*grit+.015*host
    mask+=irregular
    crack=fracture(q,w,h,4 if mark else 3)
    if mark:mask-=.64*blur(crack,1.27)
    # A large soft bloom, several deformed drying lines and mineral
    # grains, plus a slight dark, damp core defined by the cracks.
    depth=np.clip(1.02-mask,0.,1.)
    core=ramp(depth,.27,.609)
    alpha=.744*ramp(depth,0.,.314)+.157*core
    yellow=np.zeros_like(u);pale=np.zeros_like(u)
    for j,r in enumerate([.17,.233,.426,.64,.792]):
        d=depth-r+.029*j*f*.36+.024*haze
        narrow=np.exp(-((d-.012)/.019)**2)
        broad=np.exp(-((d+.029)/.047)**2)
        yellow+=narrow*(1.04-.097*j)
        pale+=broad*(.814-.069*j)
    leak=np.clip(blur(crack,.89)*2.63,0.,1.)
    pore=blur(crack,.48)
    alpha+=.337*yellow+.137*pale+.5*leak
    alpha=np.clip(alpha,0.,.981)*(1.-ramp(edge,.745,.989))
    base=rgb('d7ab62')+core[:,:,None]*(rgb('885236' if mark else 'ae7346')-rgb('d7ab62'))
    amt=1.-.143*f-.053*haze+.027*rind+.048*grit+.041*host-.53*yellow+.207*pale
    amount=np.clip(amt-.295*leak-.246*crack,.174,1.481)
    salt=np.clip((grit-1.39)*1.52,0.,1.)*pale
    col=base*amount[:,:,None]+rgb('513b28')*salt[:,:,None]
    if mark:col*=.69
    src=np.uint8(np.round(np.clip(np.dstack((col,alpha*255)),0,255)))
    # Relief stays close to the substrate. The core catches the
    # grazing light but the lighter dry halo stays matte.
    mm=1.e-3*(.123*grit+.081*rind+.394*haze+.104*pale-.175*yellow-1.73*pore)
    mm*=.21 if mark else 1.
    wet=np.clip(.847-.218*core-.06*grit-.528*leak-(.316 if mark else 0.),.069,.963)
    low=np.rint(wet.reshape(h//4,4,w//4,4).mean((1,3))*35.)/35.
    return Image.fromarray(src),normals(mm,pixel=size/w,sigma=.62,wrap=False),matte(low)
def overlay(small=False,l=0):
    w,h,width=tiles(small)
    a,n,o=plate(small)
    if l:
        a=a.resize((w//3,h//3),Image.Resampling.LANCZOS)
        w,h=a.size
    tex=a.quantize(199 if not l else 91,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
    m=Damp(paint=Pixels(tex),normal=n if not l else None,orm=o if not l else None,repeat=False,
           rough=.372 if small else .724,relief=.852)
    m.plane(Z*(.00166 if small else .00064),width,width*(1. if small else .8),'ffffff',Z,X,uvbox(0.,0.,w,h))
    return m
def make(add):
    for small,key,title in [(False,'plaster-bloom','Damp patch on plaster'),(True,'weeping-crack','Wet crack in plaster')]:
        add(key,title,'Architecture','water leak ceiling stain damp weathering indoor rain old wall plaster decal surface peeling brown',
           'A small active leak around a cluster of hairline cracks. 207 mm across. Set the origin against the wall, +Z facing out.' if small else 'Several drying lines and a diffuse ochre stain. Register against a wall with +Z facing out. For the underside of a ceiling, rotate +90° around X. Soft edges fit uneven plaster colours.',
           lambda:overlay(small),(8,6),states=[('room','Room','Soft fade without relief.',lambda:overlay(small,1))],
           summary='Two triangles. A painted opacity falloff, slight relief and a darker wet centre.')
