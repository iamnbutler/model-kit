"""Wall-trained growth. Wood and leaf mesh use one material at each
distance. Width follows the base of the blade, fall runs down the rib.
"""
from broadleaf import *
from scipy.spatial import Delaunay
from scipy.interpolate import CubicSpline
from build import part
from farfoliage import wall_tile
from breeze import Breeze

class Growth(Surface):
    def __init__(self,level=0):
        a,n=green(level)
        super().__init__(paint=Pixels(a),normal=n,rough=.781,repeat=False,
            both=True,cut=True,relief=.83)
        self.cell=a.height
        self.margin=a.width-2*a.height
        self.px=self.cell/256.
        self.lod=level
        self.segments=[]
    def face(self,p,c,side=None,uv=None,norm=None,smooth=None):
        if uv is None:
            q=self.margin*.343
            uv=[(q,q)]*len(p)
        super().face(p,c,side,uv,norm,smooth)
def leaves(m,root,down,normal,length,width,colour,seed,fold=.18,lean=.18,twist=.067,flip=False):
    q=random.Random(seed)
    v=unit(down)
    u=unit(np.cross(normal,v))
    out=np.cross(v,u)
    # The normal points out of the wall. Some leaves have a turned
    # edge which discloses the stippled underside.
    cell=seed%2
    s=-1 if flip else 1
    def position(q):
        x,y=(q-BASE)/182.
        bend=(.21*lean*y-lean*y*y)+.04*y
        z=bend+fold*(abs(x)+.17*y)*(.35+1.3*y)+twist*x*(.74-1.867*y)
        pos=root+u*width*x+v*length*y+out*length*z
        return pos
    if m.lod==0:
        points=np.array([[27,9],[217,9],[254,72],[254,173],[192,199],[144,254],[105,254],[59,202],[1,173],[1,68],
            [128,57],[126+q.random()*5,146]],float)
        faces=Delaunay(points).simplices
    elif m.lod==1:
        points=np.array([[1,11],[254,11],[254,254],[1,254],[128,57]],float)
        fold*=.633;lean*=.606;twist*=.672
        faces=np.array([[0,4,1],[1,4,2],[2,4,3],[3,4,0]])
    else:
        points=np.array([[1,12],[254,12],[254,254],[1,254]],float)
        faces=np.array([[0,2,1],[2,0,3]])
        # Deliberately planar for the smallest foliage.
        lean=0;fold=0;twist=0
    pts=np.array([position(a) for a in points])
    # A warmer rim and a darker base where the leaf meets the spray.
    y=points[:,1]
    x=points[:,0]
    tinting=np.minimum(1.,.787+.191*ramp(abs(x-128),13.,99.)+.088*y/225.)
    colour=rgb(colour) if isinstance(colour,str) else np.asarray(colour)
    c=colour*tinting[:,None]
    uv=points.copy()
    if s<0:uv[:,0]=256.-uv[:,0]
    uv=uv*m.px+V(m.cell*cell+m.margin,0)
    group=object()
    m.segments.append((len(m.faces),len(faces),root,u,v,out,seed))
    for f in faces:m.face(pts[f],c[f],side=out,uv=uv[f],smooth=group)
def sprue(m,a,b,r,col,n=3):
    # A three-sided stalk tapers into the leaf. Both ends extend a little
    # into their neighbours so the very last pixels retain their colour.
    d=unit(b-a)
    x=unit(np.cross(d,Y if abs(d[1])<.891 else X))
    y=unit(np.cross(d,x))
    vs=circle(n)*r
    if m.lod==0:
        q=a+np.outer(vs[:,0],x)+np.outer(vs[:,1],y)
        for j in range(n):m.face([q[j-1],q[j],b+.0013*d],col)
    else:
        m.face([a-x*r*1.319,a+x*r*1.319,b+d*.0018],col)
def wire(m,line,r,c='73522c',wood=False):
    v=np.asarray(line,float)
    rad=np.broadcast_to(r,len(v)).copy()
    if m.lod==0 or wood and m.lod==1:
        m.pipe(v,rad,c,n=(5 if wood and not m.lod else 3),smooth=True,caps=(wood,False))
        if wood:m.carrier=(len(m.faces),v,rad,c)
        return
    # A flat ribbon follows the cane in a lower detail model.
    d=np.gradient(v,axis=0)
    across=np.cross(Z,d)
    across/=np.maximum(1.e-8,np.linalg.norm(across,axis=1)[:,None])
    a=v+across*rad[:,None]*1.14
    b=v-across*rad[:,None]*1.14
    for j in range(len(v)-1):
        m.face([a[j],a[j+1],b[j+1],b[j]],c,Z)
