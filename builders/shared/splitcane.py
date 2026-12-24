"""Hand cane, reed bindings and a rubbed edge. One repeating sheet with
openings in silhouette, a strand-by-strand tangent map and worn varnish.
Rods and woven panels can share a single cutout primitive.
"""
from mesh import *
from pavers import Ground,ramp,cloud,Pixels,normals,matte
from scipy.ndimage import gaussian_filter
from types import SimpleNamespace

PITCH=.000835
SIZE=512
REED=16
HEIGHT=32
# Along V all lanes tile. U of the woven first lane spans an odd number
# of repeats. Both front and back retain the same openings.
LEFT=24
RIGHT=312
# The UVs of the two rod lanes run from left to right around a pole.
LACQUER=(349,415)
BIND=(433,497)
def mask_image(a,alpha,colours=204):
    # A palette entry for space between the two strips. Carry the local
    # reed colour over the gap for stable texture filtering at a distance.
    img=Image.fromarray(a.round().clip(0,255).astype('uint8')).quantize(colours,dither=Image.Dither.NONE)
    u=np.array(img)
    u[alpha<.5]=colours
    out=Image.frombytes('P',img.size,u.tobytes())
    out.putpalette(img.getpalette()[:3*colours]+[89,54,33])
    out.info['transparency']=bytes([255]*colours+[0])
    return out
def halve(a):
    return a.reshape(256,2,256,2).mean((1,3))
@lru_cache(maxsize=4)
def maps():
    y,x=np.mgrid[:SIZE,:SIZE]+.5
    u=(x-LEFT)/REED
    v=y/(HEIGHT/2.)
    rng=np.random.default_rng(225531)
    tooth=rng.normal(0.,.83,u.shape)
    fibres=cloud(SIZE,89352,[(.442,.418),(.532,1.77),(.68,7.61)])
    broad=cloud(SIZE,57316,[(.474,3.2),(.36,7.43),(.513,29.)])
    def thread(d,seed):
        a=np.random.default_rng(seed).normal(size=u.shape)
        c=gaussian_filter(a,d,mode='wrap')
        return c/c.std()
    down=thread([14,.52],16)
    across=thread([.43,21],36)
    # The reed width wanders a little. Keep both sides of the cut matching.
    edge=np.sin(np.pi*np.clip((u%18.)/18.,0,1))**.29
    edge*=np.minimum(1.,np.abs(np.sin(tau*v/32.))*8.1)
    u=u+edge*(.029*broad+.012*across)
    v=v+edge*(.034*broad+.010*down)
    i=np.floor(u).astype(int)
    j=np.floor(v).astype(int)
    a=u-i-.5
    b=v-j-.5
    # Vertical stakes in pairs with a flatter narrow weft returning
    # around them. On alternate rows it passes in front of each stake.
    du=np.abs(a)-.126
    dv=abs(b)
    h=1-ramp(abs(du),.094,.134)
    k=1-ramp(dv,.294,.352)
    exposed=(i+j)%2==0
    high=np.where(exposed,k,1-h)
    darken=ramp(np.maximum(h,k),.01,1)
    white=np.cos(pi*du*4.08)*.5+.5
    rise=np.cos(pi*b*2.9)*.5+.5
    cool=(1.-np.cos(u*pi)*np.cos(v*pi))*.5
    dy=.16*np.cos(u*pi-pi*.5)*np.cos(v*pi-pi*.5)
    tu=.88+.23*white+.09*np.sin(i*345.14)+.043*down+.046*tooth+.061*fibres
    tv=.854+.086*rise+.071*np.cos(j*216.83)+.038*across+.045*tooth+.052*fibres
    stake=rgb('9f6336')*tu[:,:,None]
    weft=rgb('b2743d')*tv[:,:,None]
    color=stake+(weft-stake)*high[:,:,None]
    age=.147*broad+.041*fibres
    lum=.686+.238*darken+age+(2*high-1)*dy
    color*=(.126+.826*lum)[:,:,None]
    alpha=np.maximum(h,k)
    warp=.00073*white+.00087*h-.00118*dy*4.
    weft=.00031*rise+.00072*k+.00122*dy*4.
    relief=warp+(weft-warp)*high
    relief+=.000119*fibres+.000097*(down*(1-high)+across*high)+.000051*tooth
    ao=.543+.401*darken+np.abs(dy)*.41
    shine=.518-.045*down+.044*tooth+.081*broad-.035*rise
    # Dark heartwood exposed at the feet. The longitudinal fibres and
    # the vine wrapped around each corner are distinct UV options.
    def patch(mask,base,l,z,f):
        color[mask]=(rgb(base)*l[:,:,None])[mask]
        relief[mask]=z[mask]
        alpha[mask]=1.
        ao[mask]=.952
        shine[mask]=f[mask]
    t=(x-349)/66
    veins=np.cos(55*t+.0073*y+.53*broad)
    joints=np.abs((y-183+2.73*broad)%256.-128.)
    rings=np.exp(-(joints/3.14)**2)
    dark=np.exp(-(joints/1.))*.4
    patch(x>=333,'7f4a2c',1.+.067*down+.079*broad+.054*veins-.23*rings-dark+.063*fibres,
          .000337*rings-.000361*dark+.000061*down+.00012*veins+.000091*fibres,
          .389+.063*down+.081*tooth+.035*broad)
    lane=(x-433)/64
    q=y/8.-lane+.061*broad
    delta=q-np.floor(q)
    reed=ramp(np.sin(pi*delta),.07,.58)
    vein=np.sin(95.*lane+3.*delta)
    strap=np.exp(-((lane-.52)/.09)**2)
    patch(x>=424,'935d32',.51+.512*reed+.037*vein+.081*across+.108*broad+.067*tooth+.143*strap,
          .00034*reed+.00062*np.sin(pi*delta)+.00008*across+.000151*strap,
          .511-.074*reed+.043*fibres+.04*down)
    patch((x<15)&(y<15),'ffffff',np.ones_like(x),np.zeros_like(x),np.full_like(x,.51))
    n=normals(relief,PITCH,.74)
    mask=matte(np.round(halve(shine)*19.)/19.,np.round(halve(ao)*21.)/21.)
    return color,alpha,n,mask
