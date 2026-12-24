"""Orthographic impostor sheet. The reflected light remains dynamic.
Preserve tangent normals, albedo, alpha coverage and a little vertex AO.
Only use at distance, in a limited view cone, for small repeated objects.
"""
from finish import *
from projectors import tolinear,tosRGB
from scipy.ndimage import map_coordinates,distance_transform_edt


def bake(m,bounds,cell=(64,80),pad=5,ss=2):
    w,h=cell
    x0,y0,x1,y1=bounds
    grid=ss*pad
    v,u=(np.mgrid[0:h*ss,0:w*ss]+.5).reshape(2,-1)
    x=(u-grid)*(x1-x0)/((w-2*pad)*ss)+x0
    y=y1-(v-grid)*(y1-y0)/((h-2*pad)*ss)
    p,n,c,uv,f=m.arrays()
    source=np.ascontiguousarray(np.stack([x,y,np.full_like(x,p[:,2].max()+.5)],1),'f')
    rays=np.tile(V(0,0,-1).astype('f'),(len(x),1))
    scene=EmbreeScene()
    owner=TriangleMesh(scene,np.ascontiguousarray(p[f],dtype='f'))
    ids=scene.run(source,rays,query='INTERSECT')
    hit=ids>=0
    j=f[ids[hit]]
    a,b,d=np.moveaxis(p[j,:2].astype(float),1,0)
    r=source[hit,:2]-a
    t=b-a
    s=d-a
    def cross(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    i1=cross(r,s)/cross(t,s)
    i2=cross(t,r)/cross(t,s)
    wt=np.array([1-i1-i2,i1,i2]).T
    def sample(q):return (q[j]*wt[:,:,None]).sum(1)
    alb=sample(c[:,:3])/255.
    norm=sample(n)
    if m.paint:
        base=tolinear(np.asarray(m.paint.image().convert('RGB'),float))
        loc=(sample(uv)-.5)[:,::-1].T
        mode='grid-wrap' if getattr(m,'repeat',False) else 'nearest'
        for k in range(3):alb[:,k]*=map_coordinates(base[:,:,k],loc,order=1,mode=mode)
    # Fill the gutter with edge normals and albedo. Keep coverage at original
    # resolution, so bilinear filtering cannot tint a pot with empty pixels.
    mask=hit.reshape(h*ss,w*ss)
    ox,oy=distance_transform_edt(~mask,return_distances=False,return_indices=True)
    def reduce(z):
        ext=np.zeros((h*ss,w*ss,z.shape[-1]))
        ext[mask]=z
        return ext[ox,oy].reshape(h,ss,w,ss,z.shape[-1]).mean((1,3))
    N=reduce(norm)
    N[:,:,2]=np.maximum(.03,N[:,:,2])
    N/=np.linalg.norm(N,axis=2,keepdims=True)
    A=mask.reshape(h,ss,w,ss).mean((1,3))
    def img(a):return Image.fromarray(np.clip(np.rint(a),0,255).astype('uint8'))
    return img(np.dstack([tosRGB(reduce(alb)),255*A])),img((N+1)*127.5)

class Cards:
    def __init__(self,columns,rows,cell=(64,80),pad=5):
        self.base=Image.new('RGBA',(columns*cell[0],rows*cell[1]),(0,0,0,0))
        self.N=Image.new('RGB',self.base.size,(127,127,255))
        self.cell=cell
        self.slots={}
        self.pad=pad
        self.columns=columns
    def record(self,key,m,bounds,ss=3):
        assert key not in self.slots
        idx=len(self.slots)
        w,h=self.cell
        x=idx%self.columns*w
        y=idx//self.columns*h
        assert y+h<=self.base.height
        albedo,norm=bake(m,bounds,self.cell,self.pad,ss)
        self.base.paste(albedo,(x,y))
        self.N.paste(norm,(x,y))
        self.slots[key]=(bounds,uvbox(x+self.pad,y+self.pad,w-2*self.pad,h-2*self.pad))
    def mesh(self,rough=.82,both=False):
        base=self.base.quantize(220,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
        assert base.convert('RGBA').getextrema()[-1][0]<20
        return Surface(paint=Pixels(base),normal=self.N.quantize(192,dither=Image.Dither.NONE),rough=rough,cut=True,both=both,repeat=False)
    def put(self,m,key,point=O,scale=1.,axis=Z,tint='ffffff'):
        (a,b,c,d),uv=self.slots[key]
        B=basis(axis,X if abs(X@axis)<.99 else Z)
        at=point+scale*B@V((a+c)/2,(b+d)/2,0)
        m.plane(at,(c-a)*scale,(d-b)*scale,tint,normal=axis,right=B[:,0],uv=uv)
