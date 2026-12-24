"""Materials for hand-sized objects at close quarters. All noise is toroidal.
Each relief field feeds the albedo, micro-relief, roughness and crevice shading.
"""
import random
from finish import *
from floors import quantise
from pavers import Ground,cloud,ramp
from build import part
from scipy.ndimage import map_coordinates

def plane_field(n,seed,terms):
    """Octaves with independent periods along and across the grain."""
    q=np.random.default_rng(seed)
    result=np.zeros((n,n))
    for k,x,y in terms:
        a=gaussian_filter(q.normal(size=(n,n)),(y,x),mode='wrap')
        result+=a*(k/a.std())
    return result

def fabric_orm(a,b):
    def half(x):
        h,w=x.shape
        return np.round(np.array(x).reshape(h//2,2,w//2,2).mean((1,3))*43)/43
    return matte(half(a),half(b))
@lru_cache(None)
def stucco():
    n=384
    grit=cloud(n,69,[(.426,.39),(.46,.67),(.32,1.31)])
    mixed=cloud(n,416,[(.59,1.72),(.48,4.29),(.31,9.63),(.57,22.7),(.62,35)])
    broad=plane_field(n,839,[(.62,25,3.1),(.54,8.43,1.17),(.4,62,4.6)])
    y,x=np.mgrid[:n,:n]+.5
    r=cloud(n,764,[(11.13,36),(3.08,15),(1.27,3.1),(.38,.85)])
    sweep=map_coordinates(broad,[y+r,x],order=1,mode='grid-wrap')
    sand=plane_field(n,54,[(.73,.48,.45),(.39,1.13,.96),(.26,2.03,1.86)])
    # The leading edge of a trowel runs over the grit, leaving shallow crescents.
    high=ramp(sweep+.631*mixed-.47*grit,.22,.92)
    rake=ramp(mixed+sweep*.81,-.68,-.38)-ramp(mixed+sweep*.81,-.42,-.17)
    pits=ramp(-sand-.41*grit-.23*sweep,1.16,2.59)
    lime=rgb('bfb899')+(rgb('999c83')-rgb('bfb899'))*ramp(mixed,-1.72,1.46)[:,:,None]
    tone=1+.021*grit+.016*sand+.017*high-.028*rake-.1*pits
    z=.000263*grit+.000419*mixed+.000113*sweep+.000251*high-.000181*rake-.00106*pits
    normal=normals(z*.255,pixel=.462/n,sigma=.61)
    ao=np.clip(1-.18*pits-.036*rake,0,1)
    return quantise(lime*tone[:,:,None]),normal,fabric_orm(.83+.047*grit+.02*mixed,ao)

@lru_cache(None)
def oak():
    n=512
    y,x=np.mgrid[:n,:n]+.5
    # Bent grain, an occasional knot and a few open checks along the growth.
    sweep=plane_field(n,748,[(2.21,33,6.64),(4.9,69,31),(.47,7,2.98)])
    dye=plane_field(n,213,[(.47,19.3,3.1),(.67,73,16.4),(.44,6.73,6.63)])
    slubs=plane_field(n,521,[(.51,6.3,.357),(.65,3.,.48),(.35,38.1,.45)])
    pale=plane_field(n,844,[(.57,16,.63),(.64,6,.34),(.61,61,.89)])
    grit=cloud(n,739,[(.53,.28),(.42,.73),(.47,1.54)])
    knots=np.zeros((n,n))
    for u,v,w,h in [(167,345,37,13.5),(423,92,43,9.13),(272,461,15.7,6.42),(62,146,24.19,7.08)]:
        xx=((x-u+n/2)%n-n/2)/w
        yy=((y-v+n/2)%n-n/2)/h
        d=np.hypot(xx,yy)
        f=np.exp(-d*d*.36)
        sweep-=f*(y-v)*.81
        knots+=ramp(1-d+grit*.146,.17,.62)+np.cos(d*19+grit*.5)*f*.31
    v=y+sweep
    def warp(q):return map_coordinates(q,[v,x],order=1,mode='grid-wrap')
    ray=warp(pale)
    pore=warp(slubs)
    figure=np.cos(tau*v*43/n+.76*dye)
    fine=np.cos(tau*v*139/n+2.5*dye)
    checks=ramp(-ray-pore*.52-.21*grit,1.32,2.33)
    speck=ramp(grit+pore,1.67,3.18)
    dark=rgb('5f422e')
    light=rgb('b78454')
    col=dark+(light-dark)*ramp(dye+.37*figure+.14*fine,-1.7,1.81)[:,:,None]
    tone=1+.061*ray+.076*pore+.052*grit-.395*checks+.15*speck-.334*knots+.041*figure
    z=.000186*figure+.000102*ray+.000178*pore+.000072*grit-.000825*checks-.00057*knots
    orm=fabric_orm(.625+.079*grit-.045*pore-.044*figure+.128*checks,np.clip(1.-.33*checks-.06*knots,0,1))
    return quantise(col*tone[:,:,None]),normals(z,pixel=.28/n,sigma=.56),orm

@lru_cache(None)
def homespun():
    n=384
    # 48 yarns in either direction. Let tips wander within a small fraction
    # of the pitch. A raised yarn passes over its neighbour on alternate rows.
    y,x=np.mgrid[:n,:n]+.5
    a=plane_field(n,816,[(.196,.84,4),(.49,2.9,18),(.51,9,41)])
    b=plane_field(n,761,[(.221,4,.89),(.64,17,2.7),(.59,39,11)])
    u=(x+a)/8
    v=(y+b)/8
    i=np.floor(u).astype(int)%48
    j=np.floor(v).astype(int)%48
    dist=u%1-.5;orth=v%1-.5
    q=np.random.default_rng(4824)
    su=q.uniform(.36,.52,48)[i]
    sv=q.uniform(.39,.55,48)[j]
    grist=cloud(n,369,[(.487,.36),(.59,.95),(.26,4.12),(.37,21.4)])
    warp=plane_field(n,74,[(.581,.57,3.27),(.47,.414,11.6),(.42,1.35,18)])
    weft=plane_field(n,98,[(.421,2.72,.55),(.53,12.1,.64),(.39,27,1.39)])
    wx=(1-np.clip(abs(dist)/su,0,1)**2)**.63
    wy=(1-np.clip(abs(orth)/sv,0,1)**2)**.63
    up=.5+.5*np.sin(u*pi)*np.sin(v*pi)
    sx=wx*(.54+.43*up+.074*warp)
    sy=wy*(.54+.43*(1-up)+.064*weft)
    lift=np.maximum(sx,sy)
    lt=q.uniform(.88,1.081,48)[i]
    rt=q.uniform(.884,1.07,48)[j]
    strand=(sx*lt+sy*rt)/np.maximum(.005,sx+sy)
    hue=rgb('dacbb3')+(rgb('b7a383')-rgb('dacbb3'))*(1-up)[:,:,None]*.64
    tone=(.67+.371*lift+.044*grist)*np.maximum(.5,strand)
    z=lift*.000486+grist*.000036
    orm=fabric_orm(.936-.025*grist,.723+.26*lift)
    return quantise(hue*tone[:,:,None]),normals(z,pixel=.0864/n,sigma=.53),orm

def stock(maps,far=False,rough=.74,both=False):
    img,n,orm=maps
    if far:
        img=img.convert('RGB').resize((128,128),Image.Resampling.LANCZOS).quantize(96,dither=Image.Dither.NONE)
        n=orm=None
    m=Ground(paint=Pixels(img),normal=n,orm=orm,occlusion=orm is not None,both=both,rough=rough)
    m.tile=img.width
    return m
def limewash(far=False):
    m=stock(stucco(),far,.86)
    m.plane(O,.462,.462,'ffffff',normal=Z,right=X,uv=uvbox(0,0,m.tile,m.tile))
    return m

def ledge(far=False):
    m=stock(oak(),far,.64)
    s=m.tile/.28
    d=.349
    w=.84
    h=.032
    n=1 if far else 38
    rng=np.random.default_rng(695)
    # The slab is dimensioned from the wall, underside at zero. Keep the
    # bearing face level. Nicks along the arris move only the fillet.
    path=[]
    uvs=[]
    for i in range(n+1):
        x=w*(i/n-.5)
        inc=0 if far else rng.uniform(-.0014,.00079)
        dip=0 if far else rng.uniform(-.0014,.0011)
        sec=[(0.,h),(d-.00248+inc,h),(d,h-.00251+dip),(d,.00214-inc),(d-.0024+dip,0.),(0.,0.)]
        path.append([V(x,y,z) for z,y in sec])
        t=0;vec=[]
        for a,v in enumerate(path[-1]):
            if a:t+=np.linalg.norm(v-path[-1][a-1])
            vec.append((s*(x+.42),s*(t+.0321)))
        uvs.append(vec)
    for i in range(n):
        for j in range(5):
            cr=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            points=[path[b][a] for b,a in cr]
            m.face(points,'ffffff',side=[Y,Y+Z,Z,Z-Y,-Y][j],uv=[uvs[b][a] for b,a in cr],smooth='bevel' if j in [1,2,3] else None)
        m.face([path[i][0],path[i+1][0],path[i+1][-1],path[i][-1]],'ded4bd',-Z,uv=uvbox(i*w*s/n,0,w*s/n,h*s))
    for i,sign in [(0,-1),(-1,1)]:
        m.face(path[i],'efdec9',sign*X,uv=[(v[2]*s,v[1]*s) for v in path[i]])
    return m

def runner(far=False):
    m=stock(homespun(),far,.91,True)
    s=m.tile/.0864
    q=random.Random(7127)
    nx=9 if far else 64
    w=.437
    d=.269
    top=.0029
    step=w/nx
    def stamp(v):
        return ((v[0]+w*.5)*s,(v[2]+d*.5)*s)
    def face(points,color='ffffff',group=None):
        m.face(points,color,Y,uv=[stamp(v) for v in points],smooth=group)
    # Three flat central runs, slightly puckered at the selvage. Upper face is
    # planar over a 425 × 238 mm setting area. The knots take up along Z.
    rows=[]
    for j,z in enumerate([-d/2,-d/2+.0045,-.119,.119,d/2-.0045,d/2]):
        row=[]
        for i in range(nx+1):
            x=step*i-w/2
            ripple=.00053*sin(193*x+33*z)+.00025*cos(117*x-36*z)+.00021*sin(412*x-79*z)
            y=top if j in (2,3) else top+(ripple if j in (1,4) else .41*ripple-.00108)
            row.append(V(x,y,z+(ripple*.64 if j in (0,5) else 0)))
        rows.append(row)
    for j in range(5):
        for i in range(nx):
            face([rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]],'f8f2ea' if j not in [0,4] else 'fffffe','ground')
    for k in (0,nx):
        edge=[rr[k] for rr in rows]
        for a,b in zip(edge,edge[1:]):
            m.face([a,b,V(b[0],0,b[2]),V(a[0],0,a[2])],'ccc7ba',side=X*(1 if k else -1),
                    uv=[stamp(a),stamp(b),stamp(b)+V(.003*s,0),stamp(a)+V(.003*s,0)])
    for sg,border in [(-1,rows[0]),(1,rows[-1])]:
        for i in range(nx):
            a,b=border[i:i+2]
            count=1 if far else q.choice([2,3,3,3,3])
            # The woven end rolls down to the shelf behind each tuft.
            if not far:
                p1=a*V(1,0,1)+sg*.00125*Z
                p2=b*V(1,0,1)+sg*.00125*Z
                m.face([a,b,p2,p1],'e0d7c6',side=sg*Z,uv=[stamp(a),stamp(b),stamp(p2),stamp(p1)])
            for k in range(count):
                p=mix(a,b,k/count)
                r=mix(a,b,(k+1)/count)
                if far:
                    vel=Z*sg*q.uniform(.0074,.013)
                    face([p,r,V(*(r+vel)*[1,0,1]),V(*(p+vel)*[1,0,1])],'f6eedf')
                    continue
                # One pair of narrow quads per tuft. A kink lifts the middle.
                l=q.uniform(.0082,.016)
                side=q.uniform(-.0045,.0051)
                point=mix(p,r,.5)+V(side,0,sg*l)
                point[1]=q.uniform(.0001,.00092)
                mid=mix(mix(p,r,.5),point,.44)+V(q.uniform(-.0016,.0016),q.uniform(-.00065,.00223),0)
                mid[1]=max(mid[1],step/count*.227)
                b0=.5*step/count
                wide=q.uniform(.61,1.03)*b0*V(1,q.uniform(-.4,.4),0)
                end=q.uniform(.19,.81)*b0*V(1,q.uniform(-.12,.29),0)
                color=tint('fcfcf9',q.uniform(.849,1.034))
                face([p,r,mid+wide,mid-wide],color)
                e=point+end;f=point-end;e[1]=max(0,e[1]);f[1]=max(0,f[1])
                face([mid-wide,mid+wide,e,f],color)
                if q.random()<.69:
                    i0=mix(mid,mid+wide,.53)
                    e0=point+V(q.uniform(-.005,.005),0,sg*q.uniform(-.001,.0027));e0[1]=q.uniform(.00003,.00081)
                    face([i0,mid+wide,e0],tint(color,.96))
    return m

def make(add):
    add('spun-mat','Fringed flax mat','Textiles','flax mat linen textile cloth fringe place setting table woven napkin runner',
        'Puckered hems and loose ends on two edges. A 437 mm wide mat with a clear setting area of 425 × 238 mm at 2.9 mm above the table.',
        runner,(-13,39),base=('fringed','Fringed'),states=[('distant','Distant','Grouped hem and a small, flat colour sheet.',lambda:runner(True))],
        summary='An 86.4 mm woven repeat. Tangent-space fibre relief. One two-sided draw with opaque geometry at the edges.')
    add('rubbed-ledge','Rubbed oak shelf','Furniture','slab display stepped shelf board plank wood oak counter shelf wall shop',
        'A heavy plank with uneven chamfers, rubbed grain and a flat top. Centre back on the underside. Extends 349 mm towards +Z. Set objects at 32 mm.',
        ledge,(-32,26),base=('close','Close'),states=[('distant','Distant','Six planes across the section and a small colour sheet.',lambda:ledge(True))],
        summary='Colour, roughness, occlusion and normal share a 280 mm repeating grain. A single draw.')
    add('trowel-lime','Fine limewash','Materials','plaster limewash trowel lime render chalk finish wall tile material normal roughness interior',
        'A pale grey-green wall finish with grit and shallow trowel marks. One 462 mm repeat in X and Y facing +Z. Origin at centre.',
        limewash,(14,9),base=('relief','With relief'),states=[('distant','Distant','Colour only. Same orientation and repeat.',lambda:limewash(True))],
        summary='Seamless colour, tangent-space normal, roughness and occlusion on a single quad.')