@lru_cache(maxsize=4)
def skin(level):
    c,a,n,r=maps()
    if level==0:return Pixels(mask_image(c,a)),n,r
    if level==1:
        mid=np.stack([halve(f) for f in c.transpose(2,0,1)],-1)
        return Pixels(mask_image(mid,halve(a),104)),None,None
    img=Image.fromarray(c.clip(0,255).astype('uint8')).resize((128,128),Image.Resampling.LANCZOS).quantize(75,dither=Image.Dither.NONE)
    return Pixels(img),None,None

class Cane(Ground):
    def __init__(self,level=0):
        self.level=level
        self.unit=1./(2**level)
        a,n,o=skin(level)
        super().__init__(paint=a,rough=.543,cut=level<2,both=True,normal=n,orm=o,relief=.81,occlusion=level==0,ao=[.076,.051,0][level])
    def arrays(self):
        p,n,c,uv,f=super().arrays()
        # The wide panels only have vertices at their boundaries. Avoid
        # smearing the occlusion from the rail across the entire seat.
        keep=(uv[:,0]/self.unit<320)&(uv[:,0]/self.unit>17)
        a=c[keep,:3].astype(float)
        c[keep,:3]=np.rint(216.+a*(39./255)).astype('u1')
        return p,n,c,uv,f
    def face(self,*a,uv=None,**kw):
        if uv is not None:uv=np.array(uv)*self.unit
        else:uv=np.tile([6.*self.unit,6.*self.unit],(len(a[0]),1))
        super().face(*a,uv=uv,**kw)
    def pole(self,points,radius,n=8,*,start=True,end=True,hint=Z,c='ffffff',wrap=False,phase=0,ratio=1,tube=None):
        # Parallel transport the seam along the rod. A marked station can
        # switch from polished cane to a band of narrow lashing.
        p=np.asarray(points)
        d=np.diff(p,axis=0)
        lens=np.linalg.norm(d,axis=1)
        assert np.all(lens>.0001)
        axis=d/lens[:,None]
        path=np.r_[0,np.cumsum(lens)]
        total=len(p)
        if np.ndim(radius)==0:radius=[radius]*total
        if isinstance(c,str):c=[c]*total
        if isinstance(wrap,(bool,int)):wrap=[wrap]*(total-1)
        assert len(radius)==len(c)==total and len(wrap)==total-1
        hint=np.asarray(hint)
        if np.linalg.norm(np.cross(axis[0],hint))<.00001:hint=X if abs(axis[0,0])<.7 else Y
        right=unit(hint-axis[0]*(axis[0]@hint))
        angles=np.arange(n+1)*tau/n
        rows=[]
        for i,q in enumerate(p):
            t=unit(axis[max(0,i-1)]+axis[min(total-2,i)])
            depth=unit(np.cross(t,right));right=unit(np.cross(depth,t))
            sec=right*np.cos(angles)[:,None]+depth*np.sin(angles)[:,None]*ratio
            rows.append(q+radius[i]*sec)
        def cap(row,direction,tone):
            # Solid ends in the stock lane, clear of openings in the cane.
            self.face(row[:-1],tone,direction,uv=[(381,111)]*n)
        if start:cap(rows[0],-axis[0],c[0])
        if end:cap(rows[-1],axis[-1],c[-1])
        g=object()
        for i in range(total-1):
            u0,u1=BIND if wrap[i] else LACQUER
            v0,v1=path[i:i+2]/PITCH+phase
            uv=np.linspace(u0,u1,n+1)
            for j in range(n):
                s,t=uv[j:j+2]
                pts=[rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]]
                self.face(pts,[c[i]]*2+[c[i+1]]*2,uv=[[s,v0],[t,v0],[t,v1],[s,v1]],smooth=g)
    def bar(self,a,b,r,n=7,**kw):
        self.pole([a,b],r,n,**kw)
    def bay(self,a,b,c,d,span=None,width=None,tone='ffffff',*,offset=0):
        # a to b follows V. a to d follows U. Split only to restart a full
        # 18-cell repeat of U. The two-sided cutout has no overlapping faces.
        if width is None:width=.5*(np.linalg.norm(d-a)+np.linalg.norm(c-b))
        if span is None:span=.5*(np.linalg.norm(b-a)+np.linalg.norm(c-d))
        pitch=PITCH*(1.41 if self.level==2 else 1.)
        bands=max(1,math.ceil(width/((RIGHT-LEFT)*pitch)))
        for i in range(bands):
            t=i/bands
            h=(i+1)/bands
            pts=[mix(a,d,t),mix(b,c,t),mix(b,c,h),mix(a,d,h)]
            s=LEFT;u=s+width/bands/pitch
            low=offset/pitch;high=(offset+span)/pitch
            uv=np.array([[s,low],[s,high],[u,high],[u,low]])
            self.face(pts,tone,uv=uv)
