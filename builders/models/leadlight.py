"""Leaded casements, with lattice refraction baked into each little light."""
from lightwell import glazed_room
from mesh import *
from colors import *
from surfaces import board
from mortar import paste,white
from projectors import panel
from scipy.ndimage import map_coordinates
from build import part
import random

def diamond(image,size=(160,222),div=6,lit=True):
    # Slumped panes distort the picture behind each diamond. Keep the lead
    # dark at night by cutting a second mask for emission before filtering.
    a=np.array(image.convert('RGB'),dtype=float)
    w,h=size
    ss=3
    v,u=(np.mgrid[0:h*ss,0:w*ss]+.5)/ss
    dx=w/div
    dy=dx*1.484
    i=u/dx+v/dy
    j=u/dx-v/dy
    ka=np.floor(i)
    kb=np.floor(j)
    phase=ka*91.7+kb*91-3.33*ka*kb
    du=.82*np.cos(phase*21)-.55*(i-ka)
    dv=.78*np.sin(phase*.83)-.59*(j-kb)
    x=(u+du)*a.shape[1]/w-.5
    y=(v+dv)*a.shape[0]/h-.5
    rgb0=np.stack([map_coordinates(a[:,:,k],(y,x),order=1,mode='nearest') for k in range(3)],axis=-1)
    col=rgb0*(1+.081*np.sin(phase*2.45))[:,:,None]
    t=(.04+.025*np.sin(phase*3.91)+.061*((v*.43+u)%66<10))[:,:,None]
    col+=(rgb('b7cccd')-col)*t
    bars=np.minimum(abs(i-np.rint(i)),abs(j-np.rint(j)))*dx
    rim=(bars<.877)
    tin=(bars>=.877)&(bars<1.217)&(np.minimum(i-ka,j-kb)<.11)
    emit=np.clip((col-33)*1.29,0,255)
    col[tin]=rgb('af9973') if lit else rgb('9d9c87')
    col[rim]=rgb('463632') if lit else rgb('27343b')
    emit[tin|rim]=0
    def resolve(c):return Image.fromarray(c.reshape(h,ss,w,ss,3).mean(axis=(1,3)).clip(0,255).astype('uint8'))
    return resolve(col),resolve(emit)
@lru_cache(None)
def glasspaper(style):
    p=Paint(192,256,ss=2)
    image,mask=diamond(glazed_room(style),lit=style==0)
    paste(p,image,16,6,pad=4)
    if not style:
        p.light=Paint(192,256,ss=1,bg='000000')
        paste(p.light,mask,16,6,pad=4)
    board(p,(2,234,188,20),'72452b',random.Random(112),knots=3,ends=True)
    return p

def light(style=0,far=False):
    m=Mesh(ao=.064,rough=.619,paint=glasspaper(style),glow=(1,.92,.849) if not style else None)
    def oak(x,y,z,w,h,d,t=1,skip='z'):
        uv=uvbox(4,235,183,17)
        if w<h:uv=uv[1:]+uv[:1]
        m.box((x,y,z),(w,h,d),tint('523125',t),skip=skip,uvs={'Z':uv},tones={'Z':tint(white,t),'Y':tint(oak_color,t)})
    oak_color='a06b43'
    m.plane(V(0,.797,.034),1.026,1.367,white,uv=uvbox(16,6,160,222))
    oak(0,.055,.109,1.224,.11,.218,1.11)
    oak(0,1.529,.085,1.211,.118,.17,1.059)
    oak(0,1.549,.183,1.214,.042,.026,1.26)
    oak(0,.117,.071,1.135,.024,.142,.82)
    for j,x in enumerate((-.547,0,.547)):
        oak(x,.798,.066 if j!=1 else .055,.082 if j!=1 else .057,1.351,.132 if j!=1 else .11,.941,'zyY')
    for s in (-1,1):
        m.box((s*.493,.798,.061),(.027,1.343,.059),oak_color,skip='Yyz')
    oak(0,1.118,.047,1.019,.054,.094,.889,'Xxz')
    m.box((0,1.099,.102),(1.02,.017,.017),brass,skip='z')
    # Tiny brass fastener and two pintles. All details on one material.
    for y in [.321,1.281]:
        for s in [-1,1]:
            m.box((s*.547,y,.144),(.076,.036,.024),'50322a',skip='z',tones={'Y':brass})
    m.box((0,.69,.121),(.031,.112,.022),bronze,skip='z')
    m.box((.029,.688,.144),(.091,.023,.032),brass,R=rot(7,Z),tones={'Y':gold})
    if far:
        return panel(m,(-.606,0,.606,1.588),(72,96),z=.089,q=3)
    return m

def make(add):
    add('diamond-light','Pair of leaded lights','Architecture','casement diamond lead lattice glass window glowing light amber night street timber geranium curtain',
        'Oak frame with a brass latch and two rows of rippling diamond panes. Mount on a blank wall at the underside of the sill. Fits between the jetty posts.',
        light,(23,9),base=('lamp','Lamplight'),states=[
        ('day','Blue sky','Reflected chimneys in the glass.',lambda:light(1)),
        ('drawn','Drawn curtains','Pale fabric behind unlit glass.',lambda:light(2)),
        ('distant','Distant lamplight','Small painted oak frame with a separate light mask.',lambda:light(far=True)),
        ('distant-day','Distant daylight','Reflections and frame on a single surface.',lambda:light(1,True))])
