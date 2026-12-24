"""Small bright steel embroidery scissors. Two castings with bevelled
finger loops, sharp backs and openwork wings. The moving blade turns
on an actual screw. The bevel angle runs out at the tip of the bill.
"""
from smallpress import *
from metalpress import pressing
from build import part
from scipy.ndimage import gaussian_filter

POST=.002
def circ(x,z,w,d,n):
    return np.array([x,z])+circle(n)*[w,d]
def shapes(level=0):
    k=[20,11,7][level]
    q=np.linspace(-.456,-tau+.545,k)
    # From the inside of the handle round the bow to the wing feathers
    arc=np.c_[-45.+np.cos(q)*14.73,13.381+np.sin(q)*12.71]
    shoulder=[(-30.59,19.424),(-28.742,17.53),(-27.535,16.841),(-25.178,16.114),
        (-23.81,16.217),(-20.13,16.881),(-19.39,16.781),
        (-21.569,14.464),(-17.81,14.427),(-15.647,14.814),
        (-17.064,12.932),(-14.242,12.696),(-12.84,12.231),
        (-9.16,10.514),(-7.14,9.119),(-5.111,6.782),(-4.119,5.067),(-3.508,3.983)]
    curve=[(-2.641,3.539),(-1.566,3.812),(.675,3.744),(2.118,3.099),(3.272,1.769),
           (3.784,.762),(4.988,.532),(20.009,.232),(40.53,.022),(40.637,-.243),(35.754,-1.115),(23.66,-2.332),
           (7.51,-3.482),(4.363,-3.423),(1.752,-3.887),(-.74,-3.946),(-2.52,-3.17),
           (-3.384,-2.059),(-4.164,.145),(-4.597,.946),(-7.241,2.467),(-10.31,3.271),
           (-15.138,3.112),(-20.731,2.394),(-23.548,2.522),(-21.037,4.254),(-25.687,3.932),(-27.131,4.142),
           (-25.219,5.524),(-28.213,5.591),(-29.454,5.979),(-31.361,7.104)]
    opening=[(-10.81,6.711),(-17.12,9.917),(-21.776,11.348),(-26.201,11.097),
             (-29.433,9.782),(-25.156,8.853),(-22.121,7.255),(-17.814,6.462),(-11.007,5.964)]
    if level==1:
        shoulder=[shoulder[i] for i in [0,2,6,7,9,10,12,14,17]]
        curve=[curve[i] for i in [0,2,4,5,8,9,11,13,15,17,19,21,24,25,27,28,31]]
    if level==2:
        shoulder=[(-29.,16.),(-20.,14.),(-8.,9.7),(-2.,3.8)]
        curve=[curve[i] for i in [2,5,8,10,14,16,20,23,31]]
    outer=np.vstack([arc,shoulder,curve])
    holes=[circ(-45.491,13.361,11.54,9.489,[16,10,7][level])]
    if level<2:holes.append(circ(0.,0.,1.168 if not level else 1.226,1.168 if not level else 1.226,[12,8][level]))
    if level==0:holes.append(np.array(opening))
    a=shapely.Polygon(outer,holes)
    assert a.is_valid,shapely.is_valid_reason(a)
    a=shapely.orient_polygons(a,exterior_cw=False)
    return [np.array(v.coords)[:-1] for v in [a.exterior,*a.interiors]]

def bevel(row,j):
    # The two inward normals bisect each angle. At the extreme ends
    # of feathers the iron tapers to an almost vertical edge.
    b=row-np.roll(row,1,axis=0)
    b=b/np.linalg.norm(b,axis=1)[:,None]
    n=np.c_[-b[:,1],b[:,0]]
    m=np.roll(n,-1,axis=0)
    scale=1.+(m*n).sum(axis=1)
    t=(n+m)/np.maximum(.77,scale[:,None])
    w=np.interp(row[:,0],[-60.,-32.,-26.5,-24.,-5.,4.,36.,41.],[.649,.569,.216,.244,.332,.257,.119,.016])
    if j==2:w[:]=.128
    if j==3:w[:]=.211
    return row+t*w[:,None]

