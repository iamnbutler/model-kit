"""Walnut stand with a brass lip on each ink recess. The long scoop
is for a separate pen. Cut the wells through the top surface. Each
bottom is still at positive Y. All dimensions here are millimetres.
"""
from inkgrain import *
from shapely import Polygon,constrained_delaunay_triangles
NAME='lb-inkstand'
SIZE_X=162.
SIZE_Z=79.
WELLS=[(-82.,-19.),(82.,-19.)]
DEPTH=11.
RACE=17.6
FOCUS=48.3
TOP=28.
def box(y,width,depth,edge,x=0.,z=0.):
    a,b,k=width,depth,edge
    assert min(a,b)>k
    return np.array([V(u+x,y,v+z)for u,v in [(a-k,b),(a,b-k),(a,k-b),(a-k,-b),
             (k-a,-b),(-a,k-b),(-a,b-k),(k-a,b)]])
def plane(m,l,p,normal=Y,co=TREE):
    uv=p[:,::2]/V(SIZE_X*2.,SIZE_Z*2.)+.5
    face(m,l,p,co,normal,uv)
def trim(m,l,data):
    old=None
    for p,k,r in data:
        if old is not None:
            for j in range(8):
                i=(j+1)%8
                v=np.array([old[j],old[i],p[i],p[j]])
                # The timber runs parallel to the long front edge.
                # Let it continue through both little returns.
                a=(v[:,0]+SIZE_X+v[:,2]*.061)/353.+.04
                if abs(v[0,0]-v[1,0])<.003:
                    a=(v[:,2]+SIZE_Z)/207.+.097
                q=(v[:,1]+.322*v[:,2]*.1)/39.+.066
                if k==TREE and max(abs(a[0]-a[1]),abs(a[2]-a[3]))>.007:
                    uv=np.column_stack((a,q))
                    if np.ptp(v[:,1])<.01:uv=map_face(v)
                else:uv=map_face(v)
                face(m,l,v,k,None,uv,warm=r)
        old=p
    return old
def build(l=0):
    m=chart(l)
    def band(y,left,right,r,k,col=1.):return (box(y,left,right,r),k,col)
    outer=[band(.0,155.,73.,14.,TREE)]
    if l!=2:
        outer+= [band(3.24,161.42,78.79,15.2,TREE,.709),band(6.11,162.,79.,15.2,TREE,.959),
          band(7.51,161.81,78.972,15.2,RIM)]
        if not l:
            outer.extend([band(9.,159.22,77.03,14.117,TREE),
              band(9.416,156.89,74.739,13.3,TREE,.737)])
    else:outer.append(band(6.,162.,79.,15.,TREE))
    if not l:
        outer+=[band(18.181,154.26,73.867,11.531,TREE,.928),band(19.327,153.3,73.233,11.06,GUN,.817),
                band(21.361,155.121,74.114,12.237,TREE,.824),band(24.141,156.821,75.56,12.591,TREE)]
    if l<2:
        outer.extend([band(25.321,156.53,75.86,12.43,RIM),band(26.391,155.416,75.217,12.241,BRIGHT)])
    outer.append(band(TOP,151.03,72.62,11.84,TREE))
    plane(m,l,outer[0][0],-Y)
    out=trim(m,l,outer)
    openings=[]
    for x,z in WELLS:
        def piece(y,a,e):return box(y,a,a,e,x,z)
        p=[(piece(TOP,44.62,7.39),TREE,1.)]
        if not l:p.extend([(piece(28.97,43.26,6.94),RIM,.923),(piece(29.1,42.,6.39),BRIGHT,1.)])
        p.append((piece(TOP if l==2 else 28.5,40.17,6.12),RIM,1.))
        if l<2:p.append((piece(26.541,39.1,5.75),GUN,1.))
        p.append((piece(DEPTH,38.59,5.227),GUN,.728))
        openings.append(p[0][0])
        plane(m,l,trim(m,l,p),Y,JADE)
    p=[]
    def score(y,a,b,e,k,warm=1.):p.append((box(y,a,b,e,.0,FOCUS),k,warm))
    score(TOP,122.,15.41,8.34,TREE)
    if l<2:
        score(27.156,120.,13.97,7.2,RIM)
        score(25.33,119.,12.868,6.71,TREE,.714)
    if not l:score(20.61,116.,10.98,5.641,TREE,.821)
    score(RACE,113.,8.36,4.328,TREE,.816)
    openings.append(p[0][0])
    plane(m,l,trim(m,l,p))
    top=Polygon(out[:,::2],[v[:,::2]for v in openings])
    assert top.is_valid
    for t in constrained_delaunay_triangles(top).geoms:
        plane(m,l,np.array([V(x,TOP,z)for x,z in list(t.exterior.coords)[:-1]]))
    return m
def make(add):
    add3(add,NAME,'Double inkstand','Stationery',
      'polished walnut desk letter writing stationery pen ink brass desk tidy recess tray',
      'The two square wells are 82 mm either side of centre, 19 mm to the back. Stand each bottle on Y 11 mm. Set a pen in the groove at Y 17.6 mm, Z 48.3 mm. Origin at the bottom centre.',
      'A double brass lip and a shallow pen tray cut below the surface of a walnut block.',build,(26.,36.))
