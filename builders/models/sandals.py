"""T-bar sandals. A pair of vegetable-tanned field straps over the toes,
a narrow T up the instep and a heel sling. Hardware is a separate object
with a local seat at the overlapping ends. Toe along positive Z.
"""
from lasts import *
from buckles import buckle
from scipy.interpolate import CubicSpline
TOFFEE='bb6937'
BAND='bb6634'
GILT='f0c167'
ANKLE=V(44.006,99.,19.5)
BALL=V(12,76,126)
def clasp(left=True):
    # Both tongues point forward. Roll the frame about its long axis
    # at the other foot to keep the back flat against the strap.
    s=1 if left else -1
    R=np.column_stack([Z,s*X,s*Y])
    return ANKLE*V(s,1,1)*.001,R
def flat(m,a,b,dirs,widths,base=2.63,colour=BAND,closed=False,cap=(False,False),phase=0):
    # The full section measures base mm. Use the same UV direction for
    # the two edges on every strap so the stitches turn with the leather.
    if m.level==1:base*=.685
    centers=np.asarray(a);trans=np.asarray(b)
    d=np.asarray(dirs)
    d=d/np.linalg.norm(d,axis=1)[:,None]
    h=np.broadcast_to(np.asarray(widths),(len(d),))
    ruler=trans/np.linalg.norm(trans,axis=1)[:,None]
    L=centers-ruler*h[:,None]*.5
    R=centers+ruler*h[:,None]*.5
    u=phase+np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]*1.477
    l=L-d*base;r=R-d*base
    ids=[object() for i in range(4)]
    for i in range(1,len(centers)):
        j=i-1
        f=ids[0]
        us=u[i]-u[j]
        normal=d[j]+d[i]
        across=ruler[j]+ruler[i]
        m.face([L[j],L[i],R[i],R[j]],colour,normal,uv=uvbox(u[j],136,us,21),smooth=f)
        if m.level==2:
            m.face([L[j],L[i],R[i],R[j]],'965028',-normal,smooth=ids[1])
            continue
        m.face([l[j],l[i],r[i],r[j]],LINING,-normal,uv=uvbox(u[j],211,us,26),smooth=ids[1])
        m.face([l[j],l[i],L[i],L[j]],'8d4628',-across,uv=uvbox(u[j],179,us,8),smooth=ids[2])
        m.face([r[j],r[i],R[i],R[j]],'dd975b',across,uv=uvbox(u[j],184,us,6),smooth=ids[3])
    if not closed and m.level!=2:
        for i,j in [(0,1),(-1,-2)]:
            if cap[0 if i==0 else 1]:
                m.face([L[i],R[i],r[i],l[i]],'9c4d2c',centers[i]-centers[j],uv=uvbox(u[i],184,39,7))
def bridge(m,p,back=False):
    level=p.level
    n=[14,9,6][level]
    t=np.linspace(-pi*.5,pi*.5,n+1)
    k=np.sin(t)
    z=119.7-6.11*k if back else 153.7+3.92*k
    # End points start in the welt. Blossom over the foot between them.
    # Draw in on the inner side below the instep.
    lo=bed(z)+.736
    wid=rad(z)-4.968+(4.114 if back else 5.34)*np.sin(np.clip(np.cos(t),0,1)*pi)
    if level==1:wid+=1.154*np.sin(np.cos(t)*pi)
    x=axis(z)+wid*k
    y=lo+(63.1+2.891*k if back else 38.63-6.44*k)*np.cos(t)**.763
    pts=np.c_[x,y,z]
    d=np.gradient(pts,axis=0)
    s=np.stack([-np.sin(t)*0.,-np.sin(t)*.21,np.ones_like(t)],axis=1)
    normal=np.cross(s,d)
    # The normal points out on both sides of the shoe.
    direction=np.cross(d,normal)
    flat(m,pts,direction,normal,22.2 if back else 18.31,colour=TOFFEE if back else 'c4713e',phase=71)
