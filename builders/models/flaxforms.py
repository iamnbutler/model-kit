"""Blue flax ware. One continuous fired shell per object, including
the raised handle on the jug. Common print and glaze, separate pivots.
Profiles in mm, from the underside to the well, viewed from +Z.
"""
from mesh import *
from flaxblue import palette
from scrollware import bowl
MILK='fbf6e9'
DEEP='314d7e'
WASH='788cac'
CLEAR='ffffff'
SOLID=(23.,26.)
JUG='flax-jug'
DISH='flax-dish'
BASIN='flax-bowl'
CUP='flax-cup'
IDS=[JUG,DISH,BASIN,CUP]
def outline(parts):
    # Connect from the last point of a zone to the next point using
    # the following zone. Each region may share its smoothing group.
    profile=[]
    zones=[]
    for label,pts in parts:
        zones.extend([label]*(len(pts)-(not profile)))
        profile.extend(pts)
    assert len(zones)+1==len(profile)
    return profile,zones
def jugshape(l):
    lower=[
      [(0,3.7),(25,2.8),(26.5,0),(29.2,0),(31.3,6.3)],
      [(0,0),(29.4,0),(31.,6.3)],
      [(0,0),(29.6,0)]][l]
    wall=[
      [(46.87,19.4),(52.3,31.15),(54.4,45.),(53.6,59.62),(49.1,74.),(42.2,90.5),
       (28.41,117.),(24.83,132.)],
      [(45.1,17.4),(54.3,37.3),(53.1,61.),(49.1,74.),(42.2,90.5),(28.1,117.),(24.83,132.)],
      [(52.4,23.4),(53.6,58.),(43.,90.5),(25.,130.)]][l]
    line=[[(24.81,137.9)],[(24.91,138.)],[]][l]
    neck=[[(25.84,153.7),(29.7,163.2),(35.76,171.2)],
          [(25.98,153.7),(35.76,171.2)],[(26.23,153.7),(35.76,171.2)]][l]
    lip=[[(36.02,173.38),(33.87,174.)],[(35.1,174.)],[(34.6,174.)]][l]
    throat=[[(27.12,164.52),(22.21,153.56),(21.24,136.1),(23.02,122.3)],
          [(27.2,165.),(21.76,152.4),(21.33,132.)],
          [(21.1,151.)]][l]
    interior=[[(35.18,94.7),(47.1,66.),(49.52,37.),(44.2,24.),(26.3,10.8),(0,10.8)],
              [(35.,93.),(49.,48.),(37.,17.1),(0,10.33)],
              [(18.8,122.),(39.,86.),(47.8,39.),(0.,14.)]][l]
    return outline([('foot',lower),('bloom',wall),('line',line),('neck',neck),
        ('edge',lip),('throat',throat),('inside',interior)])
def footplate(l):
    base=[
      [(0,3.5),(41.6,3.5),(43.3,0.),(46.3,0.),(47.7,4.42)],
      [(0,0.),(46.8,0.),(48.1,4.47)],
      [(0,0),(46.,0)]][l]
    outer=[[(59.,6.7),(72.74,14.56),(85.71,17.8)],
       [(62.6,8.4),(72.2,14.1),(85.98,17.8)],[(71.31,14.4),(84.7,17.12)]][l]
    edge=[[(87.5,19.34),(87.53,20.7),(86.44,21.8)],[(87.5,20.6)],[(87.46,21.26)]][l]
    inner=[[(82.24,21.73),(71.5,19.4),(64.8,16.57),(60.,12.61),(54.8,10.6),(51.,10.23),(0,10.23)],
           [(81.72,21.6),(67.4,17.8),(58.,11.4),(51.,10.23),(0,10.23)],
           [(67.,18.),(51.,10.23),(0,10.23)]][l]
    return outline([('foot',base),('back',outer),('edge',edge),('garland',inner)])
