"""Small indexed meshes in metres. X across the front, +Y up, +Z towards us.
Faces wind out. Supplying a direction only affects winding, not the shading.
"""
import math
from math import cos, sin, pi, tau, radians, sqrt
from functools import lru_cache
import json, struct
from io import BytesIO
import numpy as np
from scipy.spatial.transform import Rotation
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image, ImageDraw

def V(*xyz):
    return np.array(xyz, float)

X,Y,Z=np.eye(3)
O=V(0,0,0)
def unit(v):
    n=np.linalg.norm(v)
    if n<1e-12: raise ValueError(('zero vector',v))
    return np.asarray(v)/n

def mix(a,b,t):
    return np.asarray(a)*(1-t)+np.asarray(b)*t

@lru_cache(None)
def hexrgb(c):
    return np.array(list(bytes.fromhex(c.lstrip('#'))),float)

def rgb(c):
    return hexrgb(c) if isinstance(c,str) else np.asarray(c,float)

def tint(c,s=1.0):
    return np.clip(rgb(c)*s,0,255)

def blend(a,b,t):
    return mix(rgb(a),rgb(b),t)

def rot(deg,axis=Y):
    return Rotation.from_rotvec(unit(axis)*radians(deg)).as_matrix()

def basis(normal,ref=None):
    n=unit(normal)
    if ref is None: ref=X if abs(n[0])<.95 else Z
    v=unit(np.cross(n,ref))
    return np.column_stack((np.cross(v,n),v,n))

def colors(c,n):
    if isinstance(c,str) or (len(c)==3 and isinstance(c[0], (int,float,np.number))):
        return np.repeat(rgb(c)[None,:],n,axis=0)
    assert len(c)==n,(c,n)
    return np.array([rgb(x) for x in c])

def circle(n,phase=0):
    return np.array([(cos(phase+a*tau/n),sin(phase+a*tau/n)) for a in range(n)])

# Numeric UV coordinates below are in pixels, image origin at top left.
def uvbox(x,y,w,h):
    return [(x,y+h),(x+w,y+h),(x+w,y),(x,y)]

def rect(w,d,b=0):
    x=w/2; z=d/2
    if b==0: return [(-x,-z),(x,-z),(x,z),(-x,z)]
    return [(-x+b,-z),(x-b,-z),(x,-z+b),(x,z-b),(x-b,z),(-x+b,z),(-x,z-b),(-x,-z+b)]

def ao_factor(p,n,f,radius):
    """Short range, cosine weighted. Keep long shadows in the game lights."""
    if not radius: return 1
    scene=EmbreeScene()
    owner=TriangleMesh(scene,np.ascontiguousarray(p[f],dtype='f'))
    v=np.cross(n,np.where(np.abs(n[:,0:1])<.9,X,Z))
    v/=np.linalg.norm(v,axis=1)[:,None]
    u=np.cross(v,n)
    occ=np.zeros(len(n))
    samples=48
    start=np.ascontiguousarray(p+n*radius*.009,dtype='f')
    for i in range(samples):
        q=(i+.5)/samples
        a=i*2.39996323
        ray=(u*cos(a)+v*sin(a))*sqrt(q)+n*sqrt(1-q)
        dist=scene.run(start,np.ascontiguousarray(ray,dtype='f'),query='DISTANCE')
        occ+=np.maximum(0,1-np.minimum(dist,radius)/radius)**2
    return (1-np.minimum(occ/samples,.85)[:,None]*[.39,.43,.42])