def hook(m,base,across,v,turns,length,c='ac8238'):
    # Young coiling tendril, narrowing at the free end.
    bends=[base]
    r=length
    u=unit(across)
    a=unit(v)
    n=unit(np.cross(a,u))
    b=base+r*u
    for f in np.linspace(0,1,1+round(turns*7)):
        t=f*turns*tau
        bends.append(b+r*.38*((1-cos(t))*.81*u+(1-f*.81)*sin(t)*a)+r*(f*.413)*n)
    wire(m,bends,np.linspace(.00136,.000343,len(bends)),c)
def gallery(m,start,shape,count,seed,size=.108,side=1,shade=1.):
    curve=start+np.array(shape)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
    route=CubicSpline(t/t[-1],curve)
    dry=m.lod
    delta=np.linspace(0,1,[count+1,1+count,1+count][dry])
    stem=route(delta)
    wire(m,stem,np.linspace(.00352,.00078,len(delta)),'876232')
    rng=random.Random(seed)
    for j in range(count):
        a=(j+1.)/count
        v=stem[j+1]
        s=(-1)**j*side
        phase=seed*31+j
        # Alternating leaves. The outgoing stalks point a little upward
        # before the weight of each broad blade pulls its tip down.
        along=unit(route(a,1))
        cross=unit(np.cross(along,Z))
        direction=unit(s*cross*rng.uniform(.47,1.32)+.41*along+rng.uniform(.24,.85)*Z+.57*Y)
        reach=size*rng.uniform(.347,.691)*(1.-.391*a*a)
        root=v+direction*reach
        out=unit(V(rng.uniform(-.46,.48),rng.uniform(-.14,.94),1.))
        across=s*cross
        tilt=rng.uniform(.33,.98)
        down=unit(V(0,-1.,.065)+across*tilt+along*.374+V(rng.uniform(-.42,.481),rng.uniform(-.07,.242),rng.uniform(-.393,.632)))
        if down[2]<-.241:down=unit(down+Z*.29)
        out=unit(out+.788*Y*np.clip(down[2],0,1))
        length=size*rng.uniform(.718,1.212)*(1.-.45*a**4)
        width=length*rng.uniform(.823,1.132)
        tone=rng.choice(['91a976','a1ac7e','b4b777','c4d18e','a5bd84','b0c582','93b18d'])
        fresh=rgb('fff5a2')
        col=(rgb(tone)+(fresh-rgb(tone))*(.64*a**2+.23*rng.random()))*shade
        if m.lod<2:sprue(m,v,root,.00157,'9c863d')
        else:sprue(m,v,root,.00198,'84703e')
        leaves(m,root,down,out,length,width,col,phase,rng.uniform(.083,.403),
            rng.uniform(-.146,.283),rng.uniform(-.263,.249),rng.choice([True,False]))
        if m.lod==0 and (j==1 or j==count-2) and seed%3:
            hook(m,v,-s*cross+.366*Z+.468*Y,along,1.436,.041 if j==1 else .025)

def trellis(lev=0):
    m=Growth(lev)
    line=[(0,0,.012),(-.016,.14,.024),(.014,.237,.033),(.023,.333,.037),
         (-.015,.503,.019),(-.074,.68,.049),(-.023,.787,.05),(-.019,.91,.056),
         (-.068,1.075,.043),(.031,1.328,.058),(.047,1.488,.051),(.029,1.604,.032),
         (.07,1.674,.044),(.187,1.769,.049),(.271,1.902,.028)]
    pts=np.array(line)
    wire(m,pts,np.linspace(.0138,.0033,len(pts)),'664326',True)
    for i,route,n,sz,seed in [
        (1,[(0,0,0),(-.054,.103,.031),(-.176,.256,.023),(-.19,.389,.053)],5,.122,73),
        (3,[(0,0,0),(.108,.161,.072),(.147,.268,.086),(.084,.366,.064)],6,.104,171),
        (5,[(0,0,0),(.071,.014,.083),(.112,.178,.069),(.053,.286,.041)],6,.121,716),
        (7,[(0,0,0),(-.114,.134,.027),(-.213,.267,.007),(-.23,.394,.033)],5,.136,503),
        (8,[(0,0,0),(.112,.068,.073),(.198,.166,.03),(.237,.287,.063)],6,.131,248),
        (10,[(0,0,0),(-.104,.081,.136),(-.134,.162,.114),(-.122,.32,.066)],6,.135,327),
        (12,[(0,0,0),(.116,.039,.066),(.276,.055,.064),(.346,.112,.034)],6,.119,928),
        (14,[(0,0,0),(-.056,.076,.008),(-.117,.123,.021),(-.222,.165,.032)],4,.112,103)]:
        gallery(m,pts[i],route,n,seed,sz,side=(-1)**i)
    return m
