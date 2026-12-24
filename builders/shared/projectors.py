"""Bake front trim on a simpler hull. Sample the authored positions, normals,
linear vertex AO, base colour and emission separately. Keep the paint unlit
apart from local relief and the source contact shadows. No outside images.
"""
from mesh import *
from colors import *
from finish import Pixels
from scipy.ndimage import map_coordinates

def tolinear(c):
    c=np.clip(c/255,0,1)
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def tosRGB(t):
    t=np.clip(t,0,1)
    return np.clip(np.where(t<=.0031308,12.92*t,1.055*t**(1/2.4)-.055)*255,0,255)
def sample(im,uv):
    tex=tolinear(np.array(im.convert('RGB'),dtype=float))
    loc=(uv*im.size-.5)[:,::-1].T
    return np.column_stack([map_coordinates(tex[:,:,i],loc,order=1,mode='nearest') for i in range(3)])
def image(c,width,height,q):
    # Resolve samples in linear light, then quantize a small sRGB texture.
    out=tosRGB(c.reshape(height,q,width,q,3).mean(axis=(1,3)))
    return Image.fromarray(np.rint(out).astype('uint8')).quantize(160,dither=Image.Dither.NONE)
def project(m,bounds,res=(128,128),fill='563c31',q=2,relief=.175):
    x0,y0,x1,y1=bounds
    w,h=res
    p,n,c,uv,f=m.arrays()
    n=n.astype(float)
    v,u=np.mgrid[0:h*q,0:w*q].reshape(2,-1)+.5
    a=x0+u*(x1-x0)/(w*q)
    b=y1-v*(y1-y0)/(h*q)
    orig=np.ascontiguousarray(np.column_stack((a,b,np.full_like(a,p[:,2].max()+.1))),dtype='f')
    ray=np.tile(np.array([[0.,0.,-1.]],dtype='f'),(len(orig),1))
    scene=EmbreeScene()
    owner=TriangleMesh(scene,np.ascontiguousarray(p[f],dtype='f'))
    hits=scene.run(orig,ray,query='INTERSECT')
    use=hits>=0
    color=np.tile(tolinear(rgb(fill)),(len(use),1))
    light=np.zeros_like(color)
    if use.any():
        ii=f[hits[use]]
        t=p[ii].astype(float)
        point=orig[use,:2].astype(float)
        o=t[:,0,:2];e=t[:,1,:2]-o;g=t[:,2,:2]-o;l=point-o
        cross=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
        area=cross(e,g)
        assert np.min(np.abs(area))>1e-15
        i=cross(l,g)/area;j=cross(e,l)/area
        weight=np.column_stack((1-i-j,i,j))[:,:,None]
        interpolate=lambda val:(val[ii]*weight).sum(1)
        col=interpolate(c[:,:3].astype(float))/255
        if m.paint:
            im=m.paint.image()
            st=interpolate(uv)/im.size
            col*=sample(im,st)
            if getattr(m.paint,'light',None):light[use]=sample(m.paint.light.image(),st)
        normal=interpolate(n)
        # This detail will live on a flat face with no corresponding relief.
        # Bake only a restrained edge response and short-range occlusion.
        k=normal@unit(V(-.47,.73,.54))
        col*=np.clip(1+relief*(k-.5),.5,1.12)[:,None]
        if relief:
            start=(t*weight).sum(1)+normal*.0009
            occl=np.zeros(len(start))
            for dx,dy in [(.3,.95),(-.45,.91),(.83,.36),(-.83,.36)]:
                rays=np.tile(unit(V(dx,dy,.497)).astype('f'),(len(start),1))
                distance=scene.run(np.ascontiguousarray(start,dtype='f'),rays,query='DISTANCE')
                occl+=np.clip(1-distance/.185,0,1)
            col*=np.maximum(.53,1-occl*.147)[:,None]
        color[use]=col
    out=Pixels(image(color,w,h,q))
    if np.max(light)>.003:out.light=Pixels(image(light,w,h,q))
    return out

def panel(m,bounds,res=(128,128),fill='563c31',z=0,q=2):
    """Opaque single-sided panel with the same mounting coordinates as its source."""
    x0,y0,x1,y1=bounds
    p=project(m,bounds,res,fill,q=q)
    out=Mesh(paint=p,rough=m.rough,glow=m.glow if hasattr(p,'light') else None)
    out.plane(V((x1+x0)/2,(y1+y0)/2,z),x1-x0,y1-y0,'ffffff',uv=uvbox(0,0,*res))
    return out
def rebate(m,bounds,depths,res=(128,128),fill='563c31'):
    """A depth profile in x-z coordinates, with a single shared projection."""
    x0,y0,x1,y1=bounds
    p=project(m,bounds,res,fill)
    out=Mesh(paint=p,rough=m.rough,glow=m.glow if hasattr(p,'light') else None)
    for (a,z),(b,w) in zip(depths,depths[1:]):
        tx=lambda x:res[0]*(x-x0)/(x1-x0)
        out.face([(a,y0,z),(b,y0,w),(b,y1,w),(a,y1,z)],'ffffff',
            uv=uvbox(tx(a),0,tx(b)-tx(a),res[1]))
    return out
