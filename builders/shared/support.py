"""Find first contact under a vertical drop, including edge-on-edge contacts.
Calculations use the model triangles, including local pivots and clear space.
Intended for rigid, stationary objects without overhangs above the placement.
"""
from fit import Model
from mesh import *
from build import part
from shapely import STRtree,linestrings

def surface(slug,x=0,y=0,z=0,yaw=0,scale=1,*,angles=None,t=0):
    spec=part(slug,x,y,z,yaw,scale,angles=angles)
    return geometry(spec,t=t)
def geometry(spec,t=0):
    name=spec['id'][3:]+(':'+spec['state'] if 'state' in spec else '')
    r=Rotation.from_quat(spec.get('rotation',[0,0,0,1])).as_matrix()
    return np.concatenate([p[f]*np.asarray(spec.get('scale',1))@r.T+spec.get('translation',O) for _,p,f in Model(name).geometry(t)])
def edges(p):
    es=np.stack((p.reshape(-1,3),np.roll(p,1,1).reshape(-1,3)),axis=1)
    x=es[:,0,0]-es[:,1,0]
    z=es[:,0,2]-es[:,1,2]
    m=np.abs(x)+np.abs(z)>1e-9
    es[(x>0)|((x==0)&(z>0))]=es[(x>0)|((x==0)&(z>0)),::-1]
    return np.unique(es[m],axis=0)
def edge_hit(a,b):
    e=edges(a)
    f=edges(b)
    if not len(e) or not len(f):return None
    p=STRtree(linestrings(f[:,:,[0,2]]))
    i,j=p.query(linestrings(e[:,:,[0,2]]))
    if not len(i):return None
    v=e[i,1]-e[i,0]
    w=f[j,1]-f[j,0]
    x=f[j,0]-e[i,0]
    cross=lambda u,v:u[:,0]*v[:,2]-u[:,2]*v[:,0]
    den=cross(v,w)
    keep=np.abs(den)>1e-14
    den[~keep]=1
    s=cross(x,w)/den
    t=cross(x,v)/den
    mask=keep&(s>=-1e-8)&(s<=1+1e-8)&(t>=-1e-8)&(t<=1+1e-8)
    if not np.any(mask):return None
    x=(e[i,0]+v*s[:,None])[mask]
    y=(f[j,0]+w*t[:,None])[mask]
    off=x[:,1]-y[:,1]
    k=int(off.argmax())
    return off[k],x[k]
def vertex_hit(top,vs,sg=1):
    """sg>0 targets top of the support. sg<0 targets bottom of the load."""
    plane=top[:,:,1].max()+.014 if sg>0 else top[:,:,1].min()-.014
    h=np.unique(vs.reshape(-1,3),axis=0)
    start=h.copy()
    start[:,1]=plane
    scene=EmbreeScene()
    owner=TriangleMesh(scene,np.ascontiguousarray(top,dtype='f'))
    d=scene.run(np.ascontiguousarray(start,dtype='f'),np.ascontiguousarray(np.tile(-sg*Y,(len(h),1)),dtype='f'),query='DISTANCE')
    ok=d<1e14
    if not ok.any():return None
    delta=(plane-h[ok,1])*sg-d[ok]
    i=int(delta.argmax())
    point=h[ok][i]
    if sg>0:point[1]+=delta[i]
    return float(delta[i]),point
def first(rest,load):
    a,b=rest,load
    # Broad-phase culling by the horizontal footprints only.
    def clip(u,v):
        lo,hi=v.min(axis=(0,1)),v.max(axis=(0,1))
        return u[np.all((u.max(axis=1)[:,[0,2]]>=lo[[0,2]]) & (u.min(axis=1)[:,[0,2]]<=hi[[0,2]]),axis=1)]
    a=clip(a,b)
    if not len(a):return None
    b=clip(b,a)
    if not len(b):return None
    results=[r for r in [vertex_hit(a,b,1),vertex_hit(b,a,-1),edge_hit(a,b)] if r is not None]
    return max(results,key=lambda pair:pair[0]) if results else None

def seat(rest,slug,x,z,yaw=0,scale=1,*,angles=None,state=None,sink=0):
    spec=part(slug,x,0,z,yaw,scale,angles=angles,state=state)
    q=first(rest,geometry(spec))
    if q is None:raise ValueError('No support underneath '+slug)
    spec['translation']=[float(x),round(float(q[0])-sink,7),float(z)]
    return spec