def instep(m):
    path=np.array([[10.,75.1,129.7],[11.,78.96,123.],[10.,84.73,116.5],[9.,90.9,103.],
        [8.,98.49,91.5],[6.,108.41,79.6],[3.2,111.,72.2],[3.1,107.26,67.]])
    if m.level==1:path=path[[0,1,3,4,6,7]]
    if m.level==2:path=path[[0,2,4,5,7]]
    guide=np.repeat(X[None],len(path),axis=0)
    normal=np.cross(guide,np.gradient(path,axis=0))
    widths=13.98+5.37*ramp(path[:,2],118.,134.)
    flat(m,path,guide,normal,widths,colour='b76037',cap=(True,True))
def ankles(m):
    # The outside buckle seat is straight from Z 3.5 to 35.5 mm.
    # Let the remaining loop follow a fair curve in three dimensions.
    path=np.array([[44.,99.,35.5],[36.7,100.2,53.1],[21.,101.7,64.86],[1.12,102.5,69.3],
          [-17.,100.9,66.7],[-33.,99.2,51.4],[-39.,97.5,28.74],[-40.3,94.8,4.7],
          [-38.,91.,-18.],[-30.5,87.,-41.6],[-16.4,84.33,-55.1],[.23,83.4,-59.44],
          [18.4,85.2,-54.44],[32.31,88.41,-42.72],[39.87,92.44,-23.57],[43.01,96.42,-6.63],
          [44.,99.,3.5],[44.,99.,35.5]])
    a=path
    if m.level==0:
        # Resample all but the fastening, which stays planar.
        q=np.arange(len(path)-1)
        a=np.vstack([CubicSpline(q,path[:-1],axis=0)(np.linspace(0.,q[-1],28)),path[-1]])
    elif m.level==1:a=path[[0,2,3,4,5,7,9,11,13,14,16,17]]
    else:a=path[[0,2,3,4,5,8,10,12,14,16,17]]
    d=np.gradient(a,axis=0)
    normal=np.cross(Y,d)
    normal[[0,-1,-2]]=X
    guide=np.tile(Y,(len(a),1))
    flat(m,a,guide,normal,15.83,base=2.89,colour='ad5c34',closed=True,phase=54.)
    # Counter slings swept forward into the ankle strap at each side.
    for side in [-1,1]:
        p=np.array([[side*32.+.89,19.7,-24.4],[side*37.25+.89,26.1,-24.82],
           [side*40.17+1.08,39.,-22.79],[side*41.51+1.69,62.93,-10.97],
           [side*41.92+2.2,89.49,2.18],[side*41.21+2.15,100.2,7.94]])
        if m.level==1:p=p[[0,1,3,4,5]]
        if m.level==2:p=p[[0,2,5]]
        d=np.gradient(p,axis=0)
        guide=np.cross(X,d)
        guide[0]=Z
        n=np.cross(d,guide)*side
        flat(m,p,guide,n,17.9+5.3*ramp(p[:,1],68.,19.8),colour='b86538',cap=(False,True),phase=42.)
def sandal(level=0,left=True):
    p=Last(level);m=Tack(level)
    p.sole(m,light=True,exposed=True)
    bridge(m,p,False);bridge(m,p,True)
    instep(m)
    ankles(m)
    return m.finish(left)

def make(add):
    add('sun-sandal','T-bar leather sandal','Objects',
        'shoe pair sandal tan leather strap band t-bar left right flat summer beach foot dressing',
        'Two stitched straps, a T up the instep and a narrow heel sling. Flat fastening surface on the outside of the ankle. Set the pivot on the floor below the ankle, toe along +Z.',
        sandal,(51,29),base=('left','Left'),states=[
          ('right','Right','The mate to the left sandal.',lambda:sandal(0,False)),
          ('left-room','Left in a room','A simplified heel and fewer bends at the ankle.',lambda:sandal(1)),
          ('right-room','Right in a room','Matching right foot.',lambda:sandal(1,False)),
          ('left-far','Distant left','The straps in silhouette without image maps.',lambda:sandal(2)),
          ('right-far','Distant right','Matching silhouette.',lambda:sandal(2,False))],
        summary='For a complete pair with hardware, add roller buckles at the outer ankles. The matching buckle backs touch the leather 44 mm out, 99 mm up and 19.5 mm forward of each origin.')
