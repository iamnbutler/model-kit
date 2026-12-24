"""Long white-lead brush marks on timber. Colour lives on the wood,
in vertices, with a common greyscale repeat for grain and paint wear.
A small island near (6,6) is reserved for polished metal fittings.
"""
from movable import *
from closework import plane_field,fabric_orm,quantise,cloud,ramp
from finish import normals,matte,Pixels
from scipy.ndimage import map_coordinates
from pinework import plank,PITCH

@lru_cache(None)
def milkpaint():
    n=320
    y,x=np.mgrid[:n,:n]+.5
    thin=plane_field(n,929,[(.41,16.3,.77),(.23,26.4,.456),(.24,31.,1.364),(.26,11.,.84)])
    scratch=plane_field(n,322,[(.48,5.,.37),(.53,4.,.73),(.4,19.,.64)])
    wear=cloud(n,119,[(.43,1.07),(.39,3.84),(.63,8.39),(.19,19.74)])
    dirt=cloud(n,736,[(.691,.67),(.43,1.36),(.37,4.7)])
    brush=plane_field(n,127,[(.479,14.68,1.832),(.42,19.,5.73),(.81,37.,12.2)])
    ripple=plane_field(n,411,[(.567,9.66,5.47),(.46,15.16,7.8),(.71,32.,18.65)])
    p=y+1.32*ripple
    field=lambda t:map_coordinates(t,[p,x],order=1,mode='grid-wrap')
    streak=field(thin)
    tooth=field(scratch)
    holes=ramp(dirt+.414*streak+.487*tooth,1.86,2.748)
    raw=ramp(tooth*.76+wear*.63+brush*.19,1.42,2.21)
    sunlight=ramp(streak+.21*dirt-.17*brush,1.1,1.963)
    growth=np.sin(tau*p*29./n+np.sin(tau*p*11./n)+.721*brush)
    glaze=.927+.042*streak+.036*tooth+.016*dirt+.031*brush+.027*wear+.0138*growth-.407*holes+.118*sunlight-.193*raw
    base=rgb('faf8f4')*glaze[:,:,None]+raw[:,:,None]*V(14,-6,-22)
    depth=.000062*streak+.000035*tooth+.000008*growth+.000017*dirt-.000053*holes-.000086*raw+.000013*sunlight
    rough=.557+.082*dirt+.062*tooth+.078*raw+.049*wear
    metal=np.zeros_like(y)
    base[:14,:14]=255
    depth[:14,:14]=.0
    metal[:14,:14]=.831
    rough[:14,:14]=.31
    def halve(x):return np.round(x.reshape(160,2,160,2).mean((1,3))*23)/23
    return quantise(base),normals(depth,PITCH/n,.614),matte(halve(rough),metal=halve(metal))

def painted(level=0):
    if level==2:im=norm=orm=None
    else:
        im,norm,orm=milkpaint()
        if level:
            im=im.convert('RGB').resize((112,112),Image.Resampling.LANCZOS).quantize(43,dither=Image.Dither.NONE)
            norm=orm=None
    m=Finish(ao=[.089,.066,.037][level],rough=.628,paint=Pixels(im) if im else None,
             normal=norm,orm=orm,relief=.781,repeat=True)
    m.tile=im.width if im else 1
    m.lod=level
    return m
def timber(m,at,dimensions,color,axis=None,*,skip='',phase=(0,0),b=0,R=None):
    a=V(*at)*.001
    q=V(*dimensions)*.001
    if m.lod==2:
        m.box(a,q,color,skip=skip,R=R)
        return
    if axis is None:axis=np.argmax(q)
    # The helper's skip tags are local to a board after turning the grain.
    s=skip
    if axis:s=s.translate(str.maketrans('XxYyZz','yYXxZz' if axis==1 else 'zZYyXx'))
    phi=np.array(phase)+np.array(((a[0]+a[2]*.537)*.98,(a[1]-.63*a[2])*.81))
    first=len(m.faces)
    plank(m,a,q,axis=int(axis),color=color,phase=phi,skip=s,radius=b*.001 if not m.lod else 0,R=R)
    retile(m,first)

def retile(m,first):
    if m.lod==2:return
    for _,_,uv,*_ in m.faces[first:]:
        a,b=uv[:,1].min(),uv[:,1].max()
        height=min(m.tile*.892,b-a)
        room=m.tile*.909-height
        uv[:,1]=(uv[:,1]-a)*(height/max(1.e-6,b-a))+m.tile*.067+(a%room)
