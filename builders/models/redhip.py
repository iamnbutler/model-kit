"""Four clay pitches over a square room. All tiles and the diagonal
crown share the pantile atlas. The curved ridge sections occupy their
own strips in the net. No coincident overlay at the four mitres."""
from redcourse import Tile,HALF,Y,X,Z,V,CROWN,WALL,EAVE,RUN,PITCH
from mesh import rot,tint
from math import sin,cos,pi
import numpy as np
# A small cut on the bias leaves rain clear of the masonry at every
# corner. Fourteen rolled clay channels along each outside edge.
CUT=.136
FREE=RUN-CUT
DELTA=FREE/7
RIM=EAVE-.054
def deck(d):return CROWN-d*PITCH
def clean(loop):
    pts=[]
    for p in loop:
        if not pts or np.max(abs(pts[-1]-p))>1.e-9:pts.append(p)
    if np.max(abs(pts[-1]-pts[0]))<1.e-9:pts.pop()
    return pts
def baked(m,ps,colour,side):
    pts=clean(ps)
    if len(pts)<3:return
    start=len(m.faces)
    m.face(pts,colour,side)
    if m.l<2:m.cast(start)
def station(l):
    if l==2:return [(.0,.0),(7.,.0)]
    if l==1:profile=[(.0,.0),(.75,.024)]
    else:profile=[(.0,.0),(.284,-.008),(.538,.003),(.749,.032),(.867,.023),(.946,.006)]
    return [(j+i,h)for j in range(7)for i,h in profile]+[(7.,.0)]
def ribmap(l):
    # Each slope and both flanks of the hip meet *the same* vertices,
    # even where the silhouette has many more lobes than the mitre.
    return ([*range(8)],[0,3,7],[0,7])[l]
def flow(m,top,low,sight,paint,crop=None):
    # Triangulate two polylines with common, strictly increasing u.
    # Use the shorter available diagonal at each step. Adjacent rows
    # may coalesce at the gable corner on the final triangle.
    i=j=0
    while i<len(top)-1 or j<len(low)-1:
        a=top[i];b=low[j]
        limit=len(top)-(2 if crop is not None else 1)
        if j==len(low)-1 or (i<limit and top[i+1][0]-b[0]<low[j+1][0]-a[0]):
            i+=1;c=top[i]
        else:
            j+=1;c=low[j]
        p=[v[1]for v in (a,b,c)]
        if len(clean(p))<3:continue
        color=[v[2]for v in (a,b,c)] if paint is None else paint
        if crop is not None:m.face(p,color,sight,uv=[crop(v)for v in (a,b,c)])
        else:m.face(p,color,sight)
def slope(m,sector):
    R=rot(90.*sector).round(0)
    axis=R@Z
    if m.l==2:
        a=R@V(-FREE,EAVE,RUN);b=R@V(FREE,EAVE,RUN)
        m.face([a,b,R@V(.0,deck(CUT),CUT)],'ffffff',Y,
           uv=[V(20.,381.)*m.k,V(428.,381.)*m.k,V(224.,21.+360.*CUT/RUN)*m.k])
        m.face([a,b,b-Y*.054,a-Y*.054],['ab5132','ab5132','672f20','672f20'],axis)
        return
    for s in [-1,1]:
        u0=[2,3,1,4,1,2,4,3][sector*2+(s>0)]
        def point(u,y,d):return R@V(s*u*DELTA,y,d)
        def uv(v):
            u=v[0];d=v[3]
            return V(20.+34.*(u0+u),21.+360.*d/RUN)*m.k
        high=[]
        for a in ribmap(m.l):
            d=CUT+a*DELTA
            high.append((a,point(a,deck(d),d),None,d))
        outer=[(a,point(a,EAVE+h,RUN),tint('b95f39',1.+h*6.14),RUN) for a,h in station(m.l)]
        strip=[(a,point(a,RIM,RUN),'6b2f20') for a in range(8)]
        flow(m,high,outer,Y,'ffffff'if sector!=2 else'f8eee2',uv)
        flow(m,outer,strip,axis,None)
