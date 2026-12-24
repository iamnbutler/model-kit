"""Pack a celadon bowl with two repeated seed meshes. A deterministic
gravity drop. Search for a low pocket on the actual polygonal supports
and include each settled seed when placing its neighbours.
"""
from shelling import *
from scipy.optimize import minimize
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from functools import lru_cache

def inner():
    t=surface('slip-bowl')*1e3
    a,b,c=t.transpose(1,0,2)
    d=np.cross(b-a,c-a)
    d/=np.linalg.norm(d,axis=1,keepdims=True)
    mask=(d[:,1]>.01)&(a[:,1]<62.99)
    s=np.c_[d[mask],-np.sum(a[mask]*d[mask],axis=1)]
    return np.unique(np.round(s,6),axis=0)
class Floor:
    def __init__(self):
        self.placed=[]
        self.wall=inner()
        self.mesh=np.unique(surface('garden-pea:bulk').reshape(-1,3),axis=0)*1000.-RPEA*1000*Y
        self.initial=Rotation.align_vectors(-Y,ConvexHull(self.mesh).equations[5,:3])[0]
        self.site=[]
    def place(self,i,rng):
        # Centres and equations in millimetres make the tiny contacts
        # insensitive to tolerances used by the general-purpose optimiser.
        scale=round(float(rng.uniform(.864,1.068)),4)
        base='late' if rng.random()<.19 else 'bulk'
        turn=Rotation.from_rotvec(Y*rng.uniform(0,tau))*self.initial
        grain=turn.apply(self.mesh)*scale
        want=rng.uniform(.0,41.42)
        a=tau*(.61803398875*i+rng.normal()*.09)
        direct=np.array([cos(a),sin(a)])*want
        far=21.
        hulls=[]
        for here,body in self.placed:
            if np.linalg.norm(here[[0,2]]-direct)>far:continue
            delta=(body[:,None,:]-grain).reshape(-1,3)
            planes=ConvexHull(delta).equations
            # A sub-micron lateral allowance survives rounding placements.
            planes[:,3]-=.00063
            hulls.append(planes)
        span=len(hulls)
        basefn=self.wall
        h=-(basefn[:,3]+(basefn[:,:3]@grain.T).min(1))/basefn[:,1]
        f=-basefn[:,[0,2]]/basefn[:,1,None]
        if span:
            ma=max(map(len,hulls))
            plane=np.zeros((span,ma,4))
            plane[:]=[0.,1.,-0.,-9999.]
            for j,x in enumerate(hulls):plane[j,:len(x)]=x
            vx,vy,vz,offset=plane.transpose(2,0,1)
            xinv=-1./np.where(abs(vy)<1e-7,1.,vy)
            pos=vy>1e-7;neg=vy< -1e-7
            flat=~(pos|neg)
            def height(q):
                line=offset+vx*q[0]+vz*q[1]
                level=xinv*line
                ceil=np.where(pos,level,9999.).min(axis=1)
                basev=np.where(neg,level,-9999.).max(axis=1)
                hit=(ceil>=basev)&(~np.any(flat&(line>0.),axis=1))
                return max(np.max(f@q+h),np.max(np.where(hit,ceil,-9999.)))
        else:
            def height(q):return np.max(f@q+h)
        # Release a little to one side if the seed balances on a peak.
        # The centre preference chooses a local hollow without aligning
        # the different tiers along an artificial grid.
        def merit(q):return height(q)+.002*np.sum((q-direct)**2)
        offsets=rng.uniform(-6.,6.,(19,2))
        starts=np.vstack([direct,direct+offsets])
        q=min(starts,key=merit)
        res=minimize(merit,q,method='Nelder-Mead',bounds=[(a-7.,a+7.) for a in direct],
             options=dict(initial_simplex=[q,q+[.8,0.],q+[0.,.83]],xatol=.00053,fatol=.00038,maxiter=71))
        q=res.x
        y=height(q)
        center=V(q[0],y+.005,q[1])
        self.placed.append((center,grain+center))
        at=center*.001-turn.apply(Y*RPEA*scale)
        pose=dict(part('garden-pea',*at,scale=scale,state=base),rotation=turn.as_quat().round(8).tolist())
        self.site.append(pose)
        return y

@lru_cache(None)
def settled(count=97):
    p=Floor()
    rng=np.random.default_rng(615396)
    for i in range(count):p.place(i,rng)
    return [part('slip-bowl')]+p.site

def make(add):
    add('peas-in-celadon','Peas in a celadon bowl','Food','garden peas bowl green celadon food vegetables kitchen harvest',
      'A bowl of shelled peas in two shades of green. All 97 loose pieces share two low-cost seed meshes.',
      settled(),(12,53),summary='Packing calculated against the inner planes of the bowl and the convex hull of every earlier seed.')
