"""Old workroom boards. Ground and bench are level where they carry props.
All maps are procedural repeats. Bevels continue to catch light at the ends.
"""
from mesh import *
from colors import *
from closework import stock,plane_field,fabric_orm,quantise,normals
from pavers import cloud,ramp
from scipy.ndimage import map_coordinates
from build import part
import random

WHITE='ffffff'
COURSE=.732
PITCH=.244
BENCH=.824
WIDTH=1.588
DEPTH=.646
@lru_cache
def aged(seed=772):
    # Short ragged bands of summer and winter grain. A soft wet brush has
    # pushed clay dust into checks. The front arris is rubbed clean by arms.
    n=512
    y,x=np.mgrid[:n,:n]+.5
    grade=plane_field(n,seed,[(.65,27,5.3),(.36,16,2.4),(.77,67,20.6)])
    erosion=cloud(n,seed+91,[(.44,.58),(.48,2.08),(.58,6.1),(.33,16.7)])
    grain=plane_field(n,seed+1,[(.78,2.75,.46),(.45,7.13,.45),(.57,44.2,.74)])
    rays=plane_field(n,seed+2,[(.44,19,.31),(.63,7,.58),(.8,3,.737)])
    noise=cloud(n,seed+3,[(.67,.15),(.47,.64),(.4,1.63)])
    long=plane_field(n,seed+4,[(.34,6.8,2.2),(1.12,24,9.39),(2.67,52,53)])
    dust=cloud(n,seed+6,[(.38,.68),(.52,2.2),(.54,6.13),(.3,17.31)])
    pool=cloud(n,seed+14,[(.62,5.17),(.55,28),(.34,11)])
    knobs=np.zeros_like(long)
    q=random.Random(seed)
    for _ in range(4):
        u=q.uniform(98,400);v=q.uniform(100,400);w=q.uniform(9.21,26.1)
        i=((x-u+256)%n-256)/w;j=((y-v+256)%n-256)/(w*.29)
        r=np.hypot(i,j)
        e=np.exp(-r**2*.172)
        long-=e*(y-v)*.56
        knobs+=(1-ramp(r+.1*dust,.42,.99))+.246*np.cos(r*19+.51*dust)*e
    v=y+long
    along=lambda a:map_coordinates(a,[v,x],order=1,mode='grid-wrap')
    a=along(grain);b=along(rays)
    growth=np.cos(tau*v*37/n+.64*grade+np.sin(tau*v*6/n))
    earlywood=ramp(growth,.817,1.)
    pores=ramp(-1.17*a-.64*b+.38*noise,1.52,3.2)
    check=ramp(a+.26*noise-.41*grade,1.74,2.81)
    scrape=ramp(-noise+.56*erosion+raygrain(x,y),1.7,3.75)
    chalk=ramp(pool+.77*dust+.143*noise,1.14,2.66)
    tone=.98+.076*grade+.037*growth-.055*earlywood+.034*dust-.38*pores+.067*noise-.049*b+.067*a+.142*check-.26*knobs+.13*scrape
    c=rgb('957353')+(rgb('b88955')-rgb('957353'))*ramp(erosion-.18*grade,-1.6,2)[:,:,None]
    c=c*tone[:,:,None]
    clay=rgb('e5d8af')*(1-.064*noise)[:,:,None]
    c+=(clay-c)*(.447*chalk)[:,:,None]
    z=.000069*a-.000048*b+.000035*noise-.00032*pores+.00002*growth+.000154*check-.00015*knobs-.000039*earlywood+.00006*chalk
    info=fabric_orm(.653+.079*noise+.182*chalk+.14*pores-.049*check-.041*b,np.clip(1-.23*pores-.075*knobs,.51,1))
    return quantise(c),normals(z,PITCH/n,sigma=.65),info
def raygrain(x,y):
    return .21*np.sin(y*.29+x*.1)+.22*np.sin(y*.65+x*.169)

