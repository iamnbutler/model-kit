"""Paint residue in porcelain, drawn in plan so the returned lip does not
stretch the coat. In the full bowl the meniscus is its own short turn.
"""
from mesh import *
from finish import Surface,Pixels,matte
from pavers import cloud,ramp
from scipy.ndimage import map_coordinates
from closework import plane_field,quantise
from scrollware import turning,surface
from metalpress import pressing
import random

def radial(zone,theta,r,y):
    if zone=='outer':return (.025,.025)
    t=.461*r/59.6
    return (.5+t*sin(theta),.5+t*cos(theta))
@lru_cache
def strokes(mode):
    n=384
    q=np.random.default_rng(523)
    y,x=np.mgrid[:n,:n]+.5
    u=(x/n-.5)*59.6/.461
    v=(y/n-.5)*59.6/.461
    r=np.hypot(u,v);a=np.arctan2(v,u)
    dust=cloud(n,143,[(.39,.33),(.57,.916),(.435,1.87)])
    clouding=cloud(n,65,[(.33,6.2),(.65,17.59),(.29,38.89)])
    comb=plane_field(n,415,[(.49,16,.73),(.57,34,10.51),(.29,4,.29)])
    # Painted ring at the outer edge. Fine pinpricks break the line.
    light=rgb('f6ecdc')*(1+(.004*dust+.008*clouding)[:,:,None])
    chalk=light.copy()
    def coat(img,c,alpha):
        img+=(np.asarray(rgb(c))-img)*np.minimum(1.,np.maximum(0.,alpha))[:,:,None]
    ring=r+clouding*.064+.038*dust
    coat(chalk,'a57035',ramp(ring,56.88,57.01)-ramp(ring,57.73,57.93))
    coat(chalk,'254563',ramp(ring,55.31,55.47)-ramp(ring,55.9,56.1))
    rough=.252+.016*dust
    if mode!='clean':
        # A few old tide lines and pigment carried by the ferrule.
        lo=np.hypot((u+4.2)/.911,v-2.35)+comb*.42
        line=(ramp(lo,41.63,42.61)-ramp(lo,42.63,43.05))
        coast=ramp(ring+.25*dust,45.4,46.4)-ramp(ring+.15*comb,46.41,46.76)
        coat(chalk,'355885',.29*line+.526*coast)
        coat(chalk,'7292bf',(.22+.113*comb+.059*dust)*(1-ramp(r+clouding*.38,44.94,46.84)))
        for px,py,r0 in [(-28,39,.66),(-31,37,1.4),(-32,42,.572),(43,-18,1.26),(46,-19,.73),(-39,-28,.45),
                          (18,-47,1.1),(18,-49,.42),(16,-48,.73),(19,-46,.38)]:
            f=np.hypot(u-px,v-py)+dust*.081
            coat(chalk,'183b78',.814*(1-ramp(f,r0*.8,r0*1.12)))
        swipe=np.hypot(.44*(u+11),v+.406*u-3.13+np.sin(u*.24)+comb*.29)
        body=(1-ramp(swipe,4.33,15.3))*ramp(u,-45,-36)
        coat(chalk,'1f477b',body*(.46+.16*comb+.04*dust))
    if mode=='mixing':
        light=chalk.copy()
        # The wash fans out in a curved stroke and settles at its rim.
        d=np.hypot(u+5.2+clouding*.431,v-3.2+clouding*.41)
        # A vortex left by the brush a moment after it leaves the dish.
        a=np.arctan2(v-3.2,u+5.2)
        phi=a+3.64*np.exp(-d*d*.00121)+.011*clouding
        t=np.sin(phi)*d
        h=np.cos(phi)*d
        field=plane_field(n,242,[(.2,18,2.4),(.56,26,6.31),(.28,41,14.78)])
        wash=map_coordinates(field,[n*.5+2.84*t,n*.5+2.84*h],order=1,mode='grid-wrap')
        k=ramp(t+.7*clouding-2*np.sin(h*.146),-12,1.68)*(1-ramp(t-.55*clouding,3,10.81))
        swirl=.57+.21*wash+.21*k-.176*np.sin(.39*t+.047*h)*np.exp(-d*d*.0021)
        density=np.clip(swirl-.068*clouding+.013*dust+.21*ramp(r,34,43),0.,1.)
        lake=rgb('aecfe7')+(rgb('0f316f')-rgb('aecfe7'))*density[:,:,None]
        coat(light,lake,.966*(1-ramp(r,42,44)))
        coat(light,'1b3577',.41*ramp(ring,41,42.1)*(1-ramp(ring,43.2,43.67)))
        chalk=light
        rough+=(.086-rough)*(1-ramp(r,42.92,43.6))
    chalk[:18,:18]=rgb('fff7e9')
    # Reduce the material mask independently from full-colour pigment.
    low=rough.reshape(128,3,128,3).mean((1,3))
    return quantise(chalk),matte(np.round(low*100)/100)

def wash(level='mixing'):
    if level=='distant':
        m=Mesh(rough=.333)
        pressing(m,[(0,0,'c39969'),(36,0,'e6d5b6'),(59,15,'f5e7c7'),(55,17,'bb9857'),
            (43,10.6,'e5d7bc'),(41,10.47,'425792'),(0,10.47,'7283a3')],12)
        return m
    m=surface(strokes(level))
    under=[(0,1.38),(27.21,1.38),(28.16,0),(33.38,0),(34.61,1.6),(36.2,2.97),(43.42,4.34),
         (50.89,7.09),(56.64,11.41),(58.98,14.43)]
    rim=[(59.6,16.5),(59.1,17.67),(58.15,18.03),(56.61,17.92),(54.78,16.09),
        (51.11,13.67),(47.69,11.84),(43.52,10.41)]
    if level=='mixing':
        inside=[(42.75,10.03),(41.3,9.85),(39.71,9.82),(0,9.82)]
    else:
        inside=[(38.14,9.1),(30.64,7.67),(23,7.1),(0,6.87)]
    q=under+rim+inside
    zones=['outer']*(len(under)-1)+['lip']*len(rim)+(['tea'] if level=='mixing' else ['lip'])*len(inside)
    def tone(z,r,y,c):
        if z=='outer' and y<2.42:return 'd0b790' if y<.01 else 'ddc49c'
        return 'ffffff'
    turning(m,q,zones,28,uvmap=radial,paint=tone)
    return m
def make(add):
    add('wash-dish','Blue in a mixing dish','Tools','pigment cobalt brush paint glaze wash mixing dish ceramic pottery workshop watercolour artist bowl porcelain',
        'A blue wash spreading across a shallow porcelain dish. Inside edge of the pool at Y 9.82 mm. Vertical axis through the foot.',
        wash,(13,52),base=('mixing','Wet wash'),states=[
            ('dry','Dry tide marks','Drained, with a trace of blue under the rim.',lambda:wash('dry')),
            ('clean','Clean','Washed porcelain with an ink-blue and ochre double stripe.',lambda:wash('clean')),
            ('distant','Distant','Twelve sides and a level pool in vertex colour.',lambda:wash('distant'))],
        summary='One closed outer surface. Low roughness over the wet pigment. A planar transfer keeps the edge of the wash continuous.')