class Mesh:
    def __init__(self,*,ao=0.0,rough=.76,metal=0.0,both=False,paint=None,glow=None,cut=False):
        self.faces=[]
        self.ao=ao
        self.rough=rough
        self.metal=metal
        self.both=both
        self.paint=paint
        self.glow=glow
        self.cut=cut
        self.joints=[]


    def face(self,p,c,side=None,uv=None,norm=None,smooth=None):
        p=np.array(p,dtype=float)
        size=len(p)
        assert size>=3 and p.shape==(size,3)
        c=colors(c,size)
        uv=np.array(uv if uv is not None else [(6,6)]*size,float)
        if norm is not None:
            norm=np.broadcast_to(norm,(size,3)).copy()
        cross=np.cross(p[1]-p[0],p[2]-p[0])
        if side is not None and np.dot(cross,side)<0:
            order=[0,*range(size-1,0,-1)]
            p,c,uv=p[order],c[order],uv[order]
            if norm is not None: norm=norm[order]
        if size==4:
            # Prefer the diagonal which leaves two usable triangles.
            a,b,d,e=p
            if np.linalg.norm(np.cross(b-a,d-a))<1e-11 or np.linalg.norm(np.cross(d-a,e-a))<1e-11:
                order=[1,2,3,0]
                p,c,uv=p[order],c[order],uv[order]
                if norm is not None: norm=norm[order]
        n=unit(np.cross(p[1]-p[0],p[-1]-p[0]))
        self.faces.append((p,c,uv,norm,n,smooth))

    def put(self,other,at=O,R=None,scale=1,shade=1):
        """Bake rigid or nonuniform local transforms. Preserve outward winding."""
        R=np.eye(3) if R is None else np.asarray(R)
        M=R*scale
        N=np.linalg.inv(M)
        reverse=np.linalg.det(M)<0
        uid=object()
        for p,c,uv,norm,n,s in other.faces:
            p=p@M.T+at
            c=c*shade
            if norm is not None: norm=norm@N
            if reverse:
                p,c,uv=p[::-1],c[::-1],uv[::-1]
                if norm is not None: norm=norm[::-1]
            self.faces.append((p,c,uv,norm,unit(n@N),(uid,s) if s else None))
        return self

    def plane(self,at,w,h,c,normal=Z,right=None,uv=None):
        B=basis(normal,right)
        self.face([at+B[:,:2]@q for q in rect(w,h)],c,normal,uv=uv)

    def box(self,at,size,c,*,R=None,b=0,skip='',uvs=None,tones=None):
        """Solid or selectively open beam. Face keys X x Y y Z z for +/- axes."""
        w,h,d=size
        M=np.eye(3) if R is None else R
        if b:
            shape=rect(w,d,b)
            bot=[at+M@V(x,-h/2,z) for x,z in shape]
            top=[at+M@V(x, h/2,z) for x,z in shape]
            if 'y' not in skip: self.face(bot,c,-M[:,1])
            if 'Y' not in skip: self.face(top,c,M[:,1])
            for i,k in enumerate('z:X:Z:x:'):
                if k in skip: continue
                j=(i+1)%8
                self.face([bot[i],bot[j],top[j],top[i]],c,bot[i]+top[j]-np.multiply(at,2))
            return
        for k,ax,sg,rt,up in [('X',0,1,2,1),('x',0,-1,2,1),('Y',1,1,0,2),('y',1,-1,0,2),('Z',2,1,0,1),('z',2,-1,0,1)]:
            if k in skip: continue
            u=M[:,rt]*(1 if (ax==2)==(sg==1) else -1)
            f=M[:,ax]*sg
            if ax==1:u=M[:,rt]
            v=np.cross(f,u)
            p=[at+f*size[ax]*.5+u*a+v*q for a,q in rect(size[rt],size[up])]
            self.face(p,(tones or {}).get(k,c),f,uv=(uvs or {}).get(k))

    def beam(self,a,b,w,d,c,ref=None,**kw):
        v=np.subtract(b,a)
        B=basis(v,ref)
        self.box(mix(a,b,.5),(w,d,np.linalg.norm(v)),c,R=B,**kw)

    def lathe(self,at,profile,n,c,axis=Y,phase=0,ref=None,smooth=False,caps=True,uv=None):
        """Profile of (radius, axial height) from base up, optionally turning in.
        A third value paints the ring. A fourth gives its texture V ordinate.
        uv=(left,right) wraps a painted band over the profile.
        """
        B=basis(axis,ref)
        ring=circle(n,phase)@B[:,:2].T
        rows=[at+B[:,2]*pt[1]+ring*pt[0] for pt in profile]
        g=object() if smooth else None
        for i,(lo,hi) in enumerate(zip(rows,rows[1:])):
            a,b=profile[i:i+2]
            if not a[0] and not b[0]:continue
            ca=a[2] if len(a)>2 else c
            cb=b[2] if len(b)>2 else c
            for j in range(n):
                k=(j+1)%n
                ps=[lo[j],lo[k],hi[k],hi[j]]
                cs=[ca,ca,cb,cb]
                us=None
                if uv is not None and len(a)>3 and len(b)>3 and None not in (a[3],b[3]):
                    us=uvbox(uv[0]+j*(uv[1]-uv[0])/n,b[3],(uv[1]-uv[0])/n,a[3]-b[3])
                if not a[0] or not b[0]:
                    drop=1 if not a[0] else 2
                    ps.pop(drop);cs.pop(drop)
                    if us:us.pop(drop)
                self.face(ps,cs,uv=us,smooth=g)
        if caps:
            for i,sg in [(0,-1),(-1,1)]:
                if profile[i][0] and (caps is True or caps[i]):
                    self.face(rows[i],profile[i][2] if len(profile[i])>2 else c,B[:,2]*sg)

    def cylinder(self,a,b,r,c,n=8,caps=True,smooth=False,**kw):
        axis=np.subtract(b,a)
        lo,hi=(r,r) if np.isscalar(r) else r
        self.lathe(a,[(lo,0),(hi,np.linalg.norm(axis))],n,c,axis=axis,caps=caps,smooth=smooth,**kw)

    def pipe(self,path,r,c,n=5,*,ref=None,caps=True,smooth=True,closed=False,phase=0):
        pts=np.asarray(path,float)
        dirs=np.diff(np.vstack((pts,pts[0])) if closed else pts,axis=0)
        dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None]
        rows=[]
        radii=np.broadcast_to(r,len(pts))
        cs=colors(c,len(pts))
        for i,pt in enumerate(pts):
            f=dirs[0] if i==0 and not closed else dirs[-1] if i==len(pts)-1 and not closed else unit(dirs[i-1]+dirs[i])
            M=basis(f,ref)
            ref=M[:,0]
            rows.append(pt+circle(n,phase)@M[:,:2].T*radii[i])
        g=object() if smooth else None
        for i in range(len(pts) if closed else len(pts)-1):
            j=(i+1)%len(pts)
            for k in range(n):
                l=(k+1)%n
                p=[rows[i][k],rows[i][l],rows[j][l],rows[j][k]]
                col=[cs[i],cs[i],cs[j],cs[j]]
                if radii[j]==0:p.pop();col.pop()
                elif radii[i]==0:p.pop(0);col.pop(0)
                self.face(p,col,smooth=g)
        if caps and not closed:
            if radii[0]: self.face(rows[0],cs[0],-dirs[0])
            if radii[-1]: self.face(rows[-1],cs[-1],dirs[-1])

    def arrays(self):
        shared={}
        def key(s,v):return s,tuple(np.round(v,7))
        for p,c,uv,norm,n,s in self.faces:
            if s and norm is None:
                for q in p:
                    k=key(s,q)
                    shared[k]=shared.get(k,0)+n
        table={}
        verts=[]
        indices=[]
        for p,c,uv,norm,n,s in self.faces:
            if norm is None: norm=[unit(shared[key(s,q)]) for q in p] if s else [n]*len(p)
            corners=[]
            for q,w,col,t in zip(p,norm,c,uv):
                v=(*q,*unit(w),*col,*t)
                k=tuple(np.round(v,7))
                if k not in table:
                    table[k]=len(verts);verts.append(v)
                corners.append(table[k])
            indices.extend((corners[0],corners[i],corners[i+1]) for i in range(1,len(p)-1))
        data=np.array(verts)
        assert np.isfinite(data).all() and len(data)<65536
        p,n,c,uv=np.split(data,[3,6,9],axis=1)
        p=p.astype('<f')
        f=np.array(indices,dtype='<u2')
        tri=p[f]
        area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
        if area.min()<1e-11:raise ValueError(('collapsed face',tri[area.argmin()]))
        c=np.clip(c*ao_factor(p,n,f,self.ao)/255,0,1)
        linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        colors=np.column_stack((np.rint(linear*255),np.full(len(c),255))).astype('u1')
        return p,n.astype('<f'),colors,uv,f

    def joint(self,index,label,pivot,keys):
        """Start of a block of articulated faces. Each key is seconds, yaw, pitch, roll."""
        self.joints.append((index,label,np.array(pivot),keys))

    def slide(self,index,label,pivot,keys):
        """Key a rigid part using parent-local xyz displacement in metres."""
        self.joints.append((index,label,np.array(pivot),{'translation':keys}))

    def glb(self,name,*,clip_name='Movement'):
        p,n,c,uv,f=self.arrays()
        raw=bytearray()
        views=[];accessors=[]
        def addbuf(chunk,target=None):
            v=dict(buffer=0,byteOffset=len(raw),byteLength=len(chunk))
            if target:v['target']=target
            views.append(v)
            raw.extend(chunk);raw.extend(b'\x00'*(-len(raw)%4))
            return len(views)-1
        def attr(v,size='VEC3',target=34962,**kw):
            kind={'f':5126,'H':5123,'B':5121}[v.dtype.char]
            a=dict(bufferView=addbuf(v.tobytes(),target),componentType=kind,
                count=len(v),type=size,**kw)
            accessors.append(a)
            return len(accessors)-1
        base=dict(metallicFactor=self.metal,roughnessFactor=self.rough)
        material=dict(name='Enamel' if self.metal else 'Daylight',pbrMetallicRoughness=base)
        if self.both:material['doubleSided']=True
        if self.cut:material['alphaMode']='MASK';material['alphaCutoff']=.5
        if self.glow:material['emissiveFactor']=list(self.glow)
        attrs=dict(POSITION=attr(p,min=p.min(0).tolist(),max=p.max(0).tolist()))
        # In core glTF an omitted NORMAL asks for flat face normals. Preserve
        # supplied normals on every smooth or custom-shaded object.
        if not getattr(self.paint,'compact',False) or any(a is not None or b for _,_,_,a,_,b in self.faces):
            attrs['NORMAL']=attr(n)
        attrs['COLOR_0']=attr(c,'VEC4',normalized=True)
        prim=dict(attributes=attrs,indices=attr(f.flatten(),'SCALAR',34963),material=0)
        doc=dict(asset=dict(version='2.0',copyright='CC0-1.0',generator='Model Kit / Lower Brindle'),
                 scenes=[dict(nodes=[0])],scene=0,nodes=[dict(name=name,mesh=0)],
                 meshes=[dict(name=name,primitives=[prim])],materials=[material],
                 accessors=accessors,bufferViews=views)
        if self.paint:
            pixels=self.paint.image()
            coords=uv/pixels.size
            if getattr(self.paint,'compact',False):
                if coords.min()<0 or coords.max()>1:
                    raise ValueError("Packed UVs must stay inside the trim sheet")
                attrs['TEXCOORD_0']=attr(np.rint(coords*65535).astype('<u2'),'VEC2',normalized=True)
            else:
                attrs['TEXCOORD_0']=attr(coords.astype('<f'),'VEC2')
            image=BytesIO()
            pixels.save(image,format='PNG',optimize=True)
            doc['images']=[dict(bufferView=addbuf(image.getvalue()),mimeType='image/png')]
            doc['textures']=[dict(source=0,sampler=0)]
            doc['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
            base['baseColorTexture']=dict(index=0)
            if getattr(self.paint,'light',None):
                assert self.glow
                lit=BytesIO()
                self.paint.light.image().save(lit,format='PNG',optimize=True)
                doc['images'].append(dict(bufferView=addbuf(lit.getvalue()),mimeType='image/png'))
                doc['textures'].append(dict(source=1,sampler=0))
                material['emissiveTexture']=dict(index=1)
        if self.joints:
            # Each moving element has one mesh. Preserve a single draw for the
            # static option, and don't ship that option's data in this one.
            accessors.clear();views.clear()
            raw.clear()
            doc['meshes'].clear()
            doc['nodes']=[dict(name=name,children=[])]
            clip=dict(name=clip_name,samplers=[],channels=[])
            # A flock or a plume of smoke may have no still part.
            blocks=[*self.joints] if self.joints[0][0]==0 else [(0,'Fixed',O,[]),*self.joints]
            for i,(first,label,pivot,keys) in enumerate(blocks):
                last=len(self.faces) if i+1==len(blocks) else blocks[i+1][0]
                start=sum(len(rec[0])-2 for rec in self.faces[:first])
                end=start+sum(len(rec[0])-2 for rec in self.faces[first:last])
                verts,ix=np.unique(f[start:end].flatten(),return_inverse=True)
                pp=(p[verts]-pivot).astype('<f')
                a=dict(POSITION=attr(pp,min=pp.min(0).tolist(),max=pp.max(0).tolist()),NORMAL=attr(n[verts]),
                       COLOR_0=attr(c[verts],'VEC4',normalized=True))
                if self.paint:a['TEXCOORD_0']=attr((uv[verts]/pixels.size).astype('<f'),'VEC2')
                part=dict(attributes=a,indices=attr(ix.astype('<u2'),'SCALAR',34963),material=0)
                doc['meshes'].append(dict(name=label,primitives=[part]))
                idx=len(doc['nodes'])
                doc['nodes'][0]['children'].append(idx)
                doc['nodes'].append(dict(name=label,translation=pivot.tolist(),mesh=i))
                if keys:
                    if not isinstance(keys,dict):keys={'rotation':keys}
                    for path,series in keys.items():
                        t=np.array([k[0] for k in series],dtype='<f')
                        assert np.all(np.diff(t)>0) and t[0]==0
                        values=[k[1:] for k in series]
                        if path=='rotation':
                            q=Rotation.from_euler('YXZ',values,degrees=True).as_quat().astype('<f')
                            kind='VEC4'
                        elif path=='translation':
                            q=(np.array(values)+pivot).astype('<f')
                            kind='VEC3'
                        elif path=='scale':
                            # Mesh points are already relative to the joint pivot.
                            q=np.asarray(values,dtype='<f')
                            if q.shape!=(len(t),3) or not np.isfinite(q).all():
                                raise ValueError('Scale keys need three finite values')
                            kind='VEC3'
                        else:raise ValueError(path)
                        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=idx,path=path)))
                        clip['samplers'].append(dict(input=attr(t,'SCALAR',None,min=[float(t.min())],max=[float(t.max())]),
                                        output=attr(q,kind,None),interpolation='LINEAR'))
            doc['animations']=[clip]
            if self.paint:
                doc['images'][0]['bufferView']=addbuf(image.getvalue())
                if len(doc['images'])>1:doc['images'][1]['bufferView']=addbuf(lit.getvalue())
        doc['buffers']=[dict(byteLength=len(raw))]
        content=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
        content+=b' '*(-len(content)%4)
        header=struct.pack('<4s4I',b'glTF',2,28+len(content)+len(raw),len(content),0x4E4F534A)
        return header+content+struct.pack('<2I',len(raw),0x004E4942)+raw

