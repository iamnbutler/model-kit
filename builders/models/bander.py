"""A decorator's wheel with a short turned standard. This is the small
hand-spun fitting on a pottery bench, for applying a gold stripe or
turning a pattern to the next register. The turntable and its load
share the vertical axis. One draw for a stationary wheel, two moving.
"""
from mesh import *
from build import part
from finish import Pixels,matte
from revolving import join,split
from scipy.ndimage import gaussian_filter
import random
CROWN=.083
RADIUS=.136
TITLE='banding-wheel'
BRASS='bc7946'
TOPAZ='e9b868'
HONEY='c88942'
PEACH='f6c588'
IRON='293843'
FIR='235259'
FAWN='956443'
SALT='d4e1d5'
ENAMEL='357070'
TAR='192e31'
def sectors(n):
    t=np.arange(n)*tau/n
    return np.stack((np.sin(t),t*.0,np.cos(t)),1)
@lru_cache
def faceplate(small):
    # Machine lines are part of the lid. Give the cutoff a chamfer in
    # geometry and use the map for the fine rings, ticks and clay slips.
    side=512
    u,w=np.mgrid[:side,:side].astype(float)-255.5
    factor=240/136.
    x=w/factor
    z=u/factor
    r=np.hypot(x,z)
    angle=np.arctan2(x,z)
    rng=np.random.default_rng(4069)
    patina=rng.normal(size=r.shape)
    brush=gaussian_filter(patina,1.8)*26
    wide=gaussian_filter(patina,8.)*191.
    fine=gaussian_filter(patina,.84)*11.5
    thread=rng.normal(size=2000)
    stripes=np.interp(r*4,np.arange(len(thread)),thread)
    def cover(h,m,p):
        return np.clip(.5-(np.abs(r-h)-m/2.)/p,0.,1.)
    def wrap(d):return np.arctan2(np.sin(d),np.cos(d))
    def tint(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
    rgb0=rgb('626564')
    base=rgb0+((stripes*3.18+patina*3.61+brush+wide*.47+fine*.81)[...,None])
    base+=np.array([1.,.177,-.53])*(8.3*np.sin(angle*5.+r*.139)+wide)[...,None]*.628
    erase=np.clip((.27*wide+1+patina+2.8)*.23,.17,1.)
    rough=.446+.017*patina+.023*stripes+.002*brush
    metal=np.full_like(r,.716)
    def mark(c,v,rf=.47,mt=.49):
        nonlocal base,rough,metal
        base=tint(base,rgb(c),v)
        rough=rough*(1.-v)+v*rf
        metal=metal*(1.-v)+v*mt
    # Asymmetric clay smears. The small index arrow makes the turn
    # readable even if the decorated piece is rotationally symmetric.
    mark('cba270',cover(132.6,2.8,.62),.325,.737)
    mark('3b3a38',cover(130.483,.61,.61),.5,.408)
    for rr in [25.,40.,55.,70.,85.,100.,115.,128.]:
        rr+=.061*np.sin(8.*angle)
        mark('e2bf87',cover(rr+.535,.71,.697)*.799,.301,.827)
        mark('131e22',cover(rr-.316,.943,.693)*.858,.398,.519)
    phase=wrap(angle*48.)*128./48.
    height=np.where(np.abs(wrap(angle*4.))<.25,15.,np.where(np.abs(wrap(angle*12.))<.4,7.,3.4))
    mark('ddbc8a',np.clip(1.14-abs(phase),0.,1.)*(r<126.7)*(r>=126.7-height),.337,.781)
    for rr in [48.4,61.,81.,104.,115.,123.]:
        phi=rng.uniform(-np.pi,np.pi)
        length=rng.uniform(.15,1.51)
        turn=wrap(angle-phi)
        reach=np.clip((length-abs(turn))/max(.23,.21*length),.0,1.)
        wax=cover(rr+turn*2.+.144*np.sin(angle*8.),float(rng.uniform(.8,2.7)),1.)*reach*erase
        mark('d6bd9b',.502*wax,.677,.143)
    for ax,az,count,sz,col in [(-54.,94.,32,1.44,'e0ccad'),(-73.,-88.,12,1.11,'223d51'),
                                (-24.,82.,13,.97,'e7d7ba'),(104.,32.,15,1.3,'bda591')]:
        for _ in range(count):
            X0,Z0=rng.normal([ax,az],[16.,8.])
            size=.24+sz*abs(rng.normal())
            v=np.hypot((x-X0)*.895,z-Z0)
            mark(col,np.clip(.51+(size-v)/.56,0.,1.)*rng.uniform(.39,.91)*(r<130.),.749,.033)
    tooth=(r>111.)&(r<124.)
    a=np.abs(wrap(angle+.53)*r)
    mark('f1bf6e',np.clip(1.0-(a-(r-111.)*.369)*1.44,.0,1.)*tooth,.323,.787)
    # Reserve the corners for solid enamel and brass. Leave a generous
    # mip margin. Roughness and metallic channels use a coarser atlas.
    blank=(r>141.)
    base[blank]=255.
    rough[blank]=.501;metal[blank]=.165
    brass=(x>103)&(z<-103)
    rough[brass]=.353;metal[brass]=.744
    raw=Image.fromarray(base.clip(0.,255.).round().astype('uint8'))
    size=160 if small else 384
    paint=raw.resize((size,size),Image.Resampling.LANCZOS).quantize(96 if small else 192,dither=Image.Dither.NONE)
    def chan(g):
        return np.array(Image.fromarray(g.astype('f')).resize((128,128),Image.Resampling.BILINEAR))
    orm=matte(np.clip(chan(rough),.211,.82),metal=np.clip(chan(metal),.0,1.))
    return Pixels(paint),orm,size

class Wheel(Mesh):
    def __init__(self,l):
        self.layer=l
        if l==2:
            self.side=0
            super().__init__(ao=.0,metal=.273,rough=.478)
        else:
            plate,self.orm,self.side=faceplate(l==1)
            super().__init__(ao=.012 if not l else .0,paint=plate)
    def glb(self,name):
        raw=super().glb(name)
        if not self.side:return raw
        g,b=split(raw)
        data=BytesIO()
        self.orm.save(data,format='PNG',optimize=True)
        s=data.getvalue()
        assert len(b)%4==0 and len(g['textures'])==1
        view=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(s)))
        b.extend(s);b.extend(b'\0'*(-len(b)%4))
        g['images'].append(dict(bufferView=view,mimeType='image/png'))
        g['textures'].append(dict(source=1,sampler=0))
        g['materials'][0].update(name='Polished rings and bottle enamel')
        g['materials'][0]['pbrMetallicRoughness'].update(metallicRoughnessTexture=dict(index=1),metallicFactor=1.,roughnessFactor=1.)
        return join(g,b)
    def swatch(self,metal):
        return ((.95 if metal else .05)*self.side,.05*self.side)
    def ring(self,n,profile,bottom=None,top=None):
        # Each band supplies its own tangent direction. Keep the contour
        # of the fillet round but never average a flat ledge into it.
        radial=sectors(n)
        bands=[]
        for r,h,*_ in profile:bands.append(.001*(r*radial+h*Y))
        for start,stop,a,b in zip(profile,profile[1:],bands,bands[1:]):
            r,h=start[:2]
            u,v,c,*rest=stop
            metal=rest[0]if rest else False
            normal=(v-h)*radial-(u-r)*Y
            normal/=np.linalg.norm(normal,axis=1)[:,None]
            ca,cb=(c,c)if isinstance(c,str)else c
            for j in range(n):
                i=(j+1)%n
                ns=normal[[j,i,i,j]]
                self.face([a[j],a[i],b[i],b[j]],[ca,ca,cb,cb],uv=[self.swatch(metal)]*4,norm=ns)
        if bottom:self.face(bands[0],bottom,-Y,uv=[self.swatch(False)]*n)
        if top:
            face=bands[-1]
            if self.side and top=='map':
                uv=(.5+face[:,[0,2]]/RADIUS*(240./512.))*self.side
                self.face(face,'ffffff',Y,uv=uv)
            else:self.face(face,'74706a'if top=='map'else top,Y,uv=[self.swatch(False)]*n)
