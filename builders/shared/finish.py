"""Add tangent-space relief and a roughness sheet to static Model Kit geometry.
The same image sets can be reused across modules with different UV scales.
"""
from mesh import *
from scipy.ndimage import gaussian_filter

def tangent_vectors(p,n,uv,indices):
    """Tangent basis on indexed geometry, incl. a fallback for flat colour patches."""
    a,b,c=indices.astype(int).T
    u=uv[b]-uv[a];v=uv[c]-uv[a]
    d=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    reciprocal=np.divide(1,d,out=np.zeros_like(d),where=np.abs(d)>1e-10)[:,None]
    su=((p[b]-p[a])*v[:,1:2]-(p[c]-p[a])*u[:,1:2])*reciprocal
    sv=((p[c]-p[a])*u[:,:1]-(p[b]-p[a])*v[:,:1])*reciprocal
    U=np.zeros_like(p)
    V=np.zeros_like(p)
    for k in [a,b,c]:
        np.add.at(U,k,su)
        np.add.at(V,k,sv)
    t=U-(U*n).sum(axis=1,keepdims=True)*n
    bad=np.linalg.norm(t,axis=1)<1e-7
    if np.any(bad):t[bad]=np.cross(n[bad],np.where(abs(n[bad,:1])<.91,X,Y))
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    w=np.where((np.cross(n,t)*V).sum(axis=1)<0,-1,1)
    return np.column_stack((t,w)).astype('<f')

def normals(height,pixel=.004,sigma=.6,wrap=True):
    z=gaussian_filter(np.array(height,float),sigma,mode='wrap' if wrap else 'nearest')
    if wrap:d=[(np.roll(z,1,i)-np.roll(z,-1,i))/(2*pixel) for i in (1,0)]
    else:d=[-q for q in np.gradient(z,pixel)[::-1]]
    n=np.dstack([*d,np.ones_like(z)])
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    return Image.fromarray(np.rint(127.5*(n+1)).clip(0,255).astype('uint8')).quantize(192,dither=Image.Dither.NONE)

def matte(rough,ao=None,metal=0):
    a=np.asarray(rough)
    im=np.stack(np.broadcast_arrays(1 if ao is None else ao,a,metal),axis=2)
    return Image.fromarray(np.rint(im*255).clip(0,255).astype('uint8')).quantize(128,dither=Image.Dither.NONE)

class Surface(Mesh):
    def __init__(self,*,normal=None,orm=None,repeat=True,relief=1,occlusion=False,**kw):
        self.normal=normal
        self.orm=orm
        self.repeat=repeat
        self.relief=relief
        self.occlusion=occlusion
        super().__init__(**kw)
    def glb(self,name):
        assert self.paint and not self.joints
        data=super().glb(name)
        n=struct.unpack_from('<I',data,12)[0]
        g=json.loads(data[20:20+n])
        raw=bytearray(data[28+n:])
        def addbuf(data,target=None):
            v=dict(buffer=0,byteOffset=len(raw),byteLength=len(data))
            if target:v['target']=target
            raw.extend(data)
            raw.extend(b'\x00'*(-len(raw)%4))
            g['bufferViews'].append(v)
            return len(g['bufferViews'])-1
        def texture(img):
            f=BytesIO()
            img.save(f,format='PNG',optimize=True)
            g['textures'].append(dict(sampler=0,source=len(g['images'])))
            g['images'].append(dict(bufferView=addbuf(f.getvalue()),mimeType='image/png'))
            return dict(index=len(g['textures'])-1)
        def vals(i,sz,dtype):
            acc=g['accessors'][i]
            view=g['bufferViews'][acc['bufferView']]
            return np.frombuffer(raw,dtype,acc['count']*sz,view.get('byteOffset',0)).reshape(-1,sz).copy().astype(float)
        if self.repeat:g['samplers'][0].update(wrapS=10497,wrapT=10497)
        mat=g['materials'][0]
        if self.normal:
            mat['normalTexture']=dict(**texture(self.normal),scale=self.relief)
            for mesh in g['meshes']:
                for prim in mesh['primitives']:
                    a=prim['attributes']
                    p,norm,uv=(vals(a[k],s,'<f') for k,s in [('POSITION',3),('NORMAL',3),('TEXCOORD_0',2)])
                    f=vals(prim['indices'],1,'<u2').reshape(-1,3)
                    vec=tangent_vectors(p,norm,uv,f)
                    a['TANGENT']=len(g['accessors'])
                    g['accessors'].append(dict(bufferView=addbuf(vec.tobytes(),34962),count=len(p),componentType=5126,type='VEC4'))
        if self.orm:
            m=mat['pbrMetallicRoughness']
            tex=texture(self.orm)
            m.update(metallicRoughnessTexture=tex,roughnessFactor=1,metallicFactor=1)
            if self.occlusion:mat['occlusionTexture']=tex
        g['buffers'][0]['byteLength']=len(raw)
        data=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
        data+=b' '*(-len(data)%4)
        return struct.pack('<4s4I',b'glTF',2,len(raw)+28+len(data),len(data),0x4e4f534a)+data+struct.pack('<II',len(raw),0x004e4942)+raw

class Pixels:
    def __init__(self,img):
        self.pixels=img
    def image(self):return self.pixels

def tile(maps,width=2,depth=2,flat=False,rough=.71):
    img,normal,orm=maps
    if flat:
        img=img.convert('RGB').resize(tuple(i//2 for i in img.size),Image.Resampling.LANCZOS).quantize(128,dither=Image.Dither.NONE)
        normal=orm=None
    m=Surface(paint=Pixels(img),normal=normal,orm=orm,occlusion=orm is not None,rough=rough)
    m.plane(O,width,depth,'ffffff',normal=Y,right=X,uv=uvbox(0,0,*img.size))
    return m
