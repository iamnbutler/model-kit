"""Find non-local crossings within sewn sheets. Triangles meeting at
their corners and shared edges are excluded (unwelded seams included)."""
from mesh import np, EmbreeScene, TriangleMesh

def check(mesh,eps=.000012):
    t=np.ascontiguousarray(mesh,dtype='f')
    tri=t.astype(float)
    scene=EmbreeScene()
    owner=TriangleMesh(scene,t)
    v=tri.reshape((-1,3))
    rays=np.roll(tri,1,1).reshape(-1,3)-v
    length=np.linalg.norm(rays,axis=1)
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    norm/=np.linalg.norm(norm,axis=1)[:,None]
    rays/=length[:,None]
    o=v+rays*eps+np.repeat(norm,3,0)*eps*.03
    d=scene.run(np.ascontiguousarray(o,dtype='f'),np.ascontiguousarray(rays,dtype='f'),query='DISTANCE')
    ind=scene.run(np.ascontiguousarray(o,dtype='f'),np.ascontiguousarray(rays,dtype='f'),query='INTERSECT')
    ok=(d>eps)&(d<length-2*eps)&(ind!=np.arange(len(d))//3)
    idx=np.where(ok)[0]
    overlaps=[]
    for i in idx:
        j=ind[i]
        if j<0 or np.any(np.linalg.norm(tri[i//3][:,None,:]-tri[j],axis=2)<eps):continue
        if np.abs(rays[i]@norm[j])<.00045:continue
        overlaps.append((i//3,int(j),v[i]+rays[i]*(d[i]+eps)))
    return overlaps
