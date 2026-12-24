"""The finish chart for a small writing table. The same coordinates
can be used for the black glass, hammered copper and turned wood.
Use the full chart and relief only at hand distance. The short range
survives as vertex colour alone when the service is a few pixels tall.
"""
from mesh import *
from finish import Pixels,Surface,normals,matte
from PIL import Image
from dataclasses import dataclass
from scipy.ndimage import gaussian_filter
from functools import lru_cache
from math import pi,tau
TREE=0
RIM=1
BRIGHT=2
JADE=3
INK=4
POOL=5
GUN=6
RUSSET=7
TYPES=['784526','bc793a','efc46f','1d675f','18323c','0f1423','7f897e','63261e']
POLISH=[.42,.339,.233,.267,.186,.121,.259,.518]
METAL=[.0,.796,.881,.036,.0,.0,.735,.0]
SIZE=(192,160)
def ease(x):
    a=np.clip(x,.0,1.)
    return a*a*(3.-2.*a)
def varnish(a):
    p=np.rint(a).clip(0.,255.).astype('u1')
    return Image.fromarray(p).quantize(137,dither=Image.Dither.NONE).convert('RGB')
@lru_cache(None)
def sheet():
    w,h=SIZE
    r=np.random.default_rng(165521)
    y,x=np.mgrid[:h,:w]+.5
    grain=r.normal(size=x.shape)
    def field(s):return gaussian_filter(r.normal(size=x.shape),s)*np.sqrt(np.prod(np.atleast_1d(s)))
    j=np.where(y<65.,TREE,np.where(y<96.,RIM,np.where(y<126.,JADE,GUN)))
    j=np.where((y>=65.)&(y<96.)&(x>116.),BRIGHT,j)
    j=np.where((y>=96.)&(y<126.)&(x>98.),INK,j)
    j=np.where((y>=126.)&(x>73.),POOL,j)
    j=np.where((y>=126.)&(x>121.),RUSSET,j)
    g=x*.103+y*.009
    w0=y+3.7*np.cos(x*.057+np.sin(y*.041))+.513*np.sin(g*1.54+y*.361)
    eye=np.exp(-((x-119.)/32.)**2-((y-37.)/8.)**2)
    w0+=1.3*field((1.461,10.216))+7.8*eye
    w0+=.032*x
    k=np.sin(w0*.573+.285*np.cos(x*.284))+.284*np.cos(w0*.821)
    pore=field((.335,2.731))
    ticks=ease((pore-.23)*5.1)
    oak=1.-.184*k-.213*eye-.086*ticks+.047*grain-.064*np.cos(w0*2.664)
    light=np.maximum(field((1.733,2.221)),.0)
    oil=np.maximum(np.cos(.533*x+.143*y+.319*np.cos(y*.3)),.0)
    ripple=np.sin(x*.237-y*.417+field((1.31,1.27)))
    agate=1.+.286*ripple+.618*ease((ripple-.613)*4.)+.221*oil
    c=np.array([rgb(z)for z in TYPES])[j]
    brass=(j==RIM)|(j==BRIGHT)
    mul=np.where(j==TREE,oak,np.where(brass,1.-.185*light+.043*grain,
               np.where(j==JADE,agate,np.where(j==INK,.813+.14*oil+.566*light,1.+.01*grain))))
    tex=varnish(c*np.clip(mul,.341,2.43)[:,:,None])
    heights=np.where(j==TREE,-.093*ticks+.018*grain-.0231*k,np.where(brass,-.063*light+.023*grain,
               np.where(j==JADE,.024*agate,.0)))
    rough=np.array(POLISH)[j]+np.where(brass,.072*light,np.where(j==TREE,.057*ticks,.019*oil))
    orm=matte(rough,metal=np.array(METAL)[j]).convert('RGB')
    bump=normals(heights,.263,.51,wrap=False).convert('RGB')
    return tex,bump,orm
def chart(l):
    if l==2:return Mesh(rough=.431,metal=.179)
    tex,bump,orm=sheet()
    if l==1:
        def low(q):return q.resize((96,80),Image.Resampling.LANCZOS)
        return Surface(rough=.353,paint=Pixels(low(tex)),repeat=False,orm=low(orm))
    return Surface(rough=.313,paint=Pixels(tex),orm=orm,normal=bump,repeat=False)
def tex(material,uv,l):
    if l>=2:return np.asarray(uv,float)
    box=[(4.,5.,188.,60.),(4.,69.,111.,91.),(121.,69.,186.,91.),(4.,100.,93.,121.),
        (103.,100.,187.,121.),(78.,130.,116.,156.),(5.,130.,68.,156.),(126.,130.,187.,156.)][material]
    return (box[:2]+np.clip(uv,.0,1.)*V(box[2]-box[0],box[3]-box[1]))/(2.**l)
def face(m,l,points,ink,side=None,coords=None,warm=1.,smooth=None):
    p=np.array(points)*.001
    c=tint(TYPES[ink] if l==2 else'ffffff',warm)
    if coords is None:coords=map_face(np.array(points))
    m.face(p,c,side=side,uv=tex(ink,coords,l),smooth=smooth)
def map_face(points):
    # Project onto the plane least distorted by this particular cut.
    q=points
    v=np.abs(np.cross(q[1]-q[0],q[-1]-q[0]))
    axes=[[2,1],[0,2],[0,1]][int(np.argmax(v))]
    patch=q[:,axes]
    return .034+.932*(patch-patch.min(0))/np.maximum(1.e-7,np.ptp(patch,axis=0))
def circle(n,r,y,yaw=.0):
    a=np.arange(n)*(tau/n)+yaw
    return np.column_stack([r*np.sin(a),np.full(n,y),r*np.cos(a)])
def ring(n,y,radius,square=.0):
    theta=(np.arange(n)+(.0 if n==12 else .5))*(tau/n)
    x=np.sin(theta)
    z=np.cos(theta)
    w=radius*(1.-square+square/np.maximum(abs(x),abs(z)))
    return np.column_stack([w*x,np.full(n,y),w*z])
def strip(m,l,v,w,finish,t=.0,T=1.,fade=1.,smooth=None):
    # The loops travel clockwise from +Z toward +X. The sequence
    # runs up an outer side, across the top, down inside and back.
    n=len(v)
    assert n==len(w)
    for j in range(n):
        i=(j+1)%n
        a,b=j/n,(j+1)/n
        uv=np.array([(a,t),(b,t),(b,T),(a,T)])
        p=[v[j],v[i],w[i],w[j]]
        face(m,l,p,finish,None,uv,fade,smooth)
def bottle(m,l,n,profile,down=INK,up=INK):
    q=None
    for h,r,s,k,shade,smooth in profile:
        p=ring(n,h,r,s)
        if q is None:face(m,l,p,down,-Y)
        else:strip(m,l,q,p,k,fade=shade,smooth=smooth)
        q=p
    face(m,l,q,up,Y)
def levels():return [None,'room','distant']
def add3(add,name,title,category,tags,description,summary,create,look):
    add(name[3:],title,category,tags,description,create,look,summary=summary,
        base=('near','Close'),states=[('room','Room','A smaller chart and simpler setting.',lambda:create(1)),
         ('distant','Distance','Vertex colour for the other side of the room.',lambda:create(2))])
