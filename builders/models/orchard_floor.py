"""A patch of low summer turf beside flagstones. The repeat aligns
with two runs of pavement. Model the tufted edge, keep the planting
patch level and leave the fine straw and clods in a shared material.
The back edge is Z=0. The entire perimeter is at ground height."""
from closework import stock,plane_field,normals,quantise,fabric_orm,ramp
from mesh import *
from scipy.ndimage import gaussian_filter
from functools import lru_cache
from finish import Pixels,Surface
import random
KEY='orchard-earth'
XW=3.24
ZD=2.886
PATCH=.026
UVPERIOD=3
CELL=V(XW,0,ZD)/8
@lru_cache
def mulch():
    # Leaves dry in little russet patches. Derive the micro relief,
    # colour edge, cavity tint and roughness from the same shapes.
    n=256
    y,x=np.mgrid[:n,:n]+.5
    clay=plane_field(n,907,[(.54,9.3,7.8),(.496,28.74,38.1),(.53,3.96,3.01),(.35,1.38,1.51)])
    chalk=plane_field(n,814,[(.58,.58,.48),(.53,1.65,1.77),(.22,2.96,2.13)])
    fur=plane_field(n,86,[(.43,25.,24.),(.47,9.31,7.83),(.47,3.43,4.66)])
    fault=plane_field(n,552,[(.64,3.2,3.2),(.48,.68,.48),(.27,1.6,1.31)])
    moss=ramp(.637*fur+.518*clay+.214*chalk,-.236,.762)
    grit=ramp(fault-.32*clay+.31*chalk,1.371,2.582)
    pit=ramp(-chalk-.16*fault,1.341,2.169)
    # Draw each little straw into an oriented local rectangle and
    # wrap the samples, including those crossing two boundaries.
    blades=np.zeros((n,n))
    ochre=blades.copy()
    rng=np.random.default_rng(47319)
    for i in range(1974):
        u,v=rng.uniform(0.,n,2)
        length=rng.uniform(2.,11.91)
        w=rng.uniform(.36,1.336)
        bend=rng.uniform(-.26,.23)
        angle=rng.normal(-.613,1.317)
        f=rng.uniform(.29,.81)
        rare=i%11==1
        d=int(math.ceil(length*.62+2*w))
        j,k=np.ogrid[-d:d+1,-d:d+1]
        dx=k-u+int(u)+.5
        dy=j-v+int(v)+.5
        a=(dx*cos(angle)+dy*sin(angle))/length
        b=(dy*cos(angle)-dx*sin(angle))+bend*length*(a*a-.25)
        w*=1.32 if rare else 1.
        inside=1-ramp(abs(b)/w+1.3*abs(a)**1.93,.14,1.17)
        blade=inside*(1-ramp(abs(a),.35,.536))
        idx=((int(v)+j)%n,(int(u)+k)%n)
        dst=ochre if rare else blades
        dst[idx]=np.maximum(dst[idx],f*blade)
    c=np.array([211.,196.,171.])+(np.array([197.,209.,149.])-np.array([211.,196.,171.]))*moss[...,None]
    c+=np.array([32.,43.,19.])*blades[...,None]+np.array([74.,61.,20.])*ochre[...,None]
    value=.91+.037*clay+.043*chalk+.046*fault+.12*grit-.171*pit+.064*fur
    z=.00106*clay+.00074*fault+.00034*chalk+.0019*grit-.00123*pit+.0024*blades+.00157*ochre
    rough=np.clip(.844+.069*chalk-.164*grit-.131*ochre-.059*blades,.49,.97)
    ao=np.clip(1-.176*pit-.022*abs(clay),.77,1.)
    return quantise(c*value[...,None]),normals(z,XW/n/UVPERIOD,.628),fabric_orm(rough,ao)
def location(x,z):
    return V(x*XW,0,(z+.5)*ZD)
def sample(x,z,l):
    # Normalized position measured from centre of the bed. Cyclic
    # tint agrees exactly along all four boundaries.
    a=max(abs(x),abs(z))
    belt=ramp(a,.125,.25)*(1.-ramp(a,.356,.5))
    r=math.hypot(x,z)
    def wave(i,j,k):return sin(tau*i*x+tau*j*z+k)
    arcs=.5*wave(2,1,1.147)+.418*wave(3,-2,4.22)+.232*wave(4,5,3.106)
    pore=(.0081*wave(4,-3,1.18)+.009*arcs) if not l else .007*arcs
    h=PATCH*(1.-ramp(a,.25,.50))+pore*belt
    green=ramp(r+.071*arcs,.101,.312)
    soil=blend('865731','a47848',float(ramp(arcs,-.715,1.)))
    cover=blend('69743c','a39a4d',float(ramp(.713*arcs+.37*wave(1,2,.38),-.63,.813)))
    c=blend(soil,cover,green)
    return location(x,z)+h*Y,tint(c,1.+.119*arcs)
