"""Compact the analytic linkage into a few glTF position and normal targets.
The performance mesh is identical to the spread pose when no clip is playing.
Evaluate all joints together. No custom shader, bone palette or runtime springs.
"""
from reeds import *
from revolving import split,join,accessor
from scipy.linalg import eigh
class Turn:
    def __init__(self,m):
        self.m=m
        p,n,self.groups,self.index=m.followers()
        self.p=p.astype(float)
        self.n=n.astype(float)
        self.angles=np.r_[radial(np.arange(N+1),1.),radial(0,1.),guard(1.),0.]
    def pose(self,t):
        u=radial(np.arange(N+1),t)
        d=(self.angles-np.r_[u,u[0],guard(t),0.])[self.groups]
        c,s=np.cos(d),np.sin(d)
        def rotate(v):
            x,y,z=v.T
            return np.column_stack((x*c-y*s,x*s+y*c,z))
        p=rotate(self.p)
        n=rotate(self.n)
        _,x,_,v=facets(t)
        p[self.index]=x
        n[self.index]=v[:,None,:]
        return p,n

def training(rig,ts=None):
    if ts is None:ts=np.unique(np.r_[np.linspace(0,1,164),LEAD,np.linspace(LEAD,LEAD+.109,51),np.linspace(.982,1,12)])
    return np.array([rig.pose(t) for t in ts])

def vectors(rig,data,keep=None,weight=.004):
    # Weight a normal change of 0.001 like a positional shift of 4 µm.
    q=data-np.stack((rig.p,rig.n))
    if keep is not None:q=q[:,:,keep]
    q[:,1]*=weight
    return q.reshape(len(data),-1)
def basis(q,k):
    g=q@q.T
    val,u=eigh(g,subset_by_index=(len(q)-k,len(q)-1))
    u=u[:,::-1]
    return u,u.T@q,val[::-1]**.5
# The hand slows as the slip stop catches. Fanning itself (a motion at
# the wrist) belongs to the parent object. This clip folds only at the pin.
BRAKE=.124
SHUT=.257
SPREAD=.914
IN=.44
REST=IN+SHUT
OUT=REST+.449
FULL=OUT+SPREAD
LENGTH=FULL+.68
def move(t):
    # Protect both compressed ends, where the greatest change in the
    # inclination of the fabric occurs, with a cosine blend.
    u=np.clip(t/BRAKE,0.,1.)
    v=np.clip((t-BRAKE)/(1.-BRAKE),0.,1.)
    return LEAD*.5*(1-np.cos(pi*u))+(1-LEAD)*.5*(1-np.cos(pi*v))
def phase(sec):
    return np.clip(np.maximum(1-(sec-IN)/SHUT,(sec-OUT)/SPREAD),0,1)
def linkage(rig,n=8,w=.000645):
    ts=np.r_[np.linspace(0,LEAD,39,endpoint=False),np.linspace(LEAD,1.,196),
             LEAD+np.linspace(.0001,.101,51), np.linspace(.94,.99996,15)]
    q=vectors(rig,training(rig,ts),weight=w)
    # At rest use exact source vertices, including the last-bit rounding
    # in the glTF, so that the start and end join the static open mesh.
    q-=q[np.where(ts==1)[0][0]]
    _,basis_rows,s=basis(q,n)
    s2=s*s
    frames=np.unique(np.r_[np.linspace(0,BRAKE,68,endpoint=False),
                            np.linspace(BRAKE,1,443)])
    weights=[]
    for f in np.array_split(frames,12):
        h=vectors(rig,training(rig,move(f)),weight=w)
        weights.append((h@basis_rows.T)/s2)
    z=np.concatenate(weights)
    z-=z[-1]
    z[-1]=0.
    # Put the varying coefficients into the positive orthant, then into
    # [0,1]. This preserves a single mesh and works in clamping runtimes.
    if z[0,0]<0:
        basis_rows[0]*=-1.
        z[:,0]*=-1.
    assert z[:-1,0].min()>0
    for j in range(1,n):
        k=(z[:-1,j]/z[:-1,0]).min()-.000001
        basis_rows[0]+=basis_rows[j]*k
        z[:,j]-=z[:,0]*k
    scale=z.max(0)
    z/=scale
    assert z.min()>=0
    basis_rows*=scale[:,None]
    v=basis_rows.reshape(n,2,-1,3)
    v[:,1]/=w
    # Pin vertices and any exactly constant components need no deltas.
    v[np.abs(v)<1e-10]=0.
    return frames,z,v

def duration(frames,weights):
    t=np.r_[0.,IN+(1-frames[::-1])*SHUT,OUT+frames*SPREAD,LENGTH]
    v=np.vstack([weights[-1],weights[::-1],weights,weights[-1]])
    return t,v

class Spread(Fan):
    def __init__(self,design=russet):
        super().__init__(1.,design)
    def glb(self,name):
        g,b=split(super().glb(name))
        rig=Turn(self)
        mesh=g['meshes'][0]
        assert len(g['nodes'])==len(g['meshes'])==1
        dest=mesh['primitives'][0]
        frames,u,s=linkage(rig)
        k=len(s)
        mesh['weights']=[0.]*k
        targets=dest['targets']=[]
        for p,n in s:
            q=p.astype('<f')
            idx=accessor(g,b,q,'VEC3',min=q.min(0).tolist(),max=q.max(0).tolist())
            norm=accessor(g,b,n,'VEC3')
            targets.append(dict(POSITION=idx,NORMAL=norm))
        for a in targets:
            for key in a.values():
                g['bufferViews'][g['accessors'][key]['bufferView']]['target']=34962
        sec,v=duration(frames,u)
        t=accessor(g,b,sec,'SCALAR',min=[0.],max=[float(np.float32(sec[-1]))])
        a=accessor(g,b,v.reshape(-1),'SCALAR')
        g['animations']=[dict(name='Snap shut and spread',channels=[
            dict(sampler=0,target=dict(node=0,path='weights'))],samplers=[
            dict(input=t,output=a,interpolation='LINEAR')])]
        return join(g,b)
