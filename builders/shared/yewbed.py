"""Project the close yew mesh into a cutout texture for distant views."""
from winteryew import *
from mesh import TriangleMesh,EmbreeScene,rot
from finish import Pixels
from scipy.ndimage import map_coordinates,distance_transform_edt
from projectors import tolinear,tosRGB
import numpy as np
from PIL import Image

@dataclass
class Camera:
    h:np.ndarray
    up:np.ndarray
    eye:np.ndarray
    focus:np.ndarray
    width:float
    height:float
    def rays(self,x,y):
        p=self.focus+self.width*x[:,None]*self.h+self.height*y[:,None]*self.up
        return p+6.35*self.eye,-self.eye
def lens(az,el,mid,span):
    a=az*pi/180.
    b=el*pi/180.
    y=sin(b)*Y+cos(b)*circle(a)
    x=circle(a+pi*.5)
    z=unit(np.cross(y,x))
    return Camera(x,z,y,V(.0,mid,.0),*span)
class PointPrint:
    """Read through every cut in the sprays, using the same threshold
    as the mask in the asset. Always sample the nearest real surface.
    No lighting or camera-dependent fog baked into the result.
    """
    def __init__(self,m):
        p,n,c,q,f=m.arrays()
        self.xyz=p[f].astype(float)
        self.rgb=c[f][:,:,:3].astype(float)/255.
        self.uv=q[f].astype(float)
        self.normal=n[f].astype(float)
        self.world=EmbreeScene()
        self.keeper=TriangleMesh(self.world,np.ascontiguousarray(self.xyz,'f'))
        tex=np.asarray(m.paint.image().convert('RGBA')).astype(float)
        tex[:,:,:3]=tolinear(tex[:,:,:3])
        tex[:,:,3]/=255.
        self.tex=tex
    def cast(self,origin,d):
        d=np.asarray(d,float)
        a=np.argmax(abs(d))
        axes=np.delete(np.arange(3),a)
        result=np.zeros((len(origin),4))
        n=np.arange(len(origin))
        loc=origin.astype(float)
        depth=np.full(len(loc),99.)
        def det(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
        def proj(p):return p[:,axes]-p[:,a,None]*(d[axes]/d[a])
        for step0 in range(88):
            if not len(n):break
            shot=np.broadcast_to(d,loc.shape)
            k=self.world.run(np.ascontiguousarray(loc,'f'),np.ascontiguousarray(shot,'f'),query='INTERSECT')
            ok=k>=0
            k=k[ok];n=n[ok];loc=loc[ok]
            if not len(k):break
            p,q,r=np.moveaxis(self.xyz[k],1,0)
            f=proj(q-p)
            g=proj(r-p)
            u=proj(loc-p)
            area=det(f,g)
            assert abs(area).min()>1.e-17
            i=det(u,g)/area
            j=det(f,u)/area
            coeff=np.stack((1.-i-j,i,j),1)
            def value(arr):return np.einsum('ij,ijk->ik',coeff,arr[k])
            sample=value(self.uv)[:,::-1].T-.5
            visible=map_coordinates(self.tex[:,:,3],sample,mode='nearest',order=1)>=.5
            hit=n[visible]
            if len(hit):
                addr=sample[:,visible]
                a0=np.stack([map_coordinates(self.tex[:,:,v],addr,mode='nearest',order=1)for v in range(3)],1)
                result[hit,:3]=a0*value(self.rgb)[visible]
                result[hit,3]=1.
            pos=value(self.xyz)
            depth[hit]=np.sum((pos[visible]-origin[hit])*d,1)
            n=n[~visible]
            loc=pos[~visible]+.000021*d
        # At grazing incidence two successive float queries can
        # return the same triangle. Finish those few rays with
        # projected barycentrics at full precision, using the
        # *original* positions and all triangles including cutouts.
        if len(n):
            p,q,r=np.moveaxis(self.xyz,1,0)
            f,g=proj(q-p),proj(r-p)
            area=det(f,g)
            rows=np.flatnonzero(abs(area)>1.e-17)
            for ray in n:
                u=proj(origin[ray]-p)
                i=det(u[rows],g[rows])/area[rows]
                j=det(f[rows],u[rows])/area[rows]
                coef=np.column_stack((1.-i-j,i,j))
                pick=coef.min(1)>=-1.e-9
                if not np.any(pick):continue
                k,coeff=rows[pick],coef[pick]
                uv=value(self.uv)[:,::-1].T-.5
                travel=(value(self.xyz)-origin[ray])@d
                vis=(map_coordinates(self.tex[:,:,3],uv,mode='nearest',order=1)>=.5)&(travel>.0)
                if not np.any(vis):continue
                first=np.argmin(np.where(vis,travel,np.inf))
                at=uv[:,first:first+1]
                col=[map_coordinates(self.tex[:,:,j0],at,mode='nearest',order=1)[0] for j0 in range(3)]
                depth[ray]=travel[first]
                result[ray,:3]=value(self.rgb)[first]*col
                result[ray,3]=1.
        return result,depth
    def sample(self,cam,w,h,ss=1):
        y,x=np.mgrid[:h*ss,:w*ss].reshape(2,-1)+.5
        q,r=cam.rays(x/(w*ss)-.5,.5-y/(h*ss))
        out,depth=self.cast(q,r)
        return out.reshape(h*ss,w*ss,4),depth.reshape(h*ss,w*ss)
    def image(self,cam,w,h,ss=3):
        pic,_=self.sample(cam,w,h,ss)
        ix=pic[:,:,3]==.0
        yi,xi=distance_transform_edt(ix,return_distances=False,return_indices=True)
        pic[:,:,:3]=pic[yi,xi,:3]
        reduced=pic.reshape(h,ss,w,ss,4).mean((1,3))
        return Image.fromarray(np.dstack([tosRGB(reduced[:,:,:3]),255.*reduced[:,:,3]]).round().clip(0,255).astype('u1'))
@lru_cache(None)
def print_model(i=0):return PointPrint(build(i))