def base(m,l):
    if l==2:
        m.ring(8,[(96.,0.),(92.,9.,FIR),(23.,24.,ENAMEL),(19.,63.,TAR)],IRON,TAR)
        return
    if l==1:
        m.ring(12,[(96.,0.),(96.,6.,FIR),(89.,10.,BRASS,True),(31.,18.,(ENAMEL,FIR)),(17.,35.,FIR),
              (18.,58.,(IRON,FIR)),(17.,63.,TOPAZ,True)],IRON,TAR)
        return
    # Cast base, enamel, brass flash, raised taper, bronze race and lip.
    m.ring(18,[(95.,0.),(97.1,3.27,BRASS,True),(97.1,6.13,ENAMEL),
       (90.3,7.99,HONEY,True),(89.26,9.417,PEACH,True),
       (48.6,13.13,('44807b',FIR)),(32.8,18.64,('467574',FIR)),
       (23.38,26.13,(ENAMEL,FIR)),(20.36,43.56,('244747',ENAMEL)),
       (22.,44.8,HONEY,True),(22.,46.73,BRASS,True),
       (16.8,62.1,FAWN,True),(15.9,63.,HONEY,True)],IRON,TAR)
def platter(m,l):
    if l==2:
        m.ring(12,[(16.9,63.),(130.,69.,IRON),(136.,81.,FAWN),(134.51,83.,PEACH)],TAR,'map')
    elif l==1:
        m.ring(20,[(15.,63.),(133.,68.,IRON),(136.,69.,BRASS,True),
            (136.,80.,FIR),(134.51,83.,HONEY,True)],TAR,'map')
    else:
        m.ring(32,[(14.81,63.),(89.,68.44,FIR),
            (132.,66.,FIR),(135.,68.42,FAWN,True),
            (136.,72.4,BRASS,True),
            (135.36,78.28,(TAR,ENAMEL)),
            (136.,81.51,(TOPAZ,BRASS),True),(134.51,83.,PEACH,True)],TAR,'map')