def plank(m,at,size,*,axis=0,color=WHITE,phase=(0,0),R=None,skip='',radius=0):
    # Long axis x with every face oriented along the same grain. Wrap the
    # flecks around four edges before rotating the board into place.
    R=(np.eye(3) if R is None else R)@[np.eye(3),rot(90,Z),rot(-90)][axis]
    w,h,d=np.asarray(size)[[0,1,2] if axis==0 else [1,0,2] if axis==1 else [2,1,0]]
    tex=m.tile/PITCH
    u,v=phase
    pts=rect(d,h,radius)
    a=[at+R@V(-w*.5,y,z) for z,y in pts]
    b=[at+R@V(w*.5,y,z) for z,y in pts]
    # In y-z space the midpoints on the rectangular section also give a
    # reliable orientation for the small chamfer faces.
    tags='y:Z:Y:z:' if radius else 'yZYz'
    cum=v
    for j,(y1,y2) in enumerate(pts):
        k=(j+1)%len(pts)
        wid=np.linalg.norm(a[k]-a[j])
        if tags[j] not in skip:
            shade=.96 if tags[j]==':' else 1
            m.face([a[j],b[j],b[k],a[k]],tint(color,shade),side=(a[j]+b[k])*.5-at,uv=uvbox(u*tex,cum*tex,w*tex,wid*tex))
        cum+=wid
    for row,sg,tag in [(a,-1,'x'),(b,1,'X')]:
        if tag not in skip:
            m.face(row,tint(color,.849),sg*R[:,0],uv=[((q+u)*tex,(r+v)*tex) for q,r in pts])

def boards(far=False):
    m=stock(aged(),far,.71)
    size=COURSE
    step=size/6
    tex=m.tile/PITCH
    rng=random.Random(421)
    spans=[.057,.13,.04,.103,.202,.077]
    for j in range(6):
        c=tint('a8b7ca',rng.uniform(.813,.964))
        z0=j*step-size*.5
        z1=z0+step
        u0=rng.random()*.17
        v=spans[j]
        n=1 if far else 11
        pairs=[]
        for i in range(n+1):
            x=size*(i/n-.5)
            q=i%n
            wave=.00041*sin(3.62*q+5*j)+.00014*sin(1.72*q-.64*j)
            l=.00099+wave;r=.00121-.746*wave
            profile=[(z0,-.0034,.31),(z0+l,0,1.),(z1-r,0,1.),(z1,-.0034,.31)]
            pairs.append([(V(x,y,z),tint(c,f),V(x+u0,z-z0+v)*tex) for z,y,f in profile])
        for i in range(n):
            for k in range(3):
                p,c,uv=zip(pairs[i][k],pairs[i+1][k],pairs[i+1][k+1],pairs[i][k+1])
                m.face(p,c,Y,uv=uv)
    return m

