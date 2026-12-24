"""Cloth pattern and contact solver. Keep intermediate folds local to this export."""
from mesh import *
from pathlib import Path
import tempfile,subprocess,ctypes as ct,sys
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter
from time import perf_counter

_scratch = tempfile.TemporaryDirectory(prefix="model-kit-cloth-")
CACHE = Path(_scratch.name)


@lru_cache(maxsize=1)
def solver():
    source = Path(__file__).with_name("drape.cpp")
    name = CACHE / "drape.so"
    flag = "-dynamiclib" if sys.platform == "darwin" else "-shared"
    subprocess.run(["c++", "-std=c++17", "-O3", "-fPIC", flag, source, "-o", name], check=True)
    I=ct.c_int;P=ct.c_void_p;D=ct.c_double
    fn=ct.CDLL(str(name)).relax
    fn.argtypes=[I,P,P,P,P,I,P,I,P,P,I,P,I,I,D,D,P,D,D,D,D,D,P,P,D]
    fn.restype=None
    return fn
class Pattern:
    def __init__(self,ref,p,tri):
        self.ref=np.asarray(ref,dtype=float)
        if self.ref.shape[1]==2:self.ref=np.column_stack([self.ref,np.zeros(len(self.ref))])
        self.p=p
        self.f=tri
        self.v=np.zeros_like(p)
        self.mass=np.ones(len(p))
        self.tethers=np.zeros_like(p)
        self.pull=np.zeros(len(p))
        self.links=[]
    def stitch(self,a,b,d=None,extension=.999,compression=.94):
        i,j=np.broadcast_arrays(a,b)
        i=i.ravel();j=j.ravel()
        if d is None:d=np.linalg.norm(self.ref[i]-self.ref[j],axis=1)
        self.links.append((np.column_stack([i,j]),np.column_stack(np.broadcast_arrays(np.empty(len(i)),np.ravel(d),np.ravel(extension),np.ravel(compression))[1:])))
    def relax(self,frames,colliders=(),*,step=.004,sub=7,drag=.955,gravity=-9.81*Y,
              floor=.0032,depth=.0061,friction=.527,selfgap=.0,skip=.027,maximum=.0028,verbose=False):
        start=perf_counter()
        ij,d=map(np.vstack,zip(*self.links))
        assert self.ref.shape==self.p.shape==self.v.shape==self.tethers.shape
        assert self.p.ndim==2 and self.p.shape[1]==3 and self.f.shape[1]==3
        assert len(ij)==len(d) and ij.max()<len(self.p) and ij.min()>=0 and self.f.max()<len(self.p) and self.f.min()>=0
        assert self.mass.shape==(len(self.p),) and self.pull.shape==(len(self.p),)
        arrays=[]
        def ptr(a,kind='f8'):
            v=np.ascontiguousarray(a,dtype=kind)
            assert np.isfinite(v).all()
            arrays.append(v)
            return v.ctypes.data
        t=np.asarray(colliders).reshape(-1,3,3)
        self.p=np.ascontiguousarray(self.p,dtype='f8')
        self.v=np.ascontiguousarray(self.v,dtype='f8')
        solver()(len(self.p),ptr(self.p),ptr(self.v),ptr(self.ref),ptr(self.mass),
                len(self.f),ptr(self.f,'i4'),len(ij),ptr(ij,'i4'),ptr(d),len(t),ptr(t),
                frames,sub,step,drag,ptr(gravity),floor,depth,friction,selfgap,skip,ptr(self.tethers),ptr(self.pull),maximum)
        assert np.isfinite(self.p).all()
        if verbose:
            ds=np.linalg.norm(self.p[ij[:,0]]-self.p[ij[:,1]],axis=1)
            actual=ds/np.maximum(.0001,d[:,0])-1
            print(len(self.p),'points',frames,'steps',len(t),'obstacles. Stretches%',np.round(np.percentile(actual[d[:,1]>.94],[1,50,99,100])*100,3),
                'residual speed',round(np.linalg.norm(self.v,axis=1).max(),6),'m/s, seconds',round(perf_counter()-start,2),flush=True)
    def pin(self,index,target=None,k=1.):
        if target is None:target=self.p[index]
        if k==1.:
            self.p[index]=target
            self.mass[index]=0.
        else:
            self.pull[index]=k
            self.tethers[index]=target
    def save(self,path):
        np.savez_compressed(path,p=self.p,f=self.f,ref=self.ref)
class Quilt(Pattern):
    def __init__(self,a,b,cols,rows,bend=.08,shear=.337):
        x,y=np.meshgrid(np.linspace(-a/2.,a/2.,cols+1),np.linspace(-b/2.,b/2.,rows+1))
        self.width=a;self.height=b
        self.cols=cols;self.rows=rows
        p=np.column_stack((x.ravel(),np.zeros(x.size),y.ravel()))
        self.uv=np.column_stack((x.ravel()/a+.5,y.ravel()/b+.5))
        h=self.index=np.arange(len(p)).reshape(x.shape)
        q=np.stack([h[:-1,:-1],h[1:,:-1],h[1:,1:],h[:-1,1:]],-1)
        flip=np.indices(q.shape[:2]).sum(axis=0)%2==0
        q[flip]=np.roll(q[flip],1,axis=1)
        super().__init__(p.copy(),p,q[:,:,[0,1,2,0,2,3]].reshape(-1,3))
        for u,v,w,c in [(1,0,.999,.978),(0,1,.999,.978),(1,1,shear,shear),(-1,1,shear,shear),(2,0,bend,bend),(0,2,bend,bend)]:
            i=h[:rows+1-v,max(0,-u):cols+1-max(0,u)]
            j=h[v:,max(0,u):cols+1-max(0,-u)]
            self.stitch(i,j,extension=w,compression=c)
    def normals(self):
        v,u=np.gradient(self.p[self.index],axis=(0,1))
        q=np.cross(v,u)
        return (q/np.maximum(np.linalg.norm(q,axis=2,keepdims=True),1e-9)).reshape(-1,3)
    def smooth(self,sigma):
        q=np.pad(self.p[self.index],((4,4),(4,4),(0,0)),mode='reflect',reflect_type='odd')
        self.p=gaussian_filter(q,(sigma,sigma,0))[4:-4,4:-4].reshape(-1,3)
