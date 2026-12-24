"""Worn granite and paving flags. Both the relief and the puddles wrap.
A half lot is 3.24 metres. The footway projects 1.62 m, 14 cm above the road.
"""
from finish import *
from colors import *
from floors import quantise,flooring_orm
from build import part
import random

L=3.24
height=.14
class Ground(Surface):
    def glb(self,name):
        data=super().glb(name)
        # Zero metal in these stones. Set the scalar too so the same
        # highlights survive viewers that ignore the material texture.
        if not self.orm:return data
        n=struct.unpack_from('<I',data,12)[0]
        g=json.loads(data[20:20+n])
        g['materials'][0]['pbrMetallicRoughness']['metallicFactor']=0
        body=json.dumps(g,separators=(',',':')).encode()
        body+=b' '*(-len(body)%4)
        return struct.pack('<4s4I',b'glTF',2,len(data)-n+len(body),len(body),0x4e4f534a)+body+data[20+n:]

def stone_tile(maps,far,rough):
    img,normal,orm=maps
    if far:
        img=img.convert('RGB').resize((256,256),Image.Resampling.LANCZOS).quantize(128,dither=Image.Dither.NONE)
        normal=orm=None
    return Ground(paint=Pixels(img),normal=normal,orm=orm,occlusion=orm is not None,rough=rough)
def cloud(n,seed,scales):
    rng=np.random.default_rng(seed)
    a=rng.normal(0,1,(n,n))
    out=0.
    for k,s in scales:
        q=gaussian_filter(a,s,mode='wrap')
        out=out+q*(k/q.std())
    return out

def ramp(x,a,b):
    v=np.clip((x-a)/(b-a),0,1)
    return v*v*(3-2*v)

