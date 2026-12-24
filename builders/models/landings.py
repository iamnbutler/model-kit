"""A straight half-flight with a return on the next landing.
The top riser and the bearing at the next floor are both included.
The front edge of that floor lies at z=2.196. Width 1.464.
"""
from oldpaint import *
from metalpress import pressing
from build import part
import shapely
RISE=1.586
RUN=2.196
WIDTH=1.464
STEP=1586./9.
GOING=(2196.-24.)/8.
PITCHANG=STEP/GOING
APRON=176.
POST=-675.
POSTZ=56.
HEAD=913.
SPAN=2196.
SIDE=622.
SAGE='567d71';DEEP='2e4b46';PALE='a2bba1';SALT='7c9f8d';PEAR='42685d'
WALNUT='885231';HONEY='c79455';CORN='e8b57b';OAK='b67845';UMBER='814b2f';SHADOW='5d392a'
def mainprofile(l=0):
    # z,y at each point, and finish of the edge ending there.
    p=[(-22. if l==2 else 0,0,DEEP)]
    for i in range(9):
        z=i*GOING
        h=(i+1)*STEP
        c=tint(HONEY,1.-.041*cos(i*2.+.1))
        if not l:
            p+=[(z,h-42,PALE),(z-9,h-42,DEEP),(z-9,h-35,SAGE),
                (z-16,h-35,WALNUT),(z-22,h-29,OAK),
                (z-22,h-6,OAK),(z-17,h,CORN)]
        elif l==1:p+=[(z,h-31,PALE),(z-22,h-31,UMBER),(z-22,h,OAK)]
        else:
            p.append((z-22.,h,PALE))
        p.append((SPAN if i==8 else z+GOING-(22. if l==2 else 0),h,c))
    p.extend([(SPAN,1342,DEEP),(302.,0,PEAR)])
    return p
def crosssection(m,points,x0,x1,endgrain):
    start=len(m.faces)
    v=np.array([(z,y) for z,y,c in points])
    poly=shapely.Polygon(v)
    assert poly.is_valid,poly
    s=1 if shapely.is_ccw(poly.exterior) else -1
    def loc(x,p):return V(x,p[1],p[0])*.001
    for j,(z,y,c) in enumerate(points):
        a,b=v[j-1],v[j]
        dz,dy=b-a
        pts=[loc(x0,a),loc(x0,b),loc(x1,b),loc(x1,a)]
        d=np.linalg.norm(b-a)
        u=(a.sum()*.48*m.tile/244)%m.tile
        uv=m.tile/244.*np.array([[x0,u],[x0,u+d],[x1,u+d],[x1,u]])
        m.face(pts,c,V(0,-s*dz,s*dy),uv=uv)
    for tri in shapely.constrained_delaunay_triangles(poly).geoms:
        pts=list(tri.exterior.coords)[:-1]
        for x,out in [(x0,-X),(x1,X)]:
            m.face([loc(x,p) for p in pts],endgrain,out,uv=np.asarray(pts)*m.tile/244)
    retile(m,start)
def altitude(z):return STEP+PITCHANG*z
def string(z):return altitude(z)+45.
def midrail(z):return altitude(z)+HEAD
def half(level=0):
    m=painted(level)
    crosssection(m,mainprofile(level),-SIDE,SIDE,DEEP)
    for a,b in [(-732,-SIDE),(SIDE,732)]:
        p=[(0,0,DEEP),(0,string(0),SALT),(SPAN,string(SPAN),SAGE),(SPAN,1342,PEAR),(302.,0,SAGE)]
        crosssection(m,p,a,b,SAGE)
    return m
def member(m,axis,a,b,w,h,c,slope,bottom=False):
    # The two end cuts are vertical. A butt joint can go straight up
    # against a newel, and it still works on a level landing.
    x=axis
    p=[(a,slope(a)-h,PEAR),(a,slope(a),c),(b,slope(b),c),(b,slope(b)-h,c)]
    crosssection(m,p,x-w/2,x+w/2,c)
def newel(m,x,z,base,top):
    ground=base
    base=base(z)
    h=top-base
    l=m.lod
    crosssection(m,[(z-39.,ground(z-39),SAGE),(z-39.,top,SAGE),(z+39.,top,SAGE),(z+39.,ground(z+39),SAGE)],x-39.,x+39.,SAGE)
    if l==2:return
    timber(m,(x,top+9.,z),(96,18,96),WALNUT,b=2.3)
    timber(m,(x,top+23.,z),(85,10,85),HONEY,b=2.4)
    if not l:
        timber(m,(x,base+96.,z),(89.,112.,89.),PEAR,b=2.63)
        timber(m,(x,base+157.,z),(92.,9.,92.),SALT,b=1.42)
        # Finial in the same wood as the rail, with a little reflected
        # colour from the paint. The end grain is supplied separately.
        k=len(m.faces)
        pressing(m,[(33.,28,HONEY),(34.,35,OAK),(20,39,WALNUT),(18.,47,UMBER),
            (29,55,OAK),(36.,68,HONEY),(37.,81,CORN),(30.,96,HONEY),
            (19.,106,HONEY),(0.,111,CORN)],8,at=V(x,top,z)*.001)
        for p,c,uv,*_ in m.faces[k:]:
            uv[:]=p[:,[2,1]]*m.tile/.244
        retile(m,k)
