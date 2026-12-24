"""Material consolidation for the long shot. Recover albedo from the
spun master GLBs by firing rays from every azimuth. Pack each unlit
strip once. No illumination, view or environment goes into the sheet.
"""
from projectors import tolinear,tosRGB
from eightboards import J,B,P,A,S,F,C,U,L
from fit import Model,path_for
from finish import Pixels
from mesh import *
from scipy.ndimage import map_coordinates,distance_transform_edt
from io import BytesIO

ORDER=(J,B,P,L,U,S,F,A,C)
@lru_cache
def source(k):
    a=Model(k)
    g=a.doc
    prim,=g['meshes'][0]['primitives']
    data=path_for(k).read_bytes()
    buf=data[28+struct.unpack_from('<I',data,12)[0]:]
    mat=g['materials'][prim.get('material',0)]['pbrMetallicRoughness']
    vid=g['images'][g['textures'][mat['baseColorTexture']['index']]['source']]['bufferView']
    v=g['bufferViews'][vid]
    start=v.get('byteOffset',0)
    img=Image.open(BytesIO(buf[start:start+v['byteLength']])).convert('RGB')
    def attr(key):return a.attrs[prim['attributes'][key]]
    f=a.attrs[prim['indices']].reshape(-1,3)
    p=attr('POSITION')
    co=attr('COLOR_0')[:,:3]
    c=co.astype(float)/(255. if co.dtype.kind=='u'else 1.)
    c*=np.array(mat.get('baseColorFactor',[1,1,1,1]))[:3]
    return p,f,c,attr('TEXCOORD_0'),tolinear(np.array(img,float))
@lru_cache
def raymap(k,w,h,aa=3):
    p,f,c,tex,pal=source(k)
    # Retract the thin handle into the outline of the face behind it
    # for the jug band. Its silhouette is carried by the model.
    if k==L:f=f[np.min(p[f,0],axis=1)<.032]
    cyl=EmbreeScene()
    bvh=TriangleMesh(cyl,np.ascontiguousarray(p[f],dtype='f'))
    y,x=np.mgrid[:h*aa,:w*aa].reshape(2,-1)+.5
    ang=tau*(x/(w*aa)-.5)
    normal=np.column_stack([np.sin(ang),np.zeros_like(ang),np.cos(ang)])
    top=p[:,1].max()
    a=np.ascontiguousarray(normal*.159+np.outer((1.-y/(h*aa))*top,Y),dtype='f')
    d=np.ascontiguousarray(-normal,dtype='f')
    idx=cyl.run(a,d,query='INTERSECT')
    t=cyl.run(a,d,query='DISTANCE').astype(float)
    ok=(idx>=0)&(t<.1591)
    j=f[idx[ok]]
    v=a[ok]+d[ok]*t[ok,None]
    o,u,b=p[j].astype(float).transpose(1,0,2)
    ux=u-o;uy=b-o;w0=v-o
    n=np.cross(ux,uy)
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    b1=dot(n,np.cross(w0,uy))/dot(n,n)
    b2=dot(n,np.cross(ux,w0))/dot(n,n)
    wt=np.column_stack((1.-b1-b2,b1,b2))[:,:,None]
    def val(a):return (a[j]*wt).sum(1)
    st=val(tex)*pal.shape[:2][::-1]-.5
    col=np.stack([map_coordinates(q,st[:,::-1].T,order=1,mode='grid-wrap') for q in pal.transpose(2,0,1)],axis=1)
    data=np.zeros((len(idx),3))
    data[ok]=val(c)*col
    data=data.reshape(h*aa,w*aa,3)
    if not ok.all():
        i,j=distance_transform_edt(~ok.reshape(h*aa,w*aa),return_distances=False,return_indices=True)
        data=data[i,j]
    rgb0=data.reshape(h,aa,w,aa,3).mean((1,3))
    # Preserve contrast once the branches are well below a pixel.
    if k in (B,J,P,L,U):
        average=rgb0.mean((0,1))
        rgb0=(rgb0-average)*1.18+average
    return tosRGB(rgb0)
def slot(k,l):
    i=ORDER.index(k)
    a,b=(i%3,i//3)
    q=[1.,.75,.5][l]
    return np.array([(a*84+6)*q,(b*64+4)*q]),np.array([76*q,56*q])
def mark(k,l,x,y):
    a,w=slot(k,l)
    return a+w*V(x,y)
@lru_cache
def combined(l):
    size=[256,192,128][l]
    k0=size/256.
    m=np.full((size,size,3),246.)
    for k in ORDER:
        pos,sz=slot(k,l);x,y=pos.astype(int)
        w,h=sz.astype(int)
        data=raymap(k,w,h)
        border=int(4*k0)
        pad=np.pad(np.pad(data,((0,0),(border,border),(0,0)),mode='wrap'),((border,border),(0,0),(0,0)),mode='edge')
        m[y-border:y+h+border,x-border:x+w+border]=pad
    # One strip of oak. Keep a white well for tinting the ends and lips.
    from tallpins import fumed
    z=int(192*k0)
    m[z:,:int(.835*size)]=np.array(fumed()[0].convert('RGB').resize((int(.835*size),size-z),Image.Resampling.BICUBIC))
    return Pixels(Image.fromarray(m.round().clip(0,255).astype('uint8')).quantize([160,119,72][l],dither=Image.Dither.NONE))
