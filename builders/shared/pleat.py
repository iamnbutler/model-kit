"""Reed and silk folding fan. The ribbon runs through paired right triangles
between the ribs. The last guard first turns outward on a slip stop.
Metres. The axle runs along +Z. Straight ahead is +Y. Front faces +Z.
"""
from mesh import *
N=14
STEP=radians(106.4/N)
ZSTEP=.00118
INNER=.1052
OUTER=.2378
SAG=.0176
HALF=math.hypot(sin(STEP/2),SAG)
RISE=.07371
THIN=.000116
LEAD=.079
def unitrad(a):
    a=np.asarray(a)
    return np.sin(a)[...,None]*X+np.cos(a)[...,None]*Y
def side(a):return np.cross(unitrad(a),Z)
def radial(j,t):return (np.asarray(j)-N*.5)*STEP*np.maximum(0,(t-LEAD)/(1-LEAD))
def guard(t):return radial(N,t)+RISE*np.minimum(1.,np.asarray(t)/LEAD)
def normal(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def shape(t,div=3):
    # Rigid leaves from a single hinge. Give each rib a place in the
    # stack behind its neighbour. In a pair of facets the half-chord is
    # v and a perpendicular to it in the plane of the section is n.
    # r is the local meridian distance from the rivet to that section.
    a=radial(np.arange(N+1),t)
    radii=np.linspace(INNER,OUTER,div+1)[:,None,None]
    # The reeds taper and bend towards one another where the silk starts.
    # Each spoke in the leaf then projects back to the same virtual apex.
    # This keeps the material developable even just as the fan opens.
    spacing=ZSTEP*radii/OUTER
    A=radii*unitrad(a)+(np.arange(N+1)-N*.5)[:,None]*spacing*Z
    v=(A[:,1:]-A[:,:-1])*.5
    u=unitrad((a[1:]+a[:-1])*.5)
    n=normal(np.cross(v,u))
    depth=np.sqrt((HALF*radii)**2+(spacing*.5)**2-np.sum(v*v,axis=-1,keepdims=True))
    M=.5*(A[:,:-1]+A[:,1:])+depth*n
    # The tiny scallop at the outer edge terminates each fold.
    M[-1]*=(OUTER-.00136)/OUTER
    m=(div+1,2*N+1,3)
    pts=np.empty(m)
    pts[:,::2]=A
    pts[:,1::2]=M
    # Each side gets its own finish. The compressed fold becomes thin
    # when closed. Tangent and cross-section provide actual facet normals.
    shift=np.empty(m)
    shift[:,1::2]=n
    shift[:,0]=n[:,0]
    shift[:,-1]=n[:,-1]
    shift[:,2:-1:2]=normal(n[:,1:]+n[:,:-1])
    sine=np.linalg.norm(v[:,:1],axis=-1,keepdims=True)/np.hypot(HALF*radii,.5*spacing)
    shift*=1./np.sqrt(.014+.986*sine*sine)
    front=pts+THIN*.5*shift
    back=pts-THIN*.5*shift
    return np.stack((front,back))
def faces(div=3):
    a=[];ids=[];facets=[]
    def quad(s,l,j=0):
        ids.append(s)
        facets.append(j)
        a.append(l)
    for s in range(2):
        for k in range(div):
            for i in range(2*N):
                p=[(s,k,i),(s,k,i+1),(s,k+1,i+1),(s,k+1,i)]
                quad(s,[p[0],*p[:0:-1]] if s else p,i)
    for k in [0,div]:
        for i in range(2*N):
            a0=[(0,k,i),(1,k,i),(1,k,i+1),(0,k,i+1)]
            quad(2,a0[::-1] if k==div else a0)
    for i in [0,2*N]:
        for k in range(div):
            a0=[(0,k,i),(1,k,i),(1,k+1,i),(0,k+1,i)]
            quad(3,a0 if i==2*N else a0[::-1])
    return np.array(ids),np.array(a),np.array(facets)
def surface(t,div=3):
    _,idx,_=faces(div)
    p=shape(t,div)[tuple(idx.transpose(2,0,1))]
    return p[:,[0,1,2,0,2,3]].reshape(-1,3,3)
