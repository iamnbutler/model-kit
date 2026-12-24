"""A small cutout for wall-trained growth observed across the street.
Baked without lighting. Depth and local normal survive the bake.
"""
from lamina import *
from broadleaf import bleed,Surface,Pixels,ramp
from scipy.ndimage import distance_transform_edt,binary_dilation
def bake_mask(a,ppu=138,ss=3,extra=.15):
    size=np.ptp(a.box,0)
    center=a.box.mean(0)
    w,h=np.ceil(np.ceil(size[:2]*ppu+12.)/4).astype(int)*4
    width=w/ppu;height=h/ppu
    # Cast in strips. Memory cost follows row width, not texture area.
    tone=[];norm=[];mask=[];depth=[]
    for start in range(0,h,48):
        n=min(h-start,48)
        mid=center+(.5*h-.5*n-start)*Y/ppu
        f,col,N,d=a.snap(mid,np.eye(3),w*ss,n*ss,1./(ppu*ss),0.,True)
        d=d.reshape(n,ss,w,ss)
        on=(f>=0).reshape(n,ss,w,ss)
        def down(image):
            p=image.reshape(n,ss,w,ss,3)
            return p.sum((1,3))/np.maximum(1,on.sum((1,3)))[:,:,None]
        N[N[:,2]<0]*=-1
        norm.extend(down(N))
        tone.extend(down(col))
        mask.extend(on.mean((1,3)))
        depth.extend(np.where(on,d,0.).sum((1,3))/np.maximum(1,on.sum((1,3))))
    A=np.asarray(mask)
    v=np.array(norm)
    z=np.array(depth)
    k=A>.043
    near=distance_transform_edt(~k,return_distances=False,return_indices=True)
    v=v[near[0],near[1]]
    v[:,:,2]=np.maximum(.11,v[:,:,2])
    v/=np.linalg.norm(v,axis=2,keepdims=True)
    tone=np.asarray(tone)
    srgb=tosRGB(tone)
    # Preserve narrow stems and the fringes of serrated leaves.
    soft=np.clip(A*(1.+extra)+.076*(A>=.105),0.,1.)
    color=bleed(np.dstack([srgb,soft*255]),n=66)
    n=Image.fromarray(((v+1)*127.5).round().clip(0,255).astype('uint8')).quantize(52,dither=Image.Dither.NONE)
    base=center-V(width/2,-height/2,center[2])
    return base,ppu,color,n,z,soft

def wall_tile(m,ppu=138,cuts=12,extra=.15):
    beam=getattr(m,'carrier',None)
    if beam:
        from copy import copy
        m=copy(m)
        m.faces=m.faces[beam[0]:]
    a=Layers.raw(m)
    origin,ppu,img,n,z,alpha=bake_mask(a,ppu,extra=extra)
    # Oriented strips. Keep the field of visible texels inside the
    # projected silhouette plus a margin for the coarsest mips.
    vertical=img.width<img.height
    h,w=z.shape
    active=alpha>.087
    # Work in the major direction of the growth.
    span=h if vertical else w
    grid=np.rint(np.linspace(0.,span,cuts+1)).astype(int)
    extent=w if vertical else h
    mask=active if vertical else active.T
    depth=z if vertical else z.T
    rows=[]
    for j,y in enumerate(grid):
        i=grid[max(0,j-1)];k=grid[min(cuts,j+1)]
        keys=np.where(mask[i:k])
        if not len(keys[0]):
            rows.append([0,extent,.04])
            continue
        lo=max(0,keys[1].min()-4);hi=min(extent,keys[1].max()+5)
        q=np.median(depth[i:k][keys])
        rows.append([lo,hi,q])
    if beam:
        # The visible trunk keeps its own silhouette and bearing points.
        # Cutout trunks vanish in the coarsest mip levels.
        new=Image.new('RGBA',(w+12,h),'#ffffff')
        new.paste(img,(12,0))
        img=new
        new=Image.new('RGB',(w+12,h),(127,127,255))
        new.paste(n.convert('RGB'),(12,0))
        n=new.quantize(53,dither=Image.Dither.NONE)
    mesh=Surface(rough=.784,both=True,cut=True,paint=Pixels(img),normal=n,repeat=False,relief=.94)
    def line(j,t):
        v=grid[j];u=rows[j][t]
        return V(u,v) if vertical else V(v,u)
    for j in range(cuts):
        uv=[line(j,0),line(j,1),line(j+1,1),line(j+1,0)]
        p=[]
        for v,idx in zip(uv,[j,j,j+1,j+1]):
            p.append(origin+V(v[0]/ppu,-v[1]/ppu,rows[idx][2]))
        mesh.face(p,'ffffff',Z,uv=np.array(uv)+V(12 if beam else 0,0),norm=Z)
    if beam:
        ix,v,r,col=beam
        d=np.gradient(v,axis=0)
        across=np.cross(Z,d)
        across/=np.linalg.norm(across,axis=1)[:,None]
        a=v+1.134*across*r[:,None]
        b=v-1.134*across*r[:,None]
        for j in range(1,len(v)):
            mesh.face([a[j-1],a[j],b[j],b[j-1]],col,Z,smooth='vine')
    return mesh
