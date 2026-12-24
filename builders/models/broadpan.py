"""Pressed dustpan with a rolled edge, wired leather loop and low front lip.
Pivot on the floor at the toe. The grip rises toward −Z."""
from closework import *
from colors import *
from metalpress import pressing
from build import part
PATINA='337972'; LIGHT='699789'; INSIDE='59988a'; ENAMEL='22615c'
EDGE='fee6b7'; HEM='315757'; GOLD='c58042'; BRASS='fab75a'
RAW='afa699'; PLUM='753c30'; FRUIT='bd7742'
H=2.18
FAR=V(0,.275,-.961444); FAR=unit(FAR)
BASE=V(0.,.030,-.2083)
BACK=V(.0,.030,-.19005)
OUT=unit(V(0.,-15.7,-55.))
HAND=BASE+.110*FAR-.00871*Z
@lru_cache(None)
def glaze():
    n=256
    v,u=np.mgrid[:n,:n]+.5
    p=cloud(n,359,[(.731,.46),(.39,.93),(.18,12.3)])
    h=cloud(n,384,[(.35,4.),(.54,18.8),(.32,33.)])
    f=plane_field(n,865,[(.64,.46,5.6),(.58,.78,11.3),(.47,.51,21.)])
    grain=plane_field(n,686,[(.632,.73,19.),(.42,1.24,53.),(.35,5.62,14.52)])
    r=cloud(n,572,[(.68,.49),(.56,1.13),(.49,2.1),(.28,7.63)])
    angle=np.arctan2(v-294,u-121)
    reach=np.hypot(v-294,u-121)
    factor=.834*ramp(v,41,122)*(1-ramp(v,212,235))+.425*ramp(abs(u-106),71.,114.)
    scratch=ramp(.66*f+.61*p+.21*r+.13*grain,1.77,2.3)*factor
    drag=ramp(np.sin(.98*reach+23*angle+.11*p)*.67-.47*p+f-.41*h,1.6,2.47)
    chips=ramp(.71*r+.31*f+.43*h+ramp(v,175,225)*.42,1.684,2.08)
    value=.919+.041*p+.018*r+.037*h+.119*scratch+.047*drag-.46*chips
    color=rgb('fafaf9')*value[:,:,None]-chips[:,:,None]*V(11,37,52)
    height=.000026*p+.000012*h-.00026*chips-.000036*scratch
    metal=.039+.648*chips+.17*scratch
    rough=.313+.042*r+.029*h+.148*scratch+.082*drag+.192*chips
    # A planished steel leading edge. Map the grip into its own column.
    sel=(u<212)&(v>224)
    color[sel]=(rgb('f4f1eb')*(.847+.061*f+.068*p-.24*chips)[:,:,None])[sel]
    metal[sel]=(.774-.313*chips)[sel]
    rough[sel]=(.486+.088*r)[sel]
    sel=u>211
    color[sel]=(rgb('fff6e7')*(.913+.098*grain+.043*f-.041*p)[:,:,None])[sel]
    metal[sel]=0.
    rough[sel]=(.538+.064*h+.057*grain)[sel]
    height[sel]=(.000052*grain+.000024*p)[sel]
    for arr,t in [(color,255.),(height,0.),(metal,.916),(rough,.314)]:arr[:19,:19]=t
    def half(x):return np.round(x.reshape(128,2,128,2).mean((1,3))*22)/22
    return quantise(color),normals(height,.00144,.63,False),matte(half(rough),metal=half(metal))