def cycle(seconds=7.5):
    # Ease in as a hand would push, pass by the marker, coast to rest.
    return [(round(t*seconds,6),180.*(1.-cos(t*pi)),0.,0.)for t in np.linspace(0.,1.,73)]
def makewheel(l=0,spin=False):
    m=Wheel(l)
    base(m,l)
    if spin:m.joint(len(m.faces),'Plate and bearing',O,cycle())
    platter(m,l)
    return m
def make(add):
    add(TITLE,'Potter’s banding wheel','Equipment',
        'pottery bench china wheel enamel brass ceramic clay rings painting decorating turntable tool workshop animated',
        'A hand wheel for painting borders on cups and bowls. Centre on the axis with the working surface 83 mm above the bench. Flat top diameter 269 mm.',
        makewheel,(37.,28.),states=[
        ('turning','One turn','One revolution in 7.5 seconds. Rotate the work about the same Y axis as the plate.',lambda:makewheel(0,True)),
        ('room','Room','The same concentric marks at a smaller size. Centre, axis and height are unchanged.',lambda:makewheel(1)),
        ('room-turning','Turning in the room','One moving node. Timing matches the close model.',lambda:makewheel(1,True)),
        ('distant','Distant','Plain iron plate. One primitive with no maps.',lambda:makewheel(2))],
        summary='A bottle-green casting with a gilt edge, a rubbed iron plate, concentric engraved rings and a brass index. Two draws in motion. A single primitive at rest.')