def smallbowl(l):
    foot=[
      [(0,3.),(23.8,3.),(25.67,.0),(27.76,.0),(29.02,5.61)],
      [(0,.0),(27.93,.0),(29.3,5.61)],
      [(0,0),(28.,0)]][l]
    wall=[[(41.42,12.67),(48.53,18.14),(53.59,24.8),(57.6,34.1),(59.27,41.6)],
          [(39.71,11.8),(51.71,21.74),(59.27,41.6)],[(48.74,17.93),(59.27,41.6)]][l]
    edge=[[(59.04,42.64),(58.31,43.),(57.74,42.63)],[(57.88,43.)],[(57.49,43.)]][l]
    inner=[[(56.13,40.94),(54.24,34.2),(50.5,26.6),(45.76,20.67),(39.,15.31),(26.,10.43),(18.43,9.),(0,9.)],
         [(53.61,32.83),(45.2,20.76),(39.,15.31),(26.,10.68),(18.11,9.),(0,9.)],
         [(49.,23.),(23.04,9.),(0,9.)]][l]
    return outline([('foot',foot),('bloom',wall),('edge',edge),('poppy',inner)])
def teabowl(l):
    if l==2:
        return outline([('foot',[(0,0),(22.6,0),(23.4,5.7)]),('bloom',[(35.5,15.76),(41.3,34.11),(47.31,77.63)]),
                        ('edge',[(46.54,79.2)]),('inside',[(43.57,70.93),(36.1,23.),(22.1,8.3),(0,8.3)])])
    p,z=bowl(1)
    if l==1:
        p=[(0.,0.),*p[3:]]
        z=z[2:]
        nz=z.index('inner')
        p=p[:nz+1]+[(45.97,78.74),(43.7,71.4),(37.21,27.),(22.1,9.6),(0,7.04)]
        z=z[:nz]+['inner']*5
    return p,[dict(base='foot',body='bloom',gold='edge',inner='inside')[k] for k in z]

def pouring(neck,a,h):
    # The lip pulls out toward -X. The same deformation carries the
    # inner throat and the outer neck, keeping an open pouring channel.
    x=np.clip((h-141.)/33.,.0,1.)**1.31
    n=np.maximum(.0,-np.sin(a))**8
    v=np.clip((h-126.)/35.,.0,1.)**1.421
    neck[:,0]-=(x*11.32+v*4.821)*n
    neck[:,1]+=x*n*5.71
    neck[:,2]*=1.-.281*n*v
    return neck

def uvmap(kind,zone,t,h,r):
    # t is the angle around the body. The pattern can be viewed in
    # either direction. The plate and bowl keep one quiet foot each.
    if zone=='bloom':
        lo,hi={JUG:(6.3,132.),CUP:(5.5,77.65),BASIN:(5.61,41.6)}[kind]
        return min(512,max(.0,(t/tau+.5)*512)),201.-(h-lo)/(hi-lo)*191.
    if zone=='line':
        return min(512,max(.0,(t/tau+.5)*512)),226.-(h-132.)*2.92
    if zone in ['garland','poppy']:
        x=80 if zone=='garland'else 239
        a=r*(64./(51. if zone=='garland'else 39.))
        return x+a*sin(t),333.+a*cos(t)
    if zone in ('festoon','drops'):
        if zone=='festoon':v=406.+(r-51.)*46./35.52
        else:v=460.+(r-39.)*23./18.74+(h-15.31)*23./27.32
        return (t/tau+.5)*512.,v
    return SOLID