def tex(p):return (p+V(63.,7.5))*4.
@lru_cache
def etch():
    b=Paint(432,144,ss=4,bg='e8b263')
    b.grad([0.,9.,432,142],'b57a3b','efc36c')
    b.fill([269,1,432,144],'c9d2d8')
    b.fill([0,0,14,14],'ffffff')
    def trace(points,shade='86411f',w=.368):
        b.line(tex(np.asarray(points)),shade,w*4)
    def incise(points,width=.397):
        trace(np.asarray(points)+[0,.36],'fff6bc',.311)
        trace(points,'794323',width)
    def pearl(x,z,r,c):
        (u,v)=tex(V(x,z))
        b.oval([u-r*4.,v-4.*r,u+4.*r,v+4.*r],c)
    # Abraded polish around the two bows, repoussé wing on each side.
    for r in [9.993,11.984]:
        pts=circ(-45.,13.381,r+2.018,r,79)
        incise(np.vstack([pts,pts[0]]),.319)
    for x,z in circ(-45.06,13.381,13.183,11.077,47):
        pearl(x,z,.41,'995727')
        pearl(x,z+.134,.255,'f3d890')
    for x,z in [(-28.1,15.61),(-25.443,14.86),(-23.144,14.74),(-29.74,6.99),(-27.275,6.654),(-22.584,5.339)]:
        pearl(x,z,.46,'804923');pearl(x,z+.243,.226,'ffd592')
    strokes=[ [(-3.39,2.965),(-8.451,6.937),(-14.124,10.122),(-20.628,12.77),(-25.638,12.48),(-31.44,9.91)],
              [(-8.968,7.986),(-12.087,10.336),(-15.812,11.967),(-21.132,13.121),(-23.813,14.62)],
              [(-14.221,11.697),(-18.443,11.972),(-20.293,13.572),(-18.85,14.118)],
              [(-29.968,9.727),(-28.18,11.982),(-24.135,13.118),(-24.955,14.063),(-22.695,16.)],
              [(-3.389,1.538),(-6.741,3.881),(-13.086,5.183),(-17.346,5.011),(-23.174,6.892),(-30.262,8.497)],
              [(-8.4,4.72),(-11.324,4.992),(-18.931,4.114),(-22.067,5.688),(-25.252,5.811)]]
    for pts in strokes:incise(pts)
    # Eye around the screw head and facets down the steel.
    for r in [2.841,3.262]:
        p=circ(0,0,r,r,44)
        incise(np.vstack([p,p[0]]),.218)
    trace([(4.76,.287),(20.,-.023),(40.58,-.06)],'f2fcff',.671)
    trace([(3.67,-2.38),(16.411,-2.009),(23.732,-1.76),(36.42,-.91),(40.412,-.119)],'7b8491',.324)
    a=np.array(b.image().convert('RGB')).astype(float)
    g=np.random.default_rng(637)
    scratch=gaussian_filter(g.normal(size=a.shape[:2]),(.26,4.239),mode='reflect')
    scratch/=scratch.std()
    stain=gaussian_filter(g.normal(size=scratch.shape),(4.73,6.48),mode='reflect')
    stain/=stain.std()
    r=.314+.046*scratch-.042*stain
    a*=1.+(.034*scratch+.051*stain)[:,:,None]
    return Pixels(Image.fromarray(a.clip(0,255).astype('uint8')).quantize(192,dither=Image.Dither.NONE)),matte(r[::2,::2],metal=.829)