def hip(m,sector):
    R=rot(90.*sector).round(0)
    diag=R@(X+Z)
    n=[6,4,2][m.l]
    h=np.linspace(-1.,1.,n+1)
    def rail(d,gain=1.,delta=.0):
        w=CUT*.5
        q=[]
        for t in h:
            x=d if abs(t)==1. else d-delta
            q.append(R@V(x-w+w*sin(t*pi*.5),deck(x)+.111*gain*cos(t*pi*.5),x-w-w*sin(t*pi*.5)))
        return q
    now=rail(CUT)
    core=V(0,CROWN+.104,0)
    for k in range(n):
        baked(m,[core,now[k],now[k+1]],'c76837',Y)
    for ix in ribmap(m.l)[1:]:
        d=CUT+DELTA*ix
        # The lip at each overlap is a return within the socket.
        # The outermost points are shared with the two deck seams.
        faces=[(rail(d),False)]
        if not m.l and ix<7:faces.insert(0,(rail(d,1.078,.0125),True))
        for following,rim in faces:
            for k in range(n):
                paint=['823e25','af5335','d36a3d','c35c37','a1462b','a94629'][min(5,int(6.*k/n))]
                if not rim and len(faces)==2:paint='863c25'
                hint=Y+R@V((h[k]+h[k+1])*.67,.0,-(h[k]+h[k+1])*.67)+diag*.26
                baked(m,[now[k],following[k],following[k+1],now[k+1]],paint,hint)
            now=following
    a=now[0]-.054*Y;b=now[-1]-.054*Y
    for k in range(n):baked(m,[a,now[k],now[k+1]],'a8492d',diag)
    baked(m,[a,now[-1],b],'823c22',diag)

def cornice(m,sector):
    R=rot(90.*sector).round(0)
    out=R@Z
    diag=R@(X+Z)
    def eave(y,z,k):
        return [R@V(x,y,d)for x,d in [(k-z,z),(z-k,z),(z,z-k)]]
    # A proper wall bed and a sloping timber ceiling meet without
    # leaving the underside of the roof open.
    rings=[(RIM,RUN,CUT,'563423',out-Y)]
    if m.l<2:
        rings.extend([(.181,1.758,.05,'76523c',out)])
        if not m.l:
            rings.extend([(.167,1.758,.05,'a6784b',out),
                         (.149,1.746,.038,'76513d',out),(.056,1.746,.038,'573724',out)])
    rings.extend([(.0,WALL,.0,'634431',-Y),(.0,HALF,.0,'795138',-out)])
    if m.l<2:rings.append((.277,HALF,.0,'765438',-Y))
    for i,(old,new)in enumerate(zip(rings,rings[1:])):
        a,b,c=eave(*old[:3])
        d,e,f=eave(*new[:3])
        colour,hint=old[3:]
        if i==0 and m.l<2:
            high=range(-7,8)
            start=[(v,R@V(v*DELTA,RIM,RUN),colour)for v in high]
            end=[(-7.,d,colour),(7.,e,colour)]
            flow(m,start,end,hint,colour)
        else:baked(m,[a,b,e,d],colour,hint)
        baked(m,[b,c,f,e],colour,(diag if abs(hint@out)>.5 else hint))
    a,b,_=eave(*rings[-1][:3])
    baked(m,[a,b,V(0.,CROWN-.133,.0)],'63432e',-Y)
def cap(l=0):
    m=Tile(l)
    for i in range(4):
        slope(m,i);hip(m,i);cornice(m,i)
    return m
def make(add):
    add('four-hips','Clay roof with four hips','Architecture',
        'roof four hip hipped pyramid pantile terracotta ceramic tile diagonal cap cottage square room corner eaves canopy',
        'Set the pivot at the centre of the wall heads. Covers a 2.928 m square room with 244 mm walls and 192 mm of overhang. Four slopes return to a single high point.',
        cap,(34,22),base=('near','Close'),states=[
          ('room','Street','Simpler rolled profile. Full eaves and ridge sockets.',lambda:cap(1)),
          ('distant','Distant','Plain underside with the same bearing and diagonal caps.',lambda:cap(2))],
        summary='One opaque draw with the same clay sheet as the workshop roof. Shaded timber under the eaves and an enclosed ceiling.')
