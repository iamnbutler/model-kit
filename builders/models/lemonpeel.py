"""Lemon and honey soap, and a glazed rack that drains the underside.
A pressed medallion in the normal map. Placement on four actual ridges.
"""
from smallpress import *
from pavers import Ground,ramp
from finish import normals
from build import part
RACK=.011
SOAP='f1cf83';HONEY='dfa451';SUN='ffd591';GOLD='f6c376'
LEAF='346567';CELADON='99b49c';BLUE='598885';CHALK='f0ead3';LIGHT='e9e2b2';GREEN='5d7976'
def impression():
    n=192
    y,x=np.mgrid[:128,:n]+.5
    u=x-96;v=y-64
    r=np.hypot(u,v)
    mask=1.-ramp(abs(r-39),1.11,3.4)
    # The little star is cut around a raised central pip.
    mask=np.maximum(mask,1.-ramp(r,4,7))
    for k in range(8):
        a=k*tau/8+.147
        dx=cos(a)*u-sin(a)*v-20.3
        dy=sin(a)*u+cos(a)*v
        leaf=1.-ramp(abs(dy/7.7)**1.56+abs(dx/12)**1.56,.55,1.13)
        mask=np.maximum(mask,leaf)
    from scipy.ndimage import gaussian_filter as g
    pore=np.random.default_rng(49).standard_normal(size=x.shape)
    wax=g(pore,.683)*(1.-ramp(abs(u),79,91))*(1-ramp(abs(v),48,57))
    depth=-.00084*mask+.000024*wax
    color=np.minimum(255,255-18*mask+1.23*wax)
    p=Image.fromarray(color.astype('uint8')).convert('RGB').quantize(32,dither=Image.Dither.NONE)
    return Ground(paint=Pixels(p),normal=normals(depth,.000367,.75,False),rough=.373,ao=.006,repeat=False,relief=.81)
def soap(level=0):
    m=impression() if not level else Mesh(rough=.414)
    p=[(73,41,13,0,HONEY),(79,47,15,1.5,HONEY,1),(84,52,16,4,GOLD,1),
       (85,53,16,8,SOAP,1),(84,52,16,19,SOAP,1),(81,49,15,22,SUN,1),(74,42,12,24,SOAP,1)]
    if level==1:p=[p[k] for k in (0,2,4,6)]
    if level==2:p=[p[k] for k in (0,3,6)]
    shell(m,p,n=[3,2,1][level],start=(HONEY,),end=(SOAP,stamp_uv(74,42,0,0,192,128)))
    return m
def tray(level=0):
    m=Mesh(rough=.285,ao=.009 if not level else 0)
    p=[(101,55,14,0,LEAF),(104,58,15,2,BLUE),(112,65,17,4.71,CELADON,1),
       (125,77,19,15,CHALK,1),(126,78,19,19,BLUE,1),(122,74,18,20,LEAF),
       (118,70,17,18,CHALK,2),(108,61,14,8.5,CHALK,2),(102,55,13,6.,CELADON,2)]
    if level==2:
        shell(m,[p[0],p[4],p[5],(104,59,13,11,CHALK)],n=1,start=(LEAF,),end=(CHALK,))
        return m
    if level==1:p=[p[k] for k in (0,2,4,5,7,8)]
    shell(m,p,n=3-level,start=(GREEN,),end=(CELADON,))
    for x in [-32,-11,11,32]:
        if level:m.box(V(x,8.5,0)*.001,(.005,.005,.042),CHALK,skip='y')
        else:
            shell(m,[(9.,46.,4.,5.,CELADON),(6.,44.,2.4,9.5,LIGHT,3),(3.7,42,1.7,11.,CHALK,3)],
              x=x,n=1,end=(CHALK,))
    return m
def onbar(level=0):
    s=[None,'room','distant'][level]
    return [part('soap-rack',state=s),part('lemon-soap',0,RACK,0,0,state=s)]
def make(add):
    add('lemon-soap','Lemon soap','Kitchen','lemon soap bath wash basin bathroom yellow toiletry bar stamp star',
        'A palm-sized moulded bar with a small star pressed into one face. The base rests on the origin.',
        soap,(23.,36.),base=('near','Close'),states=[
         ('room','Room','Smooth mould without the stamp.',lambda:soap(1)),
         ('distant','Distant','A small honey-coloured lozenge.',lambda:soap(2))])
    add('soap-rack','Glazed soap dish','Kitchen','soap rack ceramic dish wash basin bathroom tray green pottery stripes',
        'Four ribs stand 11 mm above the counter, keeping a bar 5 mm clear of the water in the dish.',
        tray,(13.,41.),base=('near','Close'),states=[
         ('room','Room','Plain ribs.',lambda:tray(1)),
         ('distant','Distant','A smooth inner seat at the same height.',lambda:tray(2))])
    add('clean-hands','Soap on a dish','Kitchen','bar sink wash basin soap bath dish lemon pottery glazed',
        'A pressed yellow bar on a green ceramic soap dish.',onbar(),(39.,38.))
