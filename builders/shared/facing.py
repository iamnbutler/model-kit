"""A large-scale printed pattern and a seamless second UV at yarn scale.
One mesh and material. A seam in the print has no discontinuity in the nap.
"""
from flax import linen,cloth,quantise
from pavers import Ground,ramp,Pixels
from revolving import split,join,accessor
from mesh import *

def smoothing(a,f,density=.64):
    p=a.p[f]
    q=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    q=q/np.maximum(1.e-15,np.linalg.norm(q,axis=1,keepdims=True))
    angle=np.zeros_like(a.p)
    for i in range(3):
        u=p[:,i-1]-p[:,i];v=p[:,(i+1)%3]-p[:,i]
        x=np.arctan2(np.linalg.norm(np.cross(u,v),axis=1),(u*v).sum(axis=1))
        np.add.at(angle,f[:,i],x[:,None]*q)
    angle/=np.maximum(1e-9,np.linalg.norm(angle,axis=1,keepdims=True))
    out=density*a.normals()+(1.-density)*angle
    out/=np.maximum(1e-9,np.linalg.norm(out,axis=1,keepdims=True))
    return out,q
def finish(m,a,f,uv,colour,density=.64):
    n,d=smoothing(a,f,density)
    # A single smooth normal must stay on the visible side of all
    # incident faces. Project in small steps onto their hemispheres,
    # splitting only if a fold doubles all the way back on itself.
    for j in range(9):
        alpha=np.maximum(.172-np.sum(n[f]*d[:,None],axis=2),0)
        keep=alpha>.00001
        if not keep.any():break
        rows,cols=np.where(keep)
        np.add.at(n,f[rows,cols],d[rows]*alpha[rows,cols,None]*.627)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-11)
    for face,no in zip(f,d):
        # Close corners are split where a shared shading normal could
        # reach across from the opposite fold of the actual geometry.
        v=n[face].copy()
        v+=np.maximum(.014-v@no,0)[:,None]*no
        m.face(a.p[face],colour[face],uv=uv[face],norm=v)
    return m

class Fabric(Ground):
    def __init__(self,atlas,pitch,level=0,scale=1.,*,rough=.86,ao=.052):
        self.pitch=pitch
        self.scale=scale
        self.level=level
        norm=None if level else linen()[1]
        super().__init__(paint=Pixels(atlas),normal=norm,repeat=True,both=True,rough=rough,relief=.72,ao=ao if not level else .021)
    def glb(self,name):
        raw=super().glb(name)
        if self.level:return raw
        g,b=split(raw)
        prim=g['meshes'][0]['primitives'][0]
        uv=prim['attributes']['TEXCOORD_0']
        ac=g['accessors'][uv]
        bv=g['bufferViews'][ac['bufferView']]
        coords=np.frombuffer(b,dtype='<f',count=ac['count']*2,offset=bv['byteOffset']).reshape(-1,2).astype(float)
        scale=np.array(self.paint.image().size)*self.pitch/(.146*self.scale)
        idx=accessor(g,b,coords*scale,'VEC2')
        g['bufferViews'][g['accessors'][idx]['bufferView']]['target']=34962
        prim['attributes']['TEXCOORD_1']=idx
        g['materials'][0]['normalTexture']['texCoord']=1
        return join(g,b)

class Layout:
    def __init__(self,uv,pitch=.0026,pad=11):
        self.lo=uv.min(0)-pitch*pad
        self.pitch=pitch
        w,h=np.ceil((uv.max(0)-self.lo)/pitch+pad).astype(int)
        self.size=(int(w),int(h))
        self.uv=(uv-self.lo)/pitch
        y,x=np.mgrid[:h,:w].astype(float)+.5
        self.x=x*pitch+self.lo[0]
        self.y=y*pitch+self.lo[1]
    def distances(self,outline):
        # Signed distance to a bundle of seam segments in the cutting
        # pattern. A slight bleed beyond the hem avoids bright fringes.
        points=np.array(outline.exterior.coords)
        d=np.full_like(self.x,np.inf)
        running=np.zeros_like(d)
        start=0.
        for a,b in zip(points,points[1:]):
            x,y=self.x-a[0],self.y-a[1]
            length=np.linalg.norm(b-a)
            u=(b-a)/length
            h=np.clip(x*u[0]+y*u[1],0.,length)
            gap=np.hypot(x-u[0]*h,y-u[1]*h)
            ok=gap<d
            d[ok]=gap[ok]
            running[ok]=start+h[ok]
            start+=length
        return d,running
    def seam(self,outline,limit=.016):
        d,h=self.distances(outline)
        def stitch(r,k):return np.exp(-((d-r)/k)**2)
        t=1.-ramp(d,limit-.002,limit)
        k=1.-.097*t-.067*stitch(limit,.0018)+.043*stitch(limit+.003,.0021)
        k+=np.cos(tau*h/.0072)*stitch(limit-.003,.00187)*.102
        k-=.28*stitch(limit-.0017,.00141)*ramp(np.sin(tau*h/.0072),.469,.85)
        k+=.07*stitch(.003,.0021)
        return k
def random_field(shape,seed,octaves):
    from scipy.ndimage import gaussian_filter
    r=np.random.default_rng(seed).normal(size=shape)
    broad=np.zeros_like(r)
    for amplitude,w in octaves:
        x=gaussian_filter(r,w)
        broad+=x*(amplitude/x.std())
    return broad
def rumple(x,y,rough=1.,seed=3301):
    # Warp and weft are produced in the repeating normal instead of
    # spending unique texture samples on every laid thread.
    field=random_field(x.shape,seed,[(.012,(.37,2.12)),(.013,(2.17,.612)),(.024,4.5),(.026,21)])
    return np.clip(1.+rough*field,.819,1.205)

def bake(level,sheet,dye,tones=27):
    if level:
        atlas=quantise(dye)
        s=tuple(v//3 for v in sheet.size)
        p=atlas.convert('RGB').resize(s,Image.Resampling.LANCZOS)
        return p.quantize(52,dither=Image.Dither.NONE),np.array(s)/sheet.size
    p=Image.fromarray(dye.round().clip(0,255).astype('uint8'))
    p=p.quantize(tones,dither=Image.Dither.NONE)
    return p,np.ones(2)
