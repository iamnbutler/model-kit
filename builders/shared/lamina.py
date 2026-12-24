"""Trace only the visible sides of foliage, including through the gaps
in front leaves. The inverse UV gradient estimates mip coverage in a game.
Useful for both low-detail bakes and measured silhouettes of actual GLBs.
"""
from fit import Model,path_for
from mesh import *
from scipy.ndimage import map_coordinates
from revolving import split
from projectors import tolinear,tosRGB

def tex(a,d,level):
    # Measure isotropic sampling with mip filtering and clamp-to-edge.
    # At grazing angles this is conservative for anisotropic sampling.
    def read(img,uv):
        x=uv[:,0] * img.shape[1]-.5
        y=uv[:,1] * img.shape[0]-.5
        return np.stack([map_coordinates(k,[y,x],order=1,mode='nearest') for k in np.moveaxis(img,2,0)],axis=1)
    return read(a,d)
class Layers:
    def __init__(self,p,n,c,uv,f,data):
        self.tri=p[f].astype(float)
        self.norm=n[f].astype(float)
        self.uv=uv[f].astype(float)
        self.colour=c[f,:3].astype(float)/255.
        self.scene=EmbreeScene()
        self.owner=TriangleMesh(self.scene,np.ascontiguousarray(self.tri,dtype='f'))
        self.mips=[]
        im=data.convert('RGBA')
        self.image=im
        while im.width>=1 and im.height>=1:
            x=np.array(im,float)
            self.mips.append(np.dstack([tolinear(x[:,:,:3]),x[:,:,3]/255.]))
            if im.width<2 or im.height<2:break
            im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
        self.box=np.array([self.tri.min((0,1)),self.tri.max((0,1))])
    @classmethod
    def load(cls,key):
        m=Model(key)
        g,b=split(path_for(key).read_bytes())
        prim=g['meshes'][0]['primitives'][0]
        a=prim['attributes'];mat=g['materials'][0]
        assert mat.get('alphaMode')=='MASK'
        src=g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
        v=g['bufferViews'][g['images'][src]['bufferView']]
        j=v.get('byteOffset',0)
        im=Image.open(BytesIO(b[j:j+v['byteLength']]))
        return cls(*[m.attrs[a[k]] for k in ['POSITION','NORMAL','COLOR_0','TEXCOORD_0']],
            m.attrs[prim['indices']].reshape(-1,3),im)
    @classmethod
    def raw(cls,m):
        p,n,c,uv,f=m.arrays()
        im=m.paint.image()
        return cls(p,n,c,uv/im.size,f,im)
    def trace(self,orig,rot=np.eye(3),step=0.,shading=False,strip=0):
        # All rays parallel. Intersections in order, discarding cutouts.
        t=self.tri@rot
        uv=self.uv
        def cross(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
        a,b,c=np.moveaxis(t[:,:,:2],1,0)
        b=b-a;c=c-a
        denom=cross(b,c)
        denom[abs(denom)<1e-16]=1e-16
        du,dv=[(uv[:,i]-uv[:,0])*self.image.size for i in (1,2)]
        ux=(du*c[:,1:2]-dv*b[:,1:2])/denom[:,None]
        uy=(dv*b[:,:1]-du*c[:,:1])/denom[:,None]
        rho=np.maximum(np.linalg.norm(ux,axis=1),np.linalg.norm(uy,axis=1))*step
        level=np.clip(np.log2(np.maximum(1,rho)),0.,len(self.mips)-1.001) if step else np.zeros(len(t))
        if strip:level[uv[:,:,0].max(1)*self.image.width<strip]=0
        # Cast again only from those pixels whose nearest triangle did
        # not survive the alpha test, avoiding transparent depth writes.
        count=len(orig);out=np.full(count,-1,int)
        depth=np.full(count,-999.)
        shade=np.zeros((count,3));normal=np.zeros_like(shade)
        z=-rot[:,2]
        active=np.arange(count)
        src=np.array(orig,dtype='f')
        loc=orig@rot
        for k in range(72):
            if not len(active):break
            x=np.ascontiguousarray(src[active])
            ray=np.ascontiguousarray(np.broadcast_to(z,x.shape),dtype='f')
            ids=self.scene.run(x,ray,query='INTERSECT')
            yes=ids>=0
            if not yes.any():break
            ii=active[yes]
            j=ids[yes]
            rel=loc[ii,:2]-a[j]
            u=cross(rel,c[j])/denom[j]
            v=cross(b[j],rel)/denom[j]
            wt=np.column_stack((1.-u-v,u,v))
            q=(wt[:,:,None]*uv[j]).sum(1)
            base=np.floor(level[j]).astype(int)
            blend=(level[j]-base)[:,None]
            colors=np.zeros((len(j),4))
            for m in np.unique(base):
                mask=base==m
                colors[mask]=tex(self.mips[m],q[mask],0)
                if step:
                    colors[mask]+=blend[mask]*(tex(self.mips[m+1],q[mask],0)-colors[mask])
            on=colors[:,3]>=.5
            h=j[on];id=ii[on]
            out[id]=h
            d=(wt*t[j,:,2]).sum(1)
            depth[id]=d[on]
            if shading:
                normal[id]=np.sum(self.norm[h]*wt[on,:,None],axis=1)
                shade[id]=colors[on,:3]*np.sum(self.colour[h]*wt[on,:,None],axis=1)
            active=ii[~on]
            adv=loc[active,2]-d[~on]+.000008
            src[active]=orig[active]+z*adv[:,None]
        if shading:return out,shade,normal,depth
        return out>=0
    def snap(self,center,r,w,h,pitch,step=0,shading=False):
        y,x=np.mgrid[:h,:w].reshape(2,-1)+.5
        origin=center+r[:,2]*2.+pitch*np.c_[x-w*.5,h*.5-y]@r[:,:2].T
        return self.trace(origin,r,step,shading)