class Paint:
    """Small supersampled trim sheet. Leave the NW corner white for solid colours."""
    def __init__(self,w=256,h=256,ss=3,bg='#ffffff'):
        self.scale=ss;self.size=w,h
        self.im=Image.new('RGB',(w*ss,h*ss),self.ink(bg))
        self.d=ImageDraw.Draw(self.im)
    def coords(self,args):
        return [int(round(x*self.scale)) for x in np.array(args).flatten()]
    def ink(self,c):return tuple(np.round(tint(c)).astype(int))
    def fill(self,box,c):
        self.d.rectangle(self.coords(box),self.ink(c))
    def oval(self,box,c):
        self.d.ellipse(self.coords(box),self.ink(c))
    def line(self,p,c,w=1):
        self.d.line(self.coords(p),self.ink(c),width=max(1,round(w*self.scale)),joint='curve')
    def poly(self,p,c):
        self.d.polygon(self.coords(p),self.ink(c))
    def grad(self,box,a,b,axis=1):
        x,y,X,Y=self.coords(box)
        l=(X-x,Y-y)[axis]
        stripe=Image.fromarray(np.linspace(rgb(a),rgb(b),l).astype('uint8').reshape((l,1,3) if axis else (1,l,3)))
        self.im.paste(stripe.resize((X-x,Y-y)),(x,y))
    def image(self):
        return self.im.resize(self.size,Image.Resampling.LANCZOS).quantize(colors=192,dither=Image.Dither.NONE)
