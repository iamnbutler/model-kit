"""Constrain a reduced pattern to one side of a set of supports.
Test the actual triangle edges, then refine just the offending folds.
Whole 2-D patterns are kept. No deletion of buried vertices or seams.
"""
from mesh import *
from tailoring import *
from clothcheck import check
import shapely
def rays(a,b,eps=1.5e-6):
    sc=EmbreeScene()
    mesh=TriangleMesh(sc,np.ascontiguousarray(b,dtype='f'))
    start=a.reshape(-1,3)
    d=np.roll(a,1,1).reshape(-1,3)-start
    length=np.linalg.norm(d,axis=1)
    d/=np.maximum(1.e-10,length[:,None])
    p=np.ascontiguousarray(start+eps*d,dtype='f')
    q=np.ascontiguousarray(d,dtype='f')
    ds=sc.run(p,q,query='DISTANCE')
    use=(ds>0)&(ds<length-2*eps)
    i=np.flatnonzero(use)
    j=sc.run(p,q,query='INTERSECT')[use]
    return i//3,j,start[i]+(ds[i]+eps)[:,None]*d[i]
def crossed(p,q):
    if not len(q):return np.empty((0,),int)
    i,_,_=rays(p,q)
    _,j,_=rays(q,p)
    return np.unique(np.r_[i,j])
def checkarea(a,f,full=False):
    p=a.ref[f]
    area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()*.5
    assert abs(area-a.border.area)<1.e-9,(area,a.border.area)
    i=np.sort(np.vstack([f[:,[j-1,j]] for j in range(3)]),axis=1)
    e,c=np.unique(i,axis=0,return_counts=True)
    assert c.max()==2 and np.all(a.hem[e[c==1]])
    if full:
        import trimesh
        h=trimesh.Trimesh(a.p,f)
        assert h.is_winding_consistent and h.euler_number==1
def dots(norm,p):
    return np.einsum('ij,ij->i',norm,p)
def inspect(a,f,obstacles,threshold=-.004):
    p=a.p[f]
    selfhit=np.array([(i,j) for i,j,_ in check(p,eps=.0000012)],int)
    near=crossed(p,obstacles)
    n=a.normals()
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    cross/=np.linalg.norm(cross,axis=1,keepdims=True)
    h=np.sum(cross[:,None]*n[f],axis=2)
    folds=np.where(h.mean(1)<threshold)[0]
    return selfhit.ravel(),near,folds
def refine(a,f,obstacles=(),steps=12,verbose=False,threshold=.16):
    grid=a.ref[:,[0,2]]
    tree=cKDTree(grid)
    for k in range(steps+1):
        bad=inspect(a,f,obstacles,threshold)
        if verbose:print(k,len(f),'self-contact, collision faces, flips',*[len(b) for b in bad])
        ids=np.unique(np.concatenate(bad)).astype(int)
        if not len(ids) or k==steps:break
        # For each bad triangle find the point most poorly represented by
        # the linear interpolation. Include the half-lines at the boundary.
        active=np.zeros(len(grid),bool)
        active[f]=True
        extra=np.zeros(len(grid),bool)
        for i in ids:
            tri=grid[f[i]]
            o=tri.mean(0)
            samples=np.asarray(tree.query_ball_point(o,np.max(np.linalg.norm(tri-o,axis=1))+1e-9))
            samples=samples[a.mask[samples]&~active[samples]]
            if not len(samples):continue
            b=(grid[samples]-tri[0])@np.linalg.inv(tri[1:]-tri[0])
            b=np.c_[1-b.sum(1),b]
            yes=b.min(1)>-1e-7
            if not yes.any():continue
            samples=samples[yes];b=b[yes]
            e=np.linalg.norm(a.p[samples]-b@a.p[f[i]],axis=1)
            extra[samples[np.argmax(e)]]=True
        if not extra.any():
            # No samples inside the bad triangle. Protect its neighbours.
            m=np.zeros(len(grid),bool);m[f[ids]]=True
            extra=binary_dilation(m[a.index],iterations=1).ravel()&a.mask&~active
            if not extra.any():break
        f=a.fit(1,np.flatnonzero(active|extra))
    checkarea(a,f)
    return f,bad