def balustrade(m,x,left,right,mid,base,spindles,stand=(True,True)):
    l=m.lod
    a,b=left+39,right-39
    if stand[0]:newel(m,x,left,base,mid(left)+58)
    if stand[1]:newel(m,x,right,base,mid(right)+58)
    member(m,x,a,b,61.,68.,OAK,lambda z:mid(z)+27.)
    if l!=2:
        member(m,x,a,b,79.,14.,HONEY,lambda z:mid(z)+41.)
        member(m,x,a,b,45.,15.,WALNUT,lambda z:mid(z)-41.)
    if not l:
        member(m,x,a,b,73.,6.,CORN,lambda z:mid(z)+47.)
    start=a+47.;end=b-47.
    if l==2:spindles=spindles//2+1
    for z in np.linspace(start,end,spindles):
        lo=base(z);hi=mid(z)-38.
        if l:
            w=31 if l==1 else 48
            # Exact sloping cuts where each spindle meets the stringer.
            p=[(z-w/2,base(z-w/2),SALT),(z-w/2,mid(z-w/2)-(56 if l==1 else 41),SALT),
               (z+w/2,mid(z+w/2)-(56 if l==1 else 41),SALT),(z+w/2,base(z+w/2),SALT)]
            crosssection(m,p,x-w/2,x+w/2,SALT)
        else:
            p=[(z-16,base(z-16),SALT),(z-16,lo+118,SALT),(z+16,lo+118,SALT),(z+16,base(z+16),SALT)]
            crosssection(m,p,x-16,x+16,SALT)
            p=[(z-16,hi-114,SALT),(z-16,mid(z-16)-56.,SALT),(z+16,mid(z+16)-56.,SALT),(z+16,hi-114,SALT)]
            crosssection(m,p,x-16,x+16,SALT)
            k=len(m.faces)
            tup=[(15,lo+118,SALT),(17,lo+130,SAGE),(12.5,lo+147,PALE),(12,lo+241,SALT),
                 (18,hi-182,SAGE),(16,hi-158,PALE),(11,hi-133,SAGE),(15,hi-114,SALT)]
            pressing(m,tup,6,at=V(x,0,z)*.001)
            for p,c,uv,*_ in m.faces[k:]:uv[:]=p[:,[0,1]]*m.tile/.244
            retile(m,k)
def rails(level=0,flat=False):
    m=painted(level)
    if flat:
        timber(m,(0,19.,1098.),(83,38,2196),SAGE,b=2.)
        balustrade(m,0,56.,SPAN-56.,lambda z:HEAD,lambda z:38.,16)
    else:
        balustrade(m,POST,POSTZ,SPAN-POSTZ,midrail,string,16)
    return m
def course(l=0):
    s=[None,'room','distant'][l]
    return [part('house-stair',state=s),part('stair-rail',state=s)]
def make(add):
    data=[
        ('house-stair','Oak half flight','timber steps tread riser downstairs landing rise',
            'Nine risers on two closed strings. Climb towards +Z from the centre of the first riser. Follow with a landing at (0, 1.586, 2.196) m. The nose projects 22 mm towards the lower landing.',half,(143.,23.)),
        ('stair-rail','Green stair rail','handrail balusters left green painted spindle railing rise',
            'The left rail for a nine-rise oak half flight. Posts sit on the sloping string at X −675 mm. Use the same pivot as the stair.',rails,(132.,17.)),
        ('gallery-rail','Landing balustrade','handrail baluster guardrail landing gallery railing balcony',
            'A 2.196 m length of green balustrade with turned newels. Origin at the foot of the near edge, extending along +Z.',lambda l=0:rails(l,True),(113.,16.))]
    for k,name,tags,text,f,view in data:
        add(k,name,'Architecture','interior stair staircase house oak '+tags,text,f,view,base=('near','Close'),states=[
            ('room','Room','Simpler woodwork and paint.',lambda:f(1)),('distant','Distant','The same run with no woodgrain.',lambda:f(2))])
    add('oak-flight','Stair to a half landing','Architecture','stairs staircase riser oak green railing interior',
        'An oak flight with one turned balustrade on the left. Width 1.464 m. Stack with a second flight and a landing to gain 3.172 m.',
        course(),(143,22))