def trailing(lev=0):
    m=Growth(lev)
    line=[(.0,0,.006),(.017,-.106,.037),(-.051,-.223,.068),(-.128,-.304,.079),(-.116,-.436,.091),(-.165,-.614,.078)]
    pts=np.array(line)
    wire(m,pts,np.linspace(.0065,.00245,len(pts)),'795029',True)
    for i,r,n,size,seed in [
        (1,[(0,0,0),(.119,-.048,.022),(.144,-.173,.054),(.089,-.253,.151)],6,.129,3402),
        (1,[(0,0,0),(-.099,-.004,.046),(-.174,-.091,.083),(-.264,-.153,.081)],5,.117,147),
        (3,[(0,0,0),(.058,-.114,.06),(.131,-.147,.04),(.176,-.289,.085)],6,.141,823),
        (4,[(0,0,0),(-.123,-.022,.044),(-.18,-.068,.051),(-.192,-.182,.067)],4,.104,291),
        (5,[(0,0,0),(-.046,-.086,.032),(-.051,-.173,.06),(-.03,-.243,.118)],5,.095,311)]:
        gallery(m,pts[i],r,n,seed,size,(-1)**i)
    return m
def over(lev=0):
    m=Growth(lev)
    stem=[(0.,0.,.013),(.143,.022,.034),(.237,.015,.046),(.426,-.074,.049),(.519,-.069,.061),
          (.763,.034,.053),(.904,.041,.051),(1.047,.012,.063),(1.184,.031,.066),(1.307,.013,.081)]
    p=np.array(stem)
    wire(m,p,np.linspace(.0138,.0045,len(p)),'614124',True)
    for i,v,n,size,seed in [
        (1,[(0,0,0),(-.028,-.094,.013),(.102,-.235,.086),(.125,-.367,.091)],6,.139,1565),
        (1,[(0,0,0),(.083,.028,.058),(.168,-.068,.086),(.317,-.099,.066)],6,.157,381),
        (3,[(0,0,0),(.014,-.067,.027),(.083,-.154,.054),(.148,-.219,.129)],5,.126,1274),
        (4,[(0,0,0),(.108,-.041,.051),(.192,-.148,.106),(.209,-.304,.052)],6,.139,23),
        (5,[(0,0,0),(.073,-.064,.093),(.159,-.118,.078),(.289,-.159,.093)],6,.17,3181),
        (7,[(0,0,0),(-.046,-.118,.026),(.052,-.256,.038),(.053,-.357,.087)],6,.141,79),
        (8,[(0,0,0),(.114,-.113,.078),(.188,-.163,.091),(.247,-.238,.169)],5,.119,942),
        (9,[(0,0,0),(.078,-.032,.038),(.167,-.071,.023),(.205,-.176,.09)],4,.113,401)]:
        gallery(m,p[i],v,n,seed,size,(-1)**i,.967)
    return m
def make(add):
    for k,title,func,desc in [
        ('grape-stem','Climbing grapevine',trellis,'A twisting stem with eight shoots, fastened to a wall. The wood rises from the base at the origin and leans to the right.'),
        ('grape-trail','Trailing vine',trailing,'Hang the woody stem from the underside of a lintel or bough. Five new shoots droop toward the floor.'),
        ('grape-arbour','Leafy crosspiece',over,'A woody vine trained to run horizontally across a lintel for a metre and a half. Young tips and small tendrils hang down.')]:
        add(k,title,'Nature','vine grape leaves plant greenery arch stone wall climbing hanging trellis shade balcony foliage',
            desc+' Place on a support facing +Z.',func,(9,5),
            base=('close','Close'),states=[
             ('breeze','Breeze','A short gust turns the leaves at their stalks. Wood and attachment points stay still.',lambda f=func:Breeze(f())),
             ('room','Room','Simplified leaf folds with the same outline, at the same attachment point.',lambda f=func:f(1)),
             ('rustle','Light breeze','Same movement on the lighter room mesh.',lambda f=func:Breeze(f(1))),
             ('light','Light','A single bent cane and cutout leaves. Best from in front.',lambda f=func:f(2)),
             ('distant','Across a street','Thin woody carrier and cutout leaves with a normal map. Best seen within 25 degrees of the front.',lambda f=func:wall_tile(f(),cuts=9 if f==trailing else 13,extra=.032 if f==trellis else -.196))],
            summary='Single cutout material. Serrated leaves overlap in depth to cast broken shadows. Two original vein patterns and fine embossed relief at close range.')