@lru_cache(None)
def courses(flags):
    n=512
    y,x=np.mgrid[0:n,0:n].astype(float)+.5
    seed=1972 if flags else 435
    q=random.Random(seed);r=q.uniform
    rough=cloud(n,seed+1,[(.51,.56),(.33,1.2),(.49,2.7)])
    weather=cloud(n,seed+2,[(.61,1),(.32,4),(.48,9),(.69,19)])
    flecks=cloud(n,seed+3,[(.59,.021),(.37,.58),(.21,1.14)])
    warp=.31 if flags else .69
    u=(x+warp*cloud(n,seed+4,[(.56,1.3),(.61,5),(.79,18)]))%n
    v=(y+warp*cloud(n,seed+5,[(.74,1.4),(.75,7),(.97,36)]))%n
    # Build uneven courses in toroidal coordinates. Stones are rounded boxes
    # perturbed by the same chisel noise in colour, roughness and relief.
    nr=8 if flags else 25
    heights=np.array([r(.84,1.22) for _ in range(nr)])
    heights=heights/heights.sum()*n
    rows=np.searchsorted(np.cumsum(heights),v)
    C=np.zeros((n,n,3));edge=np.zeros((n,n));crown=np.zeros_like(edge)
    tilt=np.zeros_like(edge);wash=np.zeros_like(edge)
    palette=['ae9b87','a89782','a69888','a8947e','b9a68d','ae9c82'] if flags else [
        '786c62','625e5d','8d7e70','837568','83694f','646361','807269','9a8772','71686b','655455','9a785c']
    for j in range(nr):
        nc=q.choice((5,6,7)) if flags else q.choice((13,14,15,16))
        y0=heights[:j].sum()
        h=heights[j]
        k=rows==j
        xrow=(u[k]+(j%2)*n/nc*.5+r(0,11))%n
        yy=(v[k]-y0)-h*.5
        lengths=np.array([r(.759,1.27) for _ in range(nc)])
        lengths*=n/lengths.sum()
        ids=np.searchsorted(np.cumsum(lengths),xrow)
        xx=xrow-(np.cumsum(lengths)-.5*lengths)[ids]
        half=lengths[ids]*.5
        wobble=np.array([r(-.03,.03) for _ in range(nc)])[ids]
        radius=np.array([r(.82,4.316) if flags else r(3.067,7.1) for _ in range(nc)])[ids]
        joint=np.array([r(.53,.98) for _ in range(nc)])[ids]
        dx=np.abs(xx+wobble*yy)-half+joint+radius
        dy=np.abs(yy-wobble*xx)-h*.5+joint+radius
        d=radius-(np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0))
        edge[k]=d+rough[k]*(.22 if flags else .44)
        crown[k]=np.maximum(.01,1-(xx/half)**2)*np.maximum(.05,1-(yy/(h*.5))**2)
        tilt[k]=np.array([r(-.0018,.0021) for _ in range(nc)])[ids]*xx/half
        wash[k]=np.array([r(.74,1.14) for _ in range(nc)])[ids]
        C[k]=np.array([tint(q.choice(palette),r(.952,1.03)) for _ in range(nc)])[ids]
    if flags:
        # Only the top 1.443 m of this sheet is needed for the flags. Lay out
        # four long worn kerbstones directly below on the same material.
        k=y>233
        d=(x[k]+.49*rough[k])%(n/4)
        edge[k]=np.minimum(d,n/4-d)-.96
        C[k]=np.array([rgb(c) for c in ['9c8b78','a39687','ae9986','a8917b']])[np.floor(x[k]/(n/4)).astype(int)]
        crown[k]=.37
        wash[k]=1
        tilt[k]=0
    solid=ramp(edge,-.39,.82)
    bevel=ramp(edge,-.57,2.084 if flags else 3.46)
    k=(.92+.032*rough+.045*weather+.041*flecks+.053*bevel+.08*crown)
    chips=np.maximum(0,-.64+np.maximum(0,-rough-1.45)*(1.37-bevel)*2)
    light=np.clip((flecks+rough*.68-1.566)*.37,0,.53)
    col=C*k[:,:,None]
    col+=(rgb('d6ba9c')-col)*light[:,:,None]
    mortar='5a5045' if flags else '443d39'
    dirt=rgb(mortar)*(1+.163*weather+.11*flecks)[:,:,None]
    col=mix(dirt,col,solid[:,:,None])
    moss=np.minimum(1,(1-solid*.92)*np.maximum(0,weather-1.41)*.79)
    col=mix(col,rgb('58583d'),moss[:,:,None])
    z=(.0083 if flags else .0114)*bevel+(.0016 if flags else .0038)*crown
    z=z*wash+tilt*bevel+.00057*rough+.000427*weather-.00091*chips+.00029*flecks
    ao=np.clip(.71+.165*solid+.121*bevel,.65,1)
    dry=np.clip(.754+.084*rough+.054*weather+.07*(1-solid)-.067*crown,.57,.947)
    # Rain works at two scales. Water catches in joints and also covers some
    # of the low crowns. Smooth off only the places that carry standing water.
    tide=cloud(n,seed+6,[(.876,39),(.424,11),(.24,4)])
    cover=(.006 if flags else .0108)+.0037*tide
    film=ramp(cover-z,-.002,.001)
    damp=ramp(tide,-2,1.6)
    wet=np.clip(.286+.034*weather+.028*flecks-.086*damp+.21*(1-solid),.151,.556)
    wr=mix(wet,.095+.014*rough,film)
    wcol=col*(.827-.039*damp-.053*film)[:,:,None]
    wz=mix(z,cover+.000097*rough,film)
    pixel=L/n
    return ((quantise(col),normals(z,pixel),flooring_orm(dry,ao)),
            (quantise(wcol),normals(wz,pixel),flooring_orm(wr,np.maximum(ao,film*.96))))

def road(wet=False,far=False):
    m=stone_tile(courses(False)[int(wet)],far,.235 if wet else .706)
    m.plane(O,L,L,'ffffff',normal=Y,right=X,uv=uvbox(0,0,*m.paint.image().size))
    return m

def walk(wet=False,rounding=False,far=False):
    maps=courses(True)[int(wet)]
    m=stone_tile(maps,far,.26 if wet else .781)
    size=m.paint.image().size[0]
    s=size/L
    if rounding:
        n=5 if far else 10
        pts=[V(1.443*cos(t),0,1.443*sin(t)) for t in np.linspace(0,pi*.5,n+1)]
        m.face([O,*pts], 'ffffff',Y,uv=[((x+L*.5)*s,z*s) for x,y,z in [O,*pts]])
        # The kerb follows the curve in a single strip, with the same drop
        # as the straight pieces. Shared UVs preserve the material at the join.
        for j in range(n):
            p,q=pts[j:j+2]
            u=unit(p);v=unit(q)
            for (a,b),(c,d),shade in zip(
                    [(1.443,0),(1.60,0),(1.62,-.021)],[(1.60,0),(1.62,-.021),(1.62,-height)],
                    ['efdecd','ded0bd','bba597']):
                xyz=[u*a+Y*b,u*c+Y*d,v*c+Y*d,v*a+Y*b]
                uv=[(size*.75*f/n,(r-y+.142)*s) for f,r,y in [(j,a,b),(j,c,d),(j+1,c,d),(j+1,a,b)]]
                m.face(xyz,shade,Y+(u+v)*.36,uv)
    else:
        m.plane(V(0,0,.7215),L,1.443,'ffffff',Y,X,uvbox(0,0,size,1.443*s))
    return m