def mm(v):return np.array(v,float)*.001
def pan(l=0):
    # From front right, round the two corners and back to front left.
    # Each station is the horizontal width, depth, height of the rim
    # and outward direction, in plan. The toe gets no gutter.
    img,n,orm=glaze()
    if l:
        img=img.convert('RGB').resize((112,112),Image.Resampling.LANCZOS).quantize(68,dither=Image.Dither.NONE)
        n=orm=None
    m=Surface(paint=Pixels(img) if l<2 else None,normal=n,orm=orm,repeat=False,
              rough=.448,metal=.08,ao=.036,relief=.713) if l<2 else Mesh(rough=.569,ao=.025)
    k=img.width/256
    # The back upstand is slightly raked for the wooden ferrule.
    full=[(137.,0.,2.18,0),(132,19,9,6),(124,43,25,8),(107,145,50,10),(99,166,54,28),(85,180,57,66),(70,183,57,90)]
    if l==1:full=[full[i]for i in [0,1,2,3,4,6]]
    if l==2:full=[full[i]for i in [0,2,3,6]]
    rows=[]
    for s,row in [(1,full),(-1,full[::-1])]:
        for i,(x,d,h,a) in enumerate(row):
            v=V(s*x,0.,-d)
            t=V(s*cos(radians(a)),0.,-sin(radians(a)))
            lift=(h-H)/55
            rim=v+15.7*lift*t+h*Y
            if not d:rim=v+H*Y-1.3*t
            rows.append((v,v+H*Y-1.3*t,rim-1.18*t-.22*Y if d else rim,rim if d else v+H*Y,t))
    def tile(p,side=False):
        a=p[0]*.691+105.5
        b=205.+p[2]*.849-p[1]*.429
        return [k*a,k*b]
    def surface(p,c,side,uv=None):
        if len(p)==4:
            if np.linalg.norm(p[0]-p[3])<.01:p=p[:3]
            elif np.linalg.norm(p[1]-p[2])<.01:p=[p[0],p[1],p[3]]
        if min(np.linalg.norm(a-b) for a,b in zip(p,p[1:]+p[:1]))<.001:return
        m.face(mm(p),c,side,uv=uv if uv else [tile(v) for v in p])
    # Triangulate the floor as parallel strips. The level interior is a
    # genuine placement surface, not the sloping face of an outer hull.
    j=len(full)
    for i in range(j-1):
        a,b,c,d=rows[i],rows[i+1],rows[-2-i],rows[-1-i]
        surface([a[1],b[1],c[1],d[1]],INSIDE,Y)
        surface([a[0],b[0],c[0],d[0]],ENAMEL,-Y)
    for index,(a,b) in enumerate(zip(rows,rows[1:])):
        v=a[4]+b[4]
        # First vertices of rim and skin are coincident at the mouth.
        if not index:surface([a[1],b[1],b[2]],PATINA,-v)
        elif index==len(rows)-2:surface([a[1],b[1],a[2]],PATINA,-v)
        else:surface([a[1],b[1],b[2],a[2]],PATINA,-v)
        surface([a[0],b[0],b[3],a[3]],ENAMEL,v)
        surface([a[2],b[2],b[3],a[3]],EDGE,Y)
    # Ground bevel across the leading edge.
    r,s=rows[0],rows[-1]
    uv=lambda p:[(k*(105+v[0]*.69),k*(229.+(v[2]+7.77)*2.)) for v in p]
    lip=[a[0]+V(0.,0.,8.71)for a in [r,s]]
    toe=[p+.53*Y for p in lip]
    for a,b,hint,c in [(lip,[s[0],r[0]],-Y,HEM),(toe,[s[1],r[1]],Y,RAW),
                       (lip,toe[::-1],Z,RAW)]:
        surface([*a,*b],c,hint,uv([*a,*b]))
    for i,t in enumerate([r,s]):
        surface([lip[i],toe[i],t[1],t[0]],RAW,t[4])
    if l<2:
        path=mm([v[3]+(1.07 if not v[3][2] else -.4)*Y for v in rows])
        i=len(m.faces)
        # A warm wire shows through the ivory enamel where it has worn.
        m.pipe(path,.00243,EDGE,6 if not l else 4,caps=True,ref=Y,smooth=True)
        for p,_,a,*_ in m.faces[i:]:
            a[:]=np.array([tile(v*1000) for v in p])
        if not l:
            for s in [-1,1]:
                p=mm([V(67*s,2.21,-143),V(76*s,2.81,-128),V(99*s,2.72,-52),V(105*s,2.31,-39)])
                i=len(m.faces)
                m.pipe(p,.00187,'599589',6,caps=False,ref=X)
                for pt,_,a,*_ in m.faces[i:]:a[:]=np.array([tile(v*1000) for v in pt])
    # The ferrule and two straps embrace the raked back of the pan.
    def axis(profile,n,u=None):
        col=[(r,y,c,k*(242.-y*1.16) if u else 6*k) for r,y,c in profile]
        pressing(m,col,n,axis=FAR,ref=X,at=BASE,u=tuple(k*v for v in (u or [6,6])))
    idx=len(m.faces)
    # Rake the socket from the metal upstand to the axis of the grip.
    t=circle([10,7,6][l])
    a=BACK+.00003*OUT+(t@basis(OUT,X)[:,:2].T)*.020
    b=BASE-.0059*FAR+(t@basis(FAR,X)[:,:2].T)*.01852
    for j in range(len(a)):m.face([a[j-1],a[j],b[j],b[j-1]],GOLD,a[j]-BACK,uv=[(6*k,6*k)]*4)
    if l<2:
        axis([(0,-6.3,PLUM),(18.3,-6.3,PLUM),(19,-4,GOLD),(16.45,29,GOLD),
               (17.5,32,BRASS),(16.8,36,GOLD),(0,36,PLUM)],10 if not l else 7)
        if not l:
            R=basis(OUT,X)
            i=len(m.faces)
            for s in [1,-1]:
                m.box(BACK+.002*OUT+s*.022*X,(.040,.026,.004),'91734d',R=R)
                m.cylinder(BACK-.001*OUT+s*.033*X,BACK+.007*OUT+s*.033*X,.0043,GOLD,8)
            m.box(BACK-.0018*OUT,(.086,.027,.0026),'3e645e',R=R)
            for s in [-1,1]:
                m.cylinder(BACK-.002*OUT+s*.033*X,BACK-.005*OUT+s*.033*X,(.0054,.0049),BRASS,8,caps=(False,True))
            for _,_,a,*_ in m.faces[i:]:a[:]=6*k
    grip=[(0,31,PLUM),(14,31,PLUM),(14.6,39,FRUIT),(12.5,64,'c7773f'),(12.5,96,FRUIT),
          (14.7,137,'d58645'),(15.6,151,FRUIT),(15.2,156,'75351d'),(15.2,159,'813d27'),
          (16.2,161,'bc7942'),(16.2,166,FRUIT),(14.5,170,PLUM),(0,170,PLUM)]
    if l==1:grip=[grip[i] for i in [0,1,3,5,6,11,12]]
    if l==2:grip=[(0,-6.0,PLUM),(18.6,-6.0,GOLD),(14,146,FRUIT),(14,170,PLUM),(0,170,PLUM)]
    axis(grip,[12,8,6][l],(218,251))
    if l<2:
        q=BASE+.17*FAR
        i=len(m.faces)
        vv=unit(np.cross(FAR,X))
        m.pipe([q+FAR*d*.001+X*x*.001 for d,x in [(-3,-3),(6,-4),(14,-10),(22,-9),(26,0),(22,9),(14,10),(6,4),(-3,3)]],
               .0018,'b87845',5 if not l else 3,ref=vv,caps=False)
        for _,_,a,*_ in m.faces[i:]:a[:]=6*k
    # Zero is the front lip, not the start of the flat part of the pan.
    for p,c,uv,*_ in m.faces:p[:,2]-=.00871
    return m
def make(add):
    add('broad-pan','Rolled enamel dustpan','Tools','dustpan pan cleaning sweep green iron enamel copper workshop kitchen tool ash brush household',
        'A broad low toe, a rolled ivory edge and a turned wooden handle. Seat at the toe, with +Z pointing out of the pan. Flat inside floor 2.18 mm above ground.',pan,(-37,47),
        states=[('room','Room','Wire lip and turned grip kept.',lambda:pan(1)),('distant','Distant','Fewer corners and a plain rim.',lambda:pan(2))],
        summary='Green enamel with a tiled grain on the wooden handle. All the scuffs and chips follow a shared roughness field.')
