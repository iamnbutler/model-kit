"""A torn, floury oven bloom. The slash lips are part of a continuous
surface. Use more longitudinal samples over the crown than underneath.
"""
from pavers import Ground,cloud,ramp
from finish import Pixels,normals,matte
from floors import quantise
from mesh import *
from colors import *
from scipy.ndimage import map_coordinates

scores=[(-.601,.131,1.092,-.062),(-.217,.148,1.211,.046),(.203,.141,1.234,-.022),(.59,.122,1.103,.035)]
def dv(x):
    return np.maximum(0,1-np.abs(x)**3.07)**.483
cap=.923
def dust(n=196):
    ys=n*9//7
    v,u=np.mgrid[0:ys,0:n]+.5
    x=np.clip((u/n-.5)*1.922,-1,1)
    a=(v/ys-.5)*6.443/np.maximum(.041,dv(x))
    def noise(seed,scales):return cloud(ys,seed,scales)[:,:n]
    c=noise(615,[(.63,.76),(.42,1.64),(.54,3.49),(.26,6.7)])
    fine=noise(616,[(.89,.22),(.29,1.1)])
    hue=noise(697,[(.62,6.4),(.48,16.4)])
    reach=mix(ramp(abs(a),.421,1.816),.77,ramp(abs(x),.731,.984))
    oven=np.clip(.677-.36*reach+.143*c+.084*hue+.041*fine+.269*ramp(abs(a),1.759,2.28)*(1-ramp(abs(x),.832,.972)),.012,.984)
    crust=rgb('fbaa44')+(rgb('842c12')-rgb('fbaa44'))*oven[:,:,None]
    crust+=(np.sin(pi*oven))[:,:,None]*rgb('21170b')
    h=.136*c+.065*fine+.051*hue
    rough=.528+.123*reach+.063*c+.056*fine
    floured=.749*(1-ramp(abs(x),.804,.963))*(1-ramp(abs(a),.54,1.864))
    bake=0.
    for x0,w,l,o in scores:
        t=(x-x0)/w+.034*fine+.081*c
        q=((a-o)/l)+.016*fine+.032*c
        qa=np.sqrt(np.maximum(0,1-q*q))
        d=np.hypot(t,q)
        inner=1-ramp(d,.668,.875)
        pale=(1-ramp(d,.7,.975))*(1-ramp(.04-t,-.124,.67))
        ins=1-ramp(np.hypot(t+.334*qa,q*.922),.125,.39)
        edge=1-ramp(abs(t+.809*qa),.05,.355)
        edge*=1-ramp(abs(q),.8,1.)
        crumb=rgb('e7943b')+rgb('190f0b')*(.54*fine+.58*c)[:,:,None]
        crust+=(crumb-crust)*inner[:,:,None]
        crust+=(rgb('fed57c')-crust)*pale[:,:,None]*.87
        crust+=(rgb('331516')-crust)*ins[:,:,None]*.91
        crust+=(rgb('732317')-crust)*edge[:,:,None]*.731
        h+=.395*edge-1.14*ins+.241*(c+fine)*inner
        rough+=.14*inner
        floured*=ramp(d,.733,1.34)
        bake+=inner
    # A dry dusting pooled along the skin, leaving darker islands of crust.
    flour=noise(618,[(.76,.26),(.51,2.137),(.76,6.96),(.32,13.23)])
    mist=ramp(flour+.111*hue+.25*c,-.618,.997)*floured
    flakes=ramp(fine+c*.35,1.645,2.63)*(1-np.clip(bake,0,1))
    mist=np.maximum(mist,flakes*.873)
    crust+=(rgb('ffe7b5')-crust)*mist[:,:,None]
    h+=.24*mist
    rough+=.213*mist
    # The only seam now runs down the centre of the pressed heel.
    t=ramp(abs(a),2.12,pi)*(1-ramp(abs(x),.806,.994))
    bottom=rgb('a85829')+rgb('150c07')*(.51*c+.375*fine)[:,:,None]
    crust+=(bottom-crust)*t[:,:,None]
    # Make a short continuation over the heel seam in the source image.
    # Both sides of that seam now sample a common, mirrored grain.
    edge=ramp(abs(a),2.22,2.82)
    def even(t):
        mask=.5*edge
        if t.ndim>2:mask=mask[:,:,None]
        return t+(t[::-1]-t)*mask
    crust,h,rough=map(even,(crust,h,rough))
    # Pack two end disks in the free space beyond the upper corners.
    # Give the last 15 mm at each end a continuous, planar texture.
    total=n+60
    t,s=np.mgrid[0:ys,0:60]+.5
    xz=(s-30)/24.31
    y=(np.where(t<ys/2,33,ys-33)-t)/24.31
    theta=np.arctan2(xz,y)
    r=np.hypot(xz,y)
    by=np.where(t<ys/2,-cap,cap)
    mapx=(.5+by/1.922)*n-.5
    mapy=(.5+theta*dv(cap)/6.443)*ys-.5
    def ring(data):
        if data.ndim==3:return np.stack([ring(x) for x in data.transpose(2,0,1)],axis=-1)
        return map_coordinates(data,[mapy,mapx],order=1,mode='nearest')
    fade=ramp(r,.54,.965)
    grain=cloud(ys,667,[(.55,.86),(.63,2.45),(.61,4.731),(.42,.18)])[:,:60]
    end=rgb('e09846')+rgb('150f0d')*grain[:,:,None]
    end+=(rgb('ffebc7')-end)*ramp(grain,1.31,1.94)[:,:,None]*.722
    end+=(ring(crust)-end)*fade[:,:,None]
    ends=.16*grain
    ends+=(ring(h)-ends)*fade
    sheen=.684+.061*grain
    sheen+=(ring(rough)-sheen)*fade
    # Fill areas outside the two islands with constants. Keep a border at mip levels.
    empty=(r>1.264)
    end[empty]=rgb('d4873e');ends[empty]=0;sheen[empty]=.71
    crust=np.hstack((crust,end))
    h=np.hstack((h,ends))
    rough=np.hstack((rough,sheen))
    n=total
    return quantise(crust),normals(h*.001,.0016,.316,False),matte(np.round(np.clip(rough,.32,.91).reshape(-1,2,n//2,2).mean((1,3))*31)/31)

def bloomer(far=False):
    tex,normal,orm=dust()
    if far:
        normal=orm=None
        tex=tex.convert('RGB').resize((112,110),Image.Resampling.LANCZOS).quantize(112,dither=Image.Dither.NONE)
    m=Ground(paint=Pixels(tex),normal=normal,orm=orm,repeat=False,ao=.027,rough=.686,relief=.963)
    def pt(x,a):
        uv=V(tex.width*196/256*(.5+x/1.922),tex.height*(.5+a*dv(x)/6.443))
        if abs(x)==1:return V(.191*x,.054+(.001 if x>0 else 0),0),V(0,a),'fff4e4',x,a
        r=(1-abs(x)**3.07)**.483
        bulge=0.
        for x0,w,l,o in scores:
            s=min(1,abs((a-o)/l))
            f=1-s**1.6
            u=(x-x0)/w
            bulge+=f*(.0067*math.exp(-((u+.786)/.281)**2)-.0172*math.exp(-((u+.291)/.34)**2)-.0045*math.exp(-((u-.216)/.49)**2))
        ripple=.00128*sin(13*x+3*a)+.00109*cos(4*x-5*a)
        z=(r*.0985*(1-.043*cos(a))+bulge+ripple)*sin(a)+r*.0031*sin(3.2*x+.982)
        y=.054+(.0855*r+bulge+ripple)*cos(a)-.0012*x
        if abs(a)>2.306:y=max(0,.054-.075*r)
        if abs(a)>3.1:
            y=max(0,.054-.087*r)
            z=.0031*r*sin(3.2*x+.982)
            ripple=0
        if abs(a)>2.06 and y<.002:y=0
        y=max(0,y)
        # Lean the scoring across the dough. Fade near the ends for a round heel.
        xx=.191*x+.0241*sin(a)*(1-x*x)+.0011*r*sin(3*a-6*x)
        if abs(a)>3.1:xx=.191*x-.0011*r*sin(6*x)
        return V(xx,y,z),uv,tint('fffefa',.994+.019*sin(x*6+.11*a)),x,a
    def row(a):
        if far:
            vals=[-.923,-.688,-.372,-.029,.341,.658,.923]
        else:
            vals=[-.982,-.923,-.805,-.607,-.396,-.03,.398,.633,.818,.923,.977]
            if abs(a)<1.28:
                vals=[-.982,-.923,-.801,-.4,-.013,.394,.801,.923,.982]
                for x,w,l,o in scores:
                    offsets=(-1.03,-.73,-.274,.39,.93) if abs(a)<.85 else (-.785,-.231,.72)
                    vals.extend(x+u*w for u in offsets)
        return [(-1,pt(-1,a)),*[(x,pt(x,a)) for x in sorted(vals)],(1,pt(1,a))]
    def face(a,b,c,key):
        p,u,k,x,angle=zip(a,b,c)
        if min(x)>=cap or max(x)<=-cap:
            u=[V((226+24.31*dv(x0)/dv(cap)*sin(t))/256*tex.width,
                  ((33 if x0<0 else 219)-24.31*dv(x0)/dv(cap)*cos(t))/252*tex.height)
                  for x0,t in zip(x,angle)]
        m.face(p,k,uv=u,smooth=key)
    def band(a,b,key='crumb'):
        i=j=0
        while i<len(a)-1 or j<len(b)-1:
            left=a[i+1][0] if i+1<len(a) else 2
            right=b[j+1][0] if j+1<len(b) else 2
            # Start and finish with one shared tip per wedge.
            if left<=right:
                if i or j:face(a[i][1],b[j][1],a[i+1][1],key)
                i+=1
            else:
                if right!=1:face(a[i][1],b[j][1],b[j+1][1],key)
                j+=1
    angles=[.698,1.471,1.998,2.414,pi] if far else [.355,.706,1.018,1.319,1.672,1.989,2.171,2.414,pi]
    rows=[row(a) for a in [-q for q in angles[::-1]]+[0]+angles]
    for a,b in zip(rows,rows[1:]):band(a,b)
    return m

def make(add):
    add('flour-bloomer','Flour-dusted bloomer','Food','bread bakery roll loaf wheat fresh flour scored sourdough crust bloomer oven cut',
        'Four open slashes across a 38 cm hand-shaped loaf. Rest on the heel, long axis along X.',
        bloomer,(23,28),summary='Crisp, lifted score lips and a powdery crust. More geometry over the top of the loaf than at the heel.',
        states=[('distant','Distant','Keeps the four baked slashes on a simpler rounded hull.',lambda:bloomer(True))])
