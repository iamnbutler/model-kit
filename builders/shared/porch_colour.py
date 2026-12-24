"""Bake parcels of a recipe onto the faces of a much lighter mesh.
Read opaque albedo and local occlusion from actual GLBs. The geometry
of the distance substitute has to work in daylight from any direction."""
from fit import Model,path_for
from mesh import X,Y,Z,V,O,unit,rot,TriangleMesh,EmbreeScene,Mesh
from finish import Pixels
from revolving import split
from projectors import tolinear,tosRGB
from scipy.spatial.transform import Rotation
from scipy.ndimage import distance_transform_edt,map_coordinates
from functools import lru_cache
import numpy as np
from PIL import Image
from io import BytesIO

def dot(a,b):return (a*b).sum(-1)
def normal(p):return p/np.maximum(1.e-10,np.linalg.norm(p,axis=-1,keepdims=True))

class Plane:
    def __init__(self,spec,select=None):
        key=spec['id'][3:]+(':'+spec['state'] if 'state'in spec else '')
        src=path_for(key)
        m=Model(key)
        g,b=split(src.read_bytes())
        prim,=g['meshes'][0]['primitives']
        attrs=prim['attributes']
        j=g['materials'][prim['material']]
        self.cut=j.get('alphaMode')=='MASK'
        a=j['pbrMetallicRoughness']
        if 'baseColorTexture'in a:
            t=g['textures'][a['baseColorTexture']['index']]
            v=g['bufferViews'][g['images'][t['source']]['bufferView']]
            i=v.get('byteOffset',0)
            image=np.array(Image.open(BytesIO(b[i:i+v['byteLength']])).convert('RGBA'),dtype='f')
            self.tex=np.dstack([tolinear(image[:,:,:3]),image[:,:,3:]/255.])
            self.repeat=[g['samplers'][t['sampler']].get(k,10497)==10497 for k in ('wrapS','wrapT')]
        else:self.tex=None
        f=m.attrs[prim['indices']].reshape(-1,3)
        def take(name,default):
            if name not in attrs:return np.broadcast_to(default,(len(m.attrs[attrs['POSITION']]),len(default)))
            x=m.attrs[attrs[name]]
            return x.astype(float)/(np.iinfo(x.dtype).max if x.dtype.kind=='u' else 1.)
        q=Rotation.from_quat(spec.get('rotation',[0,0,0,1])).as_matrix()
        size=np.array(spec.get('scale',1.))
        p=take('POSITION',O)*size@q.T+np.asarray(spec.get('translation',O))
        if select is not None:f=f[select(p[f])]
        self.t=p[f]
        self.n=normal(take('NORMAL',Y)/size@q.T)[f]
        self.c=take('COLOR_0',[1.,1.,1.])[f,:3]*a.get('baseColorFactor',[1.]*4)[:3]
        self.u=take('TEXCOORD_0',[.5,.5])[f,:2]
        self.scene=EmbreeScene()
        self.owner=TriangleMesh(self.scene,np.ascontiguousarray(self.t,dtype='f'))
        a,b,c=self.t.transpose(1,0,2)
        self.origin=a
        p,q=b-a,c-a
        n=np.cross(p,q)
        self.norm=n/np.sum(n*n,axis=1)[:,None]
        self.uaxis=np.cross(q,self.norm)
        self.vaxis=np.cross(self.norm,p)
    def cast(self,x,dir,step=.0):
        dirs=np.broadcast_to(dir,x.shape)
        hit=self.scene.run(np.ascontiguousarray(x,dtype='f'),np.ascontiguousarray(dirs,dtype='f'),query='INTERSECT')
        idx=np.flatnonzero(hit>=0)
        f=hit[idx]
        y=x[idx];d=dirs[idx]
        u=y-self.origin[f]
        dist=-dot(u,self.norm[f])/dot(d,self.norm[f])
        q=u+dist[:,None]*d
        a=dot(q,self.uaxis[f]);b=dot(q,self.vaxis[f])
        w=np.c_[1.-a-b,a,b]
        def interp(p):return (p[f]*w[:,:,None]).sum(1)
        c=interp(self.c)
        alpha=np.ones(len(idx))
        if self.tex is not None:
            uv=interp(self.u)
            for k,v in enumerate(self.repeat):
                if v:uv[:,k]%=1.
            coords=(uv*np.array(self.tex.shape[1::-1])-.5)[:,::-1].T
            h=np.stack([map_coordinates(v,coords,order=1,mode='nearest')for v in self.tex.transpose(2,0,1)],1)
            c*=h[:,:3]
            if self.cut:alpha=h[:,3]
        return idx,dist,c,normal(interp(self.n)),alpha

def collect(models,x,n,soften=0.,fill=False):
    # A brown base replaces the subpixel spaces between cane strands.
    # Mirrors and glass are deliberately outside this opaque path.
    v=np.full((len(x),3),0.)
    mask=np.zeros(len(x),bool)
    depth=np.full(len(x),1.e9)
    for m in models:
        i,d,c,r,a=m.cast(x,-n)
        ok=(depth[i]>d)&(d>.0)
        if fill:
            c+=np.array([.113,.076,.043])*(1.-a[:,None])
        else:ok&=a>.5
        if soften:c*=1.-soften+soften*np.minimum(1.06,abs(r@n)+.034)[:,None]
        depth[i[ok]]=d[ok]
        v[i[ok]]=c[ok]
        mask[i[ok]]=True
    return mask,v,depth

def crop(models,p,h,v,n,w,d,aa=3,soften=.0,fill=False):
    j,i=(np.mgrid[:d*aa,:w*aa].reshape(2,-1)+.5)/aa
    x=p+(i/w)[:,None]*h+(j/d)[:,None]*v
    q,m,z=collect(models,x,n,soften,fill)
    f=m.reshape(d,aa,w,aa,3).sum((1,3))
    r=q.reshape(d,aa,w,aa).sum((1,3))
    ok=r>0
    assert ok.any()
    a,b=distance_transform_edt(~ok,return_distances=False,return_indices=True)
    c=(f/np.maximum(r[...,None],1.))[a,b]
    return c,r/(aa*aa)
def display(c):return np.rint(tosRGB(c)).astype('u1')