def top(m,far=False):
    # Five staves butt together. The last millimetre at the outside is eased.
    # At the two joins that take most wear, keep the shelf level but shade the
    # line between the boards. A cylindrical shadow at each nail is unnecessary.
    h=.036
    top=BENCH
    depth=DEPTH
    width=WIDTH
    tex=m.tile/PITCH
    inc=.001
    shades=[.95,1,.92,.991,.948]
    z0=-depth/2.
    for i in range(5):
        z1=z0+depth/5
        v=.0451*i
        u=.0741*i
        vals=[(z0,top-inc,.73),(z0+.0011,top,1.),(z1-.0011,top,1.),(z1,top-inc,.79)]
        if i!=0:vals[0]=(z0,top,.67)
        if i!=4:vals[-1]=(z1,top,.67)
        a=width/2
        for (b,h0,k0),(d,h1,k1) in zip(vals,vals[1:]):
            colors=[tint('f3e3ce',shades[i]*f) for f in [k0,k0,k1,k1]]
            m.face([(-a,h0,b),(a,h0,b),(a,h1,d),(-a,h1,d)],colors,Y,
                uv=[V(u+x,v+z+depth/2)*tex for x,z in [(-a,b),(a,b),(a,d),(-a,d)]])
        for sg in (-1,1):
            path=[(z0,top-h),(z1,top-h)]+[(z,y) for z,y,f in vals[::-1]]
            m.face([(sg*a,y,z) for z,y in path],tint('e7d8cb',shades[i]*.84),sg*X,
                   uv=[V(.057+z-z0,v+top-y)*tex for z,y in path])
        z0=z1
    for sg in (-1,1):
        z=sg*depth/2
        m.face([(-width/2,top-h,z),(width/2,top-h,z),(width/2,top-inc,z),(-width/2,top-inc,z)],'dec5ac',sg*Z,uv=uvbox(0,.138*tex,width*tex,(h-inc)*tex))
    m.plane(V(0,top-h,0),width,depth,'af9786',-Y,X,uv=uvbox(0,0,width*tex,depth*tex))

def bench(far=False):
    m=stock(aged(),far,.73)
    # Skirt, mortise rails and four proper square legs. Pairs of walnut pins.
    top(m,far)
    m.ao=.078 if not far else 0
    for i in (-1,1):
        x=.715*i
        z=.249*i
        for j in (-1,1):
            v=.249*j
            plank(m,V(x,.394,v),(.074,.788,.074),axis=1,color='c0afa1',phase=(x,v),skip='X',radius=0 if far else .0041)
            if not far:
                for y in [.685,.744,.169]:
                    tip=V(x,y,v+j*.037)
                    m.cylinder(tip-j*.005*Z,tip+j*.0009*Z,.0062,'653b24',7,caps=(False,True))
                plank(m,V(x,.051,v),(.076,.016,.076),axis=1,color='8d7669',phase=(v,.091),radius=.004)
        plank(m,V(x,.725,0),(.044,.126,.424),axis=2,color='b5977a',skip='XxY')
        plank(m,V(x,.169,0),(.052,.063,.424),axis=2,color='b59e83',skip='Xx')
        plank(m,V(0,.725,z),(1.358,.126,.044),color='cab294',phase=(.081,z),skip='XxY')
        if not far:
            plank(m,V(0,.674,z+i*.024),(1.358,.011,.009),color='dfc399',phase=(.041,.096),skip='Xx')
    plank(m,V(0,.169,0),(1.382,.054,.038),color='baa38c',phase=(.16,.07),skip='Xx')
    if not far:
        for i in (-1,1):
            plank(m,V(i*.742,.169,0),(.069,.036,.027),color='876445')
            plank(m,V(i*.755,.168,0),(.012,.092,.042),R=rot(-i*4,Z),color='87705f')
    return m

def make(add):
    add('smoked-boards','Dark workroom boards','Materials','interior wood timber floorboard plank sawn dark stained old join floor workshop repeat',
        'Six worn boards with shallow dark joints. One square repeats every 732 mm along X and Z. The bearing surface is level with the pivot.',
        boards,(12,47),base=('close','Close'),states=[
        ('distant','Distant','One span across each course and a small pigment sheet.',lambda:boards(True))],
        summary='The wood grain repeats three times per tile. Recessed seams and a tiny chamfer catch side light. One draw.')
    add('painting-table','Painter’s worktable','Furniture','wood oak clay pottery painting table bench plank workbench mortise workshop craftsman beech',
        'A level top rubbed with clay, a low stretcher held with wedges and pegged rails. Width 1.588 m. Place wares at 824 mm above the ground.',
        bench,(-28,22),base=('close','Close'),states=[
        ('distant','Distant','Simplified joints and plank ends with matching dimensions.',lambda:bench(True))],
        summary='Worn grain on a 244 mm repeat. The top remains level to within 1.1 mm of the front and back edges.')