STEPS={JUG:(20,12,10),BASIN:(20,14,10),CUP:(20,12,8),DISH:(24,16,12)}
def spinning(kind,l=0):
    p,z={JUG:jugshape,DISH:footplate,BASIN:smallbowl,CUP:teabowl}[kind](l)
    n=STEPS[kind][l]
    ang=np.linspace(-pi,pi,n+1)
    if kind==JUG and l<2:
        inc=.223 if l==0 else .316
        ang[n*3//4-1]=pi/2-inc
        ang[n*3//4+1]=pi/2+inc
    rad=np.c_[np.sin(ang),np.zeros_like(ang),np.cos(ang)]
    shape=[]
    for r,h in p:
        q=rad*r+Y*h
        if kind==JUG:q=pouring(q,ang,h)
        q[-1]=q[0]
        shape.append(q)
    return p,z,ang,np.array(shape)

def gates(p,l):
    ring=range(len(p))
    lower,upper=[74.,137.9]if l==0 else [74.,138.]if l==1 else [58.,130.]
    a,b=[next(i for i in ring if p[i][1]==h)for h in [lower,upper]]
    n=STEPS[JUG][l]
    left,right=(3*n//4-1,3*n//4+1)if l<2 else (7,8)
    return a,b,left,right

def outline_glaze(l,zone,r,h,a):
    shade=CLEAR if l<2 else MILK
    if zone=='foot':
        if h<1.62:return 'd6c3a8'
        return 'f1ede4'if l<2 else 'dad2bc'
    if zone in ('inside','throat','neck','back'):
        tint0=.987 if zone in ('inside','neck')else .945
        if zone=='inside':tint0-=.064*(h<26.)
        return tint(shade,tint0)
    if zone=='edge':return DEEP if l!=2 else WASH
    if zone=='bloom'and l==2:
        f=abs(cos(3.*a+.212*h))**1.4
        return blend(MILK,'45649c',.021+.296*f)
    if zone in ('garland','festoon','poppy','drops')and l==2:
        return blend(MILK,'446397',.274 if r>65. or (.1<r<29.)else (.27 if r==0 else .017))
    return shade

def sweep(p,q,left,right,finish):
    # Walk a two-cell opening on each side of the strap. The top and
    # bottom loops have opposite orientation on the positive X wall.
    return np.vstack([p[left:right+1],q[right:left-1:-1]])if not finish else np.vstack([q[left:right+1],p[right:left-1:-1]])

def drawhandle(m,shape,border,l,scale):
    j,k,a,b=border
    near=sweep(shape[k],shape[k+1],a,b,False)
    far=sweep(shape[j],shape[j+1],a,b,True)
    # Centre, half-thickness, edge reach. A thumb pad over the upper
    # join then a slender rising strap. The return curls into the belly.
    arr=[(32.98,148.12,5.62,6.18),(41.22,152.4,4.56,7.14),
       (52.3,156.1,4.4,7.3),(65.6,154.62,4.6,7.62),
       (75.22,148.64,4.54,7.64),(80.74,138.51,4.19,7.32),
       (81.44,126.78,4.13,7.03),(78.21,115.22,4.02,6.83),
       (72.49,105.32,4.04,6.58),(64.64,96.29,4.33,6.47),
       (58.72,89.37,4.57,6.81),(54.78,85.03,6.91,7.77)]
    if l==1:arr=[arr[i]for i in [0,2,3,4,6,7,9,11]]
    if l==2:arr=[arr[i]for i in [1,3,5,7,9]]
    pts=np.vstack([near.mean(0),*[V(x,y,0.)for x,y,w,d in arr],far.mean(0)])
    coeff=np.asarray([(-.66,1.),(-1.,.0),(-.66,-1.),(.691,-1.),(1.,.0),(.691,1.)]if l<2 else
          [(-.85,.95),(-.85,-.95),(.85,-.95),(.85,.95)])
    rings=[near]
    for i,(x,y,width,depth) in enumerate(arr,1):
        d=unit(unit(pts[i+1]-pts[i])+unit(pts[i]-pts[i-1]))
        u=V(-d[1],d[0],.0)
        rings.append(pts[i]+coeff[:,0:1]*u*width+coeff[:,1:]*Z*depth)
    rings.append(far)
    steps=np.cumsum(np.r_[.0,np.linalg.norm(np.diff(pts,axis=0),axis=1)])
    n=len(coeff)
    for j,(v,u)in enumerate(zip(rings,rings[1:])):
        for k in range(n):
            i=(k+1)%n
            paint=k>=n//2 and i>k
            index=[k,i,i,k]
            uv=None
            if l<2:
                if paint:
                    # The stripe turns over the top of the strap. The
                    # undecorated underside has its own island.
                    uv=scale*np.array([[13.+steps[r]*2.,243.+coeff[q,1]*6.02]for q,r in zip(index,[j,j,j+1,j+1])])
                else:uv=scale*np.broadcast_to(SOLID,(4,2))
            colour='f9f5ed'if l<2 else ('94a3bb'if paint else MILK)
            m.face(np.array([v[k],v[i],u[i],u[k]])*.001,colour,uv=uv,smooth='strap')

def sparse(kind,l,h,r,k):
    # Spend a full ring on the lip, the pouring edge, both frame
    # joints and the lit silhouette. Halve the ring count under the
    # foot and in the lower part of the inside of the jug.
    if l!=0:return kind==JUG and k=='inside'
    if kind==JUG and k in ('inside','throat') and h<155.:return True
    if kind in (DISH,JUG,BASIN)and k=='foot'and h<4.10:return True
    return False
def ceramic(kind,l):
    paint=palette(l)if l!=2 else None
    m=Mesh(rough=.269,paint=paint,ao=.009 if l==0 else .0)
    scale=paint.image().width/512. if paint else .0
    p,z,ang,shape=spinning(kind,l)
    border=gates(p,l)if kind==JUG else None
    n=len(ang)-1
    thin=[sparse(kind,l,h,r,z[max(i-1,0)])for i,(r,h)in enumerate(p)]
    def index(v,t):return (v,t+1 if thin[v] and t%2 else t)
    for j,zone in enumerate(z):
        r,h=p[j];R,H=p[j+1]
        if zone=='garland' and r>51.:zone='festoon'
        if zone=='poppy' and r>39.:zone='drops'
        for k in range(n):
            if border and j in border[:2] and border[2]<=k<border[3]:continue
            pts=[index(j,k),index(j,k+1),index(j+1,k+1),index(j+1,k)]
            if not r or pts[0]==pts[1]:pts.pop(1)
            if not R or pts[-1]==pts[-2]:pts.pop(-2)
            if len(pts)<3:continue
            q=np.array([shape[v]for v in pts])*.001
            uv=None
            if l<2:
                seam=pi*1.5 if k<round(n/4) else -pi*.5
                uv=scale*np.array([uvmap(kind,zone,ang[col]+seam,p[row][1],p[row][0])if zone in ('line','bloom')
                   else uvmap(kind,zone,ang[col],p[row][1],p[row][0])for row,col in pts])
            t=[outline_glaze(l,zone,*p[row],ang[col])for row,col in pts]
            s='glaze'
            if zone=='foot':
                s=('underside'if H-h<.0 or not r else 'outer-foot') if h or H else 'sole'
            elif zone in ('inside','throat','garland','poppy','festoon','drops'):s='hollow'
            elif zone=='edge':s='edge'
            m.face(q,t,uv=uv,smooth=s)
    if border:drawhandle(m,shape,border,l,scale)
    return m

def jug(l=0):return ceramic(JUG,l)
def dish(l=0):return ceramic(DISH,l)
def basin(l=0):return ceramic(BASIN,l)
def tea(l=0):return ceramic(CUP,l)

def make(add):
    for slug,word,tag,blurb,f,view in [
       (JUG,'jug','baluster water ewer pitcher strap handle lip flower vase',
         'A narrow neck, raised pouring lip and broad shoulder. Handle on +X, pouring to −X.',jug,(21,21)),
       (DISH,'dish','plate dish fruit breakfast garland side plate cake serving',
         'A seven-flower wreath runs round the rim. The flat well has a radius of 51 mm. Stack at 10.23 mm intervals.',dish,(19,46)),
       (BASIN,'bowl','bowl washing preparation dessert flower rosette breakfast',
         'A shallow bowl with shoots on the outside and an open flower in the well. The centre is 9 mm above the table.',basin,(-24,37)),
       (CUP,'cup','handleless teacup cup tea drinking bowl beaker slip porcelain',
         'Handleless cup with a painted spray on each side. Seat it at 6 mm on the gilt footed saucer.',tea,(27,23))]:
        add(slug,'Blue flax '+word,'Kitchen',
             'tableware pottery ceramic china earthenware glaze stoneware ivory blue cobalt flax floral painted brushwork '+tag,blurb+' Origin at the centre of the foot.',
             f,view,states=[
             ('room','Room','The same ware with a smaller transfer and a lighter shell.',lambda f=f:f(1)),
             ('distant','Distant','A blue line at the lip and a cool wash stand in for the fine strokes. No texture.',lambda f=f:f(2))],
             summary='One continuous shell and a single draw. All four blue flax pieces use the same transfer at each distance.')