def curb(wet=False,far=False):
    maps=courses(True)[int(wet)]
    m=stone_tile(maps,far,.396 if wet else .846)
    size=m.paint.image().size[0]
    s=size/L
    shape=[(1.443,0),(1.598,0),(1.62,-.022),(1.62,-height)]
    q=random.Random(49)
    count=1 if far else 4
    for i in range(count):
        x0=-L*.5+i*L/count
        x1=x0+L/count
        tone=q.uniform(.91,1.08)
        line=[(x0,0),(x0+.006,1),(x1-.006,1),(x1,0)] if not far else [(x0,1),(x1,1)]
        for (a,f),(b,g) in zip(line,line[1:]):
            def vec(x,h,z,y):
                if y<=-height or z<1.5:return V(x,y,z)
                return V(x,y-(1-h)*.006,z-(1-h)*.006)
            for j,((z,y),(u,v)) in enumerate(zip(shape,shape[1:])):
                ps=[vec(a,f,z,y),vec(b,g,z,y),vec(b,g,u,v),vec(a,f,u,v)]
                uv=[((x+L/2)*s,(z-y+.142)*s) for x,y,z in ps]
                c=tint(['f0dfca','f2e6d2','c9b7a1'][j],tone)
                cs=[tint(c,.67+.33*t) for t in [f,g,g,f]]
                m.face(ps,cs,[Y,Y+Z,Z][j],uv=uv)
    return m
def make(add):
    add('granite-setts','Worn granite setts','Materials','cobbles street terrace rain water wet stone road square pavement ground roughness normal tile seamless',
       'A 3.24 m square of rounded granite setts in staggered courses. The relief, quartz flecks and dark joints repeat along both axes.',
       road,(27,44),base=('dry','Dry street'),states=[
        ('wet','After rain','Water fills low stones and joints. Rougher crowns break up reflections.',lambda:road(True)),
        ('distant','Distant dry','Half-resolution colour for distant ground.',lambda:road(False,True)),
        ('distant-wet','Distant wet','Darker road with one wet roughness value.',lambda:road(True,True))],
        summary='Two triangles. Embedded base colour, tangent normal and packed occlusion and roughness maps.')
    for k,build,name,tags,text in [
        ('flag-walk',walk,'Flagstone footway','flags block path sidewalk pavement','Start at the back edge and repeat every 3.24 m along X. The footway ends at Z 1.443. Add a kerb at the same pivot.'),
        ('run-kerb',curb,'Four granite kerbs','curb kerbstone granite paving gutter','Place with a straight flagstone walk at the same pivot. A weathered lip drops 14 cm to the road, at Z 1.62.'),
        ('swept-kerb',lambda wet=False,far=False:walk(wet,True,far),'Quarter-round footway','sidewalk curved corner curb gutter alley','Put the pivot at an outside building corner. The street rotates from +X to +Z around a 1.62 m sweep.')]:
        add(k,name,'Architecture','wet modular street stone paving rain '+tags,text,build,(32,38),
            base=('dry','Dry'),states=[('wet','Wet','Rain catches in the seams between the stones.',lambda build=build:build(True)),
                ('distant','Distant','The same street placement with a simplified surface.',lambda build=build:build(far=True))])
    def block(wet):
        parts=[]
        state='wet' if wet else None
        for x in [-1.62,1.62]:
            for k in ('flag-walk','run-kerb'):parts.append(part(k,x,state=state))
            parts.append(part('granite-setts',x,-height,3.24,state=state))
        return parts
    add('street-edge','Street after rain','Architecture','rain wet road pavement flagstones curb street terrace tile setts',
        'One house width of flagged pavement, cut kerbs and wet setts. Align with the building front. Continue the pavement on a 6.48 m pitch.',
        block(True),(-28,41))