def foliage(m,t,level):
    # Cast to the actual triangles so every blade grows from the surface
    # regardless of the number of vertices underneath.
    sc=EmbreeScene()
    hold=TriangleMesh(sc,np.ascontiguousarray(t,dtype='f'))
    def plant(points):
        v=np.array(points)
        d=sc.run(np.ascontiguousarray(v+Y*.15,dtype='f'),np.tile(-Y,(len(v),1)).astype('f'),query='DISTANCE')
        assert np.max(d)<.155
        return v+Y*(.1500003-d[:,None])
    rng=random.Random(571)
    for j in range(42):
        while True:
            x,z=rng.uniform(-.451,.451),rng.uniform(-.446,.446)
            if max(abs(x),abs(z))>.21:break
        root=location(x,z)
        scale=rng.uniform(.061,.129)
        offset=rng.uniform(.0,6.28)
        for k in range(7):
            theta=offset+k*2.39996
            dx=V(cos(theta),0.,-sin(theta))
            tangent=np.cross(dx,Y)
            base=root+dx*rng.uniform(.0,.021)
            length=rng.uniform(.61,1.147)*scale
            radius=rng.uniform(.056,.119)*length
            lean=rng.uniform(.144,.787)
            tip=V(0.,1.-.578*lean,0.)+dx*lean+tangent*rng.uniform(-.23,.12)
            end=rng.choice(['b2ad49','a1a743','acb054','95a438','bbb646','cdc051','a1b358'])
            if level and (j%2 or k>=4):continue
            p,q=plant([base-radius*tangent,base+radius*tangent])
            c=tint('858435',.743)
            if not level and k in (1,2,5):
                mid=.5*(p+q)+(Y*.197+tip*.436)*length
                a,b=mid+.68*(p-q)*.5,mid-.68*(p-q)*.5
                m.face([p,q,b,a],[c,c,'90923c','9ea23d'],Y+.31*dx,uv=uvbox(33.,61.,2.,9.))
                m.face([a,b,.5*(p+q)+tip*length],['9ea23d','90923c',end],Y+.26*dx,
                        uv=[(33.,61.),(35.,61.),(34.,55.)])
            else:
                m.face([p,q,.5*(p+q)+tip*length],[c,c,end],Y+.37*dx,uv=[(33.,71.),(35.,71.),(34.,56.)])
def tile(l=0):
    n=(14,8,6)[l]
    if l==2:
        im=mulch()[0].convert('RGB').resize((64,64),Image.Resampling.BOX).quantize(64,dither=Image.Dither.NONE)
        m=Surface(paint=Pixels(im),rough=.827)
        m.tile=64
    else:m=stock(mulch(),l==1,.826,both=True)
    # Seven or nine or fifteen stations. The middle span is held level
    # for a trunk or the bottom of a generous pot.
    axis=np.r_[np.linspace(-.5,-.125,n//2),0.,np.linspace(.125,.5,n//2)]
    g={}
    for j,a in enumerate(axis):
        for k,b in enumerate(axis):
            u=V((a+.5)*UVPERIOD,(b+.5)*UVPERIOD)*m.tile
            normal=Y
            if .125<max(abs(a),abs(b))<.5:
                e=.0031
                x=sample(a+e,b,l)[0]-sample(a-e,b,l)[0]
                z=sample(a,b+e,l)[0]-sample(a,b-e,l)[0]
                normal=unit(np.cross(z,x))
            g[j,k]=(*sample(a,b,l),u,normal)
    for j in range(n):
        for k in range(n):
            cells=[(j,k),(j,k+1),(j+1,k+1),(j+1,k)]
            if (j+k)%2:cells=cells[1:]+cells[:1]
            p,c,uv,norm=map(np.array,zip(*(g[h]for h in cells)))
            m.face(p,c,Y,uv=uv,norm=norm)
    if l<2:
        p,_,_,_,f=m.arrays()
        foliage(m,p[f].astype(float),l)
        m.ao=.039 if not l else .015
    return m
def make(add):
    add(KEY,'Summer orchard floor','Nature',
        'garden turf grass earth dirt ground tile planting soil tree orchard patch verge mulch summer moss',
        'The back edge measures 3.24 m and the bed projects 2.886 m. Repeat in either direction. Centre a trunk on the flat patch at X 0, Y 0.026 and Z 1.443 m.',
        tile,(26,43),base=('near','Near'),states=[
            ('room','Garden','Half as many tufts and a coarser surface. Same planting patch.',lambda:tile(1)),
            ('distant','Distant','Low relief, no upright grass. One small tile.',lambda:tile(2))],
        summary='One opaque material. Tiled grit, mulch and straw follow the low relief. Edges meet a footway at ground height.')
