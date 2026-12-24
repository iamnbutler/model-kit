"""One-draw planting for a line of garden seats.

Bake the close meshes into a common atlas. Albedo includes the model's
ambient occlusion, without a lighting direction. Preserve a real coping,
return edges, soil and belly, then switch only the crowns to crossed
cutouts. One atlas and one masked primitive at any viewing angle.
"""
from geraniumseat import *
from lamina import Layers,split,tosRGB,tolinear
from mesh import *
from fit import Model,path_for
from finish import Surface,Pixels
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.interpolate import PchipInterpolator
from doorclay import EARTH
from PIL import Image
from functools import lru_cache
KEY='garden-border'
WHITE='ffffff'
URN='doorstep-urn'
PLANT='scarlet-geranium'
@lru_cache
def pigment(key):
    """The cap and clay wrap. Tile the exact colour plane over its UV domain."""
    src=Model(key)
    g,b=split(path_for(key).read_bytes())
    take=g['meshes'][0]['primitives'][0]
    p,n,c,u=[src.attrs[take['attributes'][k]]for k in ['POSITION','NORMAL','COLOR_0','TEXCOORD_0']]
    f=src.attrs[take['indices']].reshape(-1,3)
    mat=g['materials'][0]
    v=g['bufferViews'][g['images'][g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']]
    j=v.get('byteOffset',0)
    img=Image.open(BytesIO(b[j:j+v['byteLength']])).convert('RGB')
    a=np.floor(u.min(0)).astype(int)
    z=np.ceil(u.max(0)).astype(int)
    h=z-a
    assert min(h)>0 and max(h)<=8,h
    im=Image.fromarray(np.tile(np.asarray(img),(*h[::-1],1)))
    return Layers(p,n,c,(u-a)/h,f,im)

def tones(tone):
    return np.round(tosRGB(tone)).clip(0,255).astype('uint8')
def sample(layers,center,R,size,pixels,aa=3):
    w,h=pixels
    sw,sh=size
    j,i=np.mgrid[:h*aa,:w*aa].reshape(2,-1)+.5
    pt=np.c_[(i/(w*aa)-.5)*sw,(.5-j/(h*aa))*sh]
    rays=center+R[:,2]*2.17+pt@R[:,:2].T
    hit,val,normal,d=layers.trace(rays,R,0.,True)
    hit=hit>=0
    v=val.reshape(h,aa,w,aa,3).sum((1,3))
    n=hit.reshape(h,aa,w,aa).sum((1,3))
    good=n>0
    a,b=distance_transform_edt(~good,return_distances=False,return_indices=True)
    c=(v/np.maximum(n[...,None],1))[a,b]
    return c,n/(aa*aa)
def direction(i):
    return np.stack([X,-Z,Y],axis=1)if i==4 else rot(90.*i)

class Tile:
    def __init__(self):
        self.pix=np.empty((256,256,4),np.uint8);self.pix[:]=[153,124,93,255]
        self.taken=np.zeros(self.pix.shape[:2],bool)
        self.anchors={}
    def place(self,name,x,y,col,mask=None,pad=3):
        h,w=col.shape[:2]
        ys=slice(y-pad,y+h+pad)
        xs=slice(x-pad,x+w+pad)
        assert x>=pad and y>=pad and x+w+pad<=256 and y+h+pad<=256
        assert not self.taken[ys,xs].any(),name
        self.taken[ys,xs]=1
        self.pix[ys,xs,:3]=np.pad(col,((pad,pad),(pad,pad),(0,0)),mode='edge')
        if mask is not None:self.pix[ys,xs,3]=np.pad(mask,pad)
        self.anchors[name]=(V(x,y),V(w,h))
    def uv(self,key,p):
        a,b=self.anchors[key]
        return a+b*np.asarray(p)
    def sheet(self):
        # A separate alpha plane preserves fine stems at the threshold.
        pal=[]
        alpha=[]
        u=self.pix[:,:,3]
        dest=np.zeros(u.shape,dtype='uint8')
        # Spend most of the palette on stone. Retain colour under alpha
        # to avoid dark fringes during minification in the renderer.
        for level,mask,k in [(0,u<45,29),(86,(u>=45)&(u<127),21),
                   (182,(u>=127)&(u<213),27),(255,(u>=213),179)]:
            sample=Image.fromarray(self.pix[:,:,:3][mask].reshape(1,-1,3))
            color=sample.quantize(k,dither=Image.Dither.NONE)
            dest[mask]=len(alpha)+np.array(color)[0]
            alpha.extend([level]*k)
            pal.extend(color.getpalette()[:3*k])
        img=Image.new('P',(256,256))
        img.putdata(dest.ravel())
        img.putpalette(pal)
        img.info['transparency']=bytes(alpha)
        return img
    def block(self,key,i,x,y,w,h):
        src=pigment(key)
        size=np.ptp(src.box,axis=0)
        R=direction(i)
        center=src.box.mean(0)
        width,height,_=size@abs(R)
        col,m=sample(src,center,R,[width,height],[w,h])
        self.place((key,i),x,y,tones(col))
    def masonry(self):
        self.block(WALL,0,3,3,188,31)
        self.block(WALL,2,3,40,188,31)
        self.block(WALL,4,3,77,188,30)
        self.block(WALL,1,206,3,29,31)
        self.block(WALL,3,206,40,29,31)
        self.block(PIER,4,205,77,32,32)
        for i in range(4):self.block(PIER,i,3+i*38,118,32,52)
    def pot(self):
        # Unroll a radial sample of the actual pot. Keep each course
        # of clay and the dark line immediately below the flared lip.
        turns=[]
        surface=pigment(URN)
        for t in range(8):
            R=rot(t*45.+22.5)
            c,a=sample(surface,V(0.,.142,0.),R,[.279,.284],[25,32],4)
            turns.append(c)
        x=np.linspace(-1.,1.,12)
        radii=np.interp(np.arange(32)[::-1]/31,[0.,.21,.42,.63,.81,.911,.981,1.],[.086,.125,.149,.145,.124,.12,.135,.131])
        col=(12.+radii[:,None]*np.sin(x*math.pi/8.)*25./.279).round().astype(int)
        grid=np.arange(32)[:,None]
        vals=np.concatenate([c[grid,col]for c in turns],axis=1)
        vals*=np.interp(np.arange(32),[0,1,2,3,5,14,31],[1.112,.99,.944,.745,.944,1.,.922])[:,None,None]
        self.place('pot',157,118,tones(vals))
        self.place('soil',157,158,np.full((8,96,3),[95,65,42],np.uint8))
    def flowers(self):
        src=Layers.load(PLANT)
        # The upright pictures meet at the soil. The top has its own
        # projection so a camera on a landing still sees the flowers.
        self.frames=[]
        for i,t in enumerate([7.,67.,127.,None]):
            R=rot(t)if t is not None else direction(4)
            a=src.tri.reshape(-1,3)@R
            lo,hi=np.array([a.min(0),a.max(0)])
            if t is not None:lo[1]=0.
            size=hi[:2]-lo[:2]
            center=(lo+hi)*.5
            center[2]=.145 if i==3 else 0.
            xyz=R@center
            rgb,alpha=sample(src,xyz,R,size,[56,69],4)
            rgb=np.clip(rgb*V(1.211,1.321,1.153),0.,1.)
            # Preserve the centre of the spray below a mip level where
            # all the narrow twigs and individual florets become subpixel.
            blur=gaussian_filter(alpha,1.03)
            boost=np.clip(alpha*1.012+blur*.221,0.,1.)
            # A translucent gutter is invisible at full resolution.
            # Keep enough coverage for a 6–10 pixel flower cluster.
            border=distance_transform_edt(alpha<.30)
            boost=np.where(border<4.26,np.maximum(boost,.374),boost)
            mask=np.rint(boost*255.).astype('uint8')
            self.place('bloom'+str(i),4+i*64,180,tones(rgb),mask,pad=4)
            self.frames.append((xyz,R,size*(V(.996,1.) if i<3 else 1.)))
def face(m,atlas,id,side,points,up,height,mid,width):
    right=np.cross(up,side)
    proj=np.stack([right/width,-up/height],axis=1)
    coords=(points-mid)@proj+.5
    m.face(points,WHITE,side,atlas.uv(id,coords))
def stone(m,atlas,key,at=O):
    if key==WALL:
        pieces=[(LENGTH,.191,0.),(LENGTH,.191,.35),(LENGTH,.226,.362),(LENGTH,.226,.474)]
    else:
        pieces=[(.226,.226,0.),(.226,.226,.696),(.259,.259,.724),(.259,.259,.844)]
    wide,d,h=pieces[-1]
    layers=[np.array([at+V(x,r,z)for x,z in rect(2.*w,2.*l)])for w,l,r in pieces]
    for a,b in zip(layers,layers[1:]):
        for j,k in enumerate([2,1,0,3]):
            if key==WALL and j%2:continue
            n=(j+1)%4
            flat=direction(k)
            side=flat[:,2]
            face(m,atlas,(key,k),side,np.array([a[j],a[n],b[n],b[j]]),Y,h,at+.5*h*Y,(wide if j%2==0 else d)*2.)
    if key==WALL:
        for j,k in [(0,3),(1,1)]:
            for a,b in zip(layers,layers[1:]):
                i=1 if j else 0
                r=2 if j else 3
                face(m,atlas,(key,k),direction(k)[:,2],np.array([a[i],a[r],b[r],b[i]]),Y,h,at+.5*h*Y,2.*d)
    face(m,atlas,(key,4),Y,layers[-1],-Z,2.*d,at+Y*h,2.*wide)
    face(m,atlas,(key,4),-Y,layers[0],Z,2.*d,at,2.*wide)

def planting(m,atlas,at,transform,n=7):
    arm=lambda x:at+x@transform.T
    # A seven-sided base and a gently varying normal on the shoulder.
    rings=[]
    for r,y,dy in [(.091,0.,-.63),(.16,.132,.08),(.138,.281,.31)]:
        x,z=circle(n,phase=-math.pi*.5).T
        rings.append((arm(np.c_[r*x,x*0.+y,-r*z]),(transform@np.c_[x,x*0.+dy,-z].T).T,y/.281))
    for (p,a,t),(q,b,u) in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n
            uv=[[i/n,1.-t],[(i+1)/n,1.-t],[(i+1)/n,1.-u],[i/n,1.-u]]
            m.face([p[i],p[j],q[j],q[i]],WHITE,a[i],atlas.uv('pot',uv),norm=[a[i],a[j],b[j],b[i]])
    m.face(rings[0][0],'ad9474',-Y,uv=[atlas.uv('soil',[.5,.5])]*n)
    for i in range(n):
        m.face([rings[2][0][i-1],rings[2][0][i],arm(Y*EARTH)],['e7cdba','e7cdba','af947e'],Y,uv=[atlas.uv('soil',[.5,.5])]*3)
    for i,(center,R,size)in enumerate(atlas.frames):
        xy=np.array([[0.,1.],[1.,1.],[1.,0.],[0.,0.]])
        # Cut off invisible lower corners outside the pot.
        if i<3:xy[:2,0]=[.112,.888]
        else:
            xy=np.array([[.24,1.],[.76,1.],[1.,.76],[1.,.24],[.76,0.],[.24,0.],[0.,.24],[0.,.76]])
        pts=(xy-.5)*V(1.,-1.)*size@R[:,:2].T+center+EARTH*Y
        normal=transform@R[:,2]
        norm=[transform@unit(R@V((x-.5)*1.6,(.5-y)*1.58,1.34))for x,y in xy]
        m.face(arm(pts),WHITE,normal,atlas.uv('bloom'+str(i),xy),norm=norm)
@lru_cache
def register_sheet():
    cover=Tile()
    cover.masonry();cover.pot();cover.flowers()
    return cover
def border():
    tile=register_sheet()
    m=Surface(paint=Pixels(tile.sheet()),rough=.759,both=True,repeat=False,cut=True)
    stone(m,tile,WALL)
    a=register(0)
    for j in [1,4]:
        stone(m,tile,PIER,V(*a[j]['translation']))
        t=a[j+1]
        Q=Rotation.from_quat(t['rotation']).as_matrix()*np.array(t['scale'])
        planting(m,tile,V(*t['translation']),Q)
    return m
def make(add):
    add(KEY,'Flowering border seat','Architecture','garden limestone geranium seat wall street pot red flowers far park distant foliage row',
        'A whole stone seat in one draw. Use along a street when the seat spans less than 220 pixels. The editable Geranium seat has matching marks for close work.',
        border,(24.,16.),summary='Both piers, pots and the coping share the same small sheet as the four projections of a flowering geranium. One masked draw. No scene lighting in the model.')