def blank(level):
    m=Mesh()
    loops=shapes(level)
    inside=[bevel(row,j) for j,row in enumerate(loops)] if not level else loops
    for poly in [loops,inside]:
        obj=shapely.Polygon(poly[0],poly[1:])
        assert obj.is_valid,shapely.is_valid_reason(obj)
    def plane(points,y):
        return np.c_[points[:,0],np.zeros(len(points))+y,points[:,1]]*.001
    def col(p):
        return np.where((p[:,0:1]<.004278),rgb('d39a52'),rgb('bfc7d1'))
    def skin(points,c,side):
        p=np.array(points)
        m.face(p,c if not level else col(p),side,uv=tex(p[:,[0,2]]*1000))
    for s in [-1,1]:
        y=2. if s==1 else (.023 if level<2 else .025)
        at=inside if s==1 else loops
        poly=shapely.Polygon(at[0],at[1:])
        for t in shapely.constrained_delaunay_triangles(poly).geoms:
            pts=plane(np.array(t.exterior.coords)[:3],y)
            skin(pts,'fffdf6' if s==1 else 'e5ceb6',Y*s)
    for j,row in enumerate(loops):
        if not level:
            steps=[(row,.023,'ebe6db'),(row,1.527,'d4c4b8'),(inside[j],2.,'fffffc')]
        else:steps=[(row,.023 if level==1 else .025,'c8a376'),(row,2.,'f7e4cf')]
        for k,((a,y0,c),(b,y1,d)) in enumerate(zip(steps,steps[1:])):
            a,b=plane(a,y0),plane(b,y1)
            for i in range(len(row)):
                v=[a[i-1],b[i-1],b[i],a[i]]
                q=np.array(v)
                m.face(v,[c,d,d,c] if not level else col(q),uv=tex(q[:,[0,2]]*1000),smooth=(9000*j+500*k if j in (1,2) else None))
    return m
def rivet(m,level=0):
    brass,high,low='ad7848','ebc181','83552c'
    if level==2:return
    profile=[(0,-2.0,low),(1.116,-2.,high),(1.116,2.032,brass),(2.131,2.032,low),
             (2.241,2.482,high),(2.118,2.737,high),(1.68,2.942,brass)]
    if level:
        pressing(m,[profile[i] for i in [0,1,2,4]]+[(0.,2.942,brass)],8,at=Y*POST,ref=X)
        return
    pressing(m,profile,12,at=Y*POST,ref=X,crease=.697)
    # A real screwdriver slot. No intersecting ridge or floating decal.
    top=POST+.002942
    edge=np.array([V(x*.00168,top,-z*.00168) for x,z in circle(12)])
    slot=np.array([V(x,top,z) for x,z in rect(.002934,.00041)])@rot(17).T
    punched(m,edge,[slot],brass)
    base=slot-.000221*Y
    band(m,base,slot,low,back=True)
    cover(m,base,'56321c')
def swings():
    keys=[]
    for t0,t1,v0,v1 in [(0,.361,0,0),(.361,1.34,0,36.4),(1.34,1.76,36.4,36.4),
                         (1.76,2.091,36.4,0.),(2.091,2.88,0.,0.)]:
        for i in range(12):
            t=i/12.
            alpha=t*t*(3.-2.*t)
            keys.append((mix(t0,t1,t).item(),float(mix(v0,v1,alpha)),0.,0.))
    return keys+[(2.88,0.,0.,0.)]

def shears(level=0,angle=0,action=False):
    m=Alloy(*etch(),ao=.0067) if not level else Mesh(rough=.344,metal=.811,ao=.005)
    b=blank(level)
    m.put(b,Y*POST,rot(180,X))
    rivet(m,level)
    offset=len(m.faces)
    if action:m.joint(offset,'Moving bow',Y*POST,swings())
    m.put(b,Y*POST,rot(angle))
    return m
def make(add):
    add('gilt-snips','Wing scissors','Tools',
     'embroidery scissors tailor sewing silk snips shears articulated sharp steel gold needlework wing mending openwork',
     'Small embroidery scissors with a pierced wing at each finger bow. The screw sits above the origin and the steel bill points along +X.',
     shears,(7,61),base=('closed','Closed'),states=[
          ('snip','One snip','The near bow opens by 36.4 degrees. A quick cut and a short pause.',lambda:shears(action=True)),
          ('open','Open','Blades held apart at the widest angle.',lambda:shears(angle=36.4)),
          ('room','Room','Finger bows and screw in flat gilt and steel.',lambda:shears(level=1)),
          ('distant','Distant','A pair of plain loops with a bright bill.',lambda:shears(level=2))],
     summary='Each openwork handle is a continuous casting around the steel. One material with an extra moving piece only in the animated version.')
