"""Rolled rectangular tins. Round-cornered sections in millimetres.
Sockets can share their upper face with the surrounding stamping.
"""
from mesh import *
from revolving import split,join
from finish import Pixels,matte
import shapely
class Alloy(Mesh):
    """A small packed material mask for both rigid and hinged versions."""
    def __init__(self,paint,orm,**kw):
        self.orm=orm
        super().__init__(paint=paint,**kw)
    def glb(self,name):
        g,b=split(super().glb(name))
        if self.orm is None:return join(g,b)
        buf=BytesIO()
        self.orm.save(buf,format='PNG',optimize=True)
        view=dict(buffer=0,byteOffset=len(b),byteLength=buf.tell())
        b.extend(buf.getvalue())
        b.extend(b'\0'*(-len(b)%4))
        g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png'))
        g['textures'].append(dict(source=len(g['images'])-1,sampler=0))
        g['bufferViews'].append(view)
        g['materials'][0]['pbrMetallicRoughness'].update(metallicFactor=1,roughnessFactor=1,
            metallicRoughnessTexture=dict(index=len(g['textures'])-1))
        return join(g,b)
def rim(w,d,r,y=0,x=0,z=0,steps=2):
    # Successive corners in counter-clockwise order on the underside.
    assert 0<r<min(w,d)/2.
    a=(np.arange(4)[:,None]+np.linspace(0,1,steps+1))*pi/2.
    c=np.sign(np.array([[1,1],[-1,1],[-1,-1],[1,-1]]))*[w/2.-r,d/2.-r]
    pts=np.stack((np.cos(a),np.sin(a)),axis=2)*r+c[:,None,:]
    return .001*((x+pts[:,:,0,None])*X+(z+pts[:,:,1,None])*Z+y*Y).reshape(-1,3)
def band(m,a,b,c,back=False,group=None,uv=None):
    # Winding is outward along an upward, expanding extrusion, downwards
    # when growing along the flat bottom, upwards on the return.
    assert len(a)==len(b)
    for k in range(len(a)):
        pts=[a[k-1],b[k-1],b[k],a[k]]
        if back:pts.reverse()
        m.face(pts,c,uv=None if uv is None else uv(np.array(pts)),smooth=group)
def cover(m,points,c,up=True,tex=None):
    m.face(points,c,Y if up else -Y,uv=None if tex is None else tex(np.array(points)))
def punched(m,outer,holes,c,up=True,tex=None):
    y=outer[0,1]
    flatten=lambda p:p[:,[0,2]]
    contour=shapely.Polygon(flatten(outer),[flatten(a) for a in holes])
    assert contour.is_valid
    for t in shapely.constrained_delaunay_triangles(contour).geoms:
        cover(m,[V(x,y,z) for x,z in list(t.exterior.coords)[:3]],c,up,tex)
def shell(m,profile,n=2,x=0,z=0,back=False,start=None,end=None):
    # Profile entries are width, depth, radius, Y, colour and optional surface group.
    first=old=None
    for w,d,r,y,c,*extra in profile:
        p=rim(w,d,r,y,x,z,n)
        if old is not None:band(m,old,p,c,back,extra[0] if extra else None)
        if first is None:first=p
        old=p
    if start:cover(m,first,start[0],back,start[1] if len(start)>1 else None)
    if end:cover(m,old,end[0],not back,end[1] if len(end)>1 else None)
    return first,old
def stamp_uv(width,depth,x,y,w,h):
    def uv(p):
        return np.column_stack((x+w*.5+p[:,0]*w*1000/width,y+h*.5+p[:,2]*h*1000/depth))
    return uv
