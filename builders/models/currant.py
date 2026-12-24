"""Fruited shortcrust. The cut edge and fork pricks are painted on one
atlas. Puff and the crushed layer of fruit show in silhouette on all sides.
"""
from rosette import *
from mortar import paste
import random

def shortcrust():
    n=192
    q=random.Random(114)
    rng=np.random.default_rng(84)
    y,x=np.mgrid[0:n,0:n]
    c=cloud(n,38,[(.52,.5),(.57,1.55),(.64,4),(.45,16)])
    f=cloud(n,289,[(.79,.21),(.31,2)])
    edge=np.maximum(abs(y-69)/63,abs(x-96)/85)
    col=rgb('e5a252')+(c[:,:,None]*rgb('190e0a')+f[:,:,None]*rgb('100b0d'))
    col-=ramp(edge,.81,1.)[:,:,None]*rgb('361d09')*.73
    grains=sugar((n,n),rng,3.77)
    col+=(rgb('fffad4')-col)*grains[:,:,None]
    hi=.118*f+.187*c+.367*grains
    rough=np.clip(.709+.062*f+.034*c,.42,.89)
    for row in range(3):
        for j in range(2):
            for tooth in range(4):
                u=42+j*77+tooth*10.2+row*2.414
                v=31+row*38.6+.52*tooth
                d=np.hypot((x-u)*1.1,y-v)
                spot=(1-ramp(d,1.55,3.64))*q.uniform(.731,.969)
                col+=(rgb('733415')-col)*spot[:,:,None]
                hi-=spot*1.244
    # Flaky crust on both edges, separated by currants and burnt juice.
    w=rng.normal(size=(n,n))
    l=gaussian_filter(w,(.35,6.13))*6
    cream0=rgb('f6cb8a')+((l+f)*19)[:,:,None]
    berries=np.zeros_like(f)
    gleam=np.zeros_like(f)
    shadows=np.zeros_like(f)
    for j in range(54):
        u=q.uniform(-5,196);v=q.uniform(157,173)
        dx=q.uniform(3,8.4);dy=q.uniform(2.1,5.5)
        r=(x-u)/dx
        s=(y-v)/dy
        b=np.clip(1.026-r*r-s*s+.047*f,0,1)
        g=1-ramp(np.hypot(r+.2,s+.48),0,.55)
        shadows=np.maximum(shadows,ramp(b,.01,.33)-ramp(b,.34,.76))
        berries=np.maximum(berries,b)
        gleam=np.maximum(gleam,g*b)
    patch=ramp(y+.238*l+f*.68,154,156)*(1-ramp(y+f*.81,174,177))
    filling=rgb('713926')*(1+.049*c+.062*f-.26*shadows)[:,:,None]
    filling+=(rgb('321f2a')-filling)*ramp(berries,.01,.8)[:,:,None]
    filling+=gleam[:,:,None]*rgb('fc9960')
    rim=c*.044+.037*l
    cream0+=(rgb('d08738')-cream0)*np.maximum(0,(.1*l+.13*f))[:,:,None]
    layered=cream0+(filling-cream0)*patch[:,:,None]
    col[y>=138]=layered[y>=138]
    hi[y>=138]=(.076*f+.148*l+(.73*berries-.24)*patch)[y>=138]
    rough[y>=138]=np.clip(.722+rim-.331*patch,.28,.84)[y>=138]
    return quantise(col),normals(hi*.001,.00077,.6,False),matte(rough[::2,::2])

def fruit(far=False):
    im,n,r=shortcrust()
    if far:
        n=r=None
        im=im.convert('RGB').resize((80,80),Image.Resampling.LANCZOS).quantize(104,dither=Image.Dither.NONE)
    m=Ground(paint=Pixels(im),rough=.761,normal=n,orm=r,repeat=False,relief=.837,ao=.011)
    # Build from twelve irregular points shared by every layer. Do not use
    # excess bevels along cut edges. Keep the pastry proud of the filling.
    points=[(-.958,-.966),(-.44,-.985),(.27,-.982),(.962,-1),
            (1,-.911),(.986,-.212),(.981,.657),(.988,.957),
            (.893,.983),(.479,1),(-.432,.978),(-.952,1),
            (-.993,.881),(-.986,.343),(-1,-.428),(-.986,-.934)]
    if far:points=points[::4]
    else:points=[p for i,p in enumerate(points) if i%4!=2]
    npts=len(points)
    q=random.Random(376)
    profiles=[(.98,0,185),(1,.026,145)] if far else [
       (.963,0,187),(1,.003,183),(.992,.0076,176),(.94,.0098,174),(.96,.0184,157),
       (1.013,.0213,154),(.992,.0283,146),(.931,.0298,143)]
    rows=[]
    for j,(s,y,t) in enumerate(profiles):
        p=[]
        for i,(x,z) in enumerate(points):
            a=q.uniform(-.00057,.00057);b=q.uniform(-.00083,.00083)
            h=y+q.uniform(-.000782,.00081) if y else 0
            p.append(V(.054*s*x+a,h,.037*s*z+b))
        rows.append(p)
    for i,p in enumerate(rows[0]):
        tri=[p,rows[0][i-1],O]
        m.face(tri,'ca7839',-Y,uv=[V(101+176*u[0],69+1457*u[2]) for u in tri])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(npts):
            k=(i+1)%npts
            side=i//3
            u0=11+(side*17)%24
            w=(152 if i%2==0 else 112) if far else 38
            if not far:
                u0+=sum(np.linalg.norm(a[j+1]-a[j])*1274 for j in range(side*3,i))
                w=np.linalg.norm(a[k]-a[i])*1274
                if u0+w>189:u0=189-w
            if far:u0=13
            b0,b1=profiles[j][2],profiles[j+1][2]
            uv=uvbox(u0,b1,w,b0-b1)
            shade='ead9c5' if j==4 else 'fff6ea'
            m.face([a[i],a[k],b[k],b[i]],shade,a[i]+a[k]-2*Y*a[i][1],uv,smooth=('side',j))
    centre=V(-.001,.0327,.003)
    b=rows[-1]
    inner=[mix(centre,p,.599)+Y*q.uniform(.0003,.0032) for p in b]
    for i,p in enumerate(b):
        k=(i+1)%npts
        shapes=[[centre,p,b[k]]] if far else [[centre,inner[i],inner[k]],[inner[i],p,b[k],inner[k]]]
        for poly in shapes:
            m.face(poly,'ffffff',Y,uv=[V(96+1548*u,69+1627*v) for u,y,v in poly],smooth='sugar')
    if far:
        for rec in m.faces:rec[2][:]*=80/192
    return m
def make(add):
    add('currant-slice','Currant slice','Food','shortcrust fruit currants pastry slice sugar bakery food dried fruit biscuit pudding travel station picnic crumb afternoon tea sweet',
        'A thick layer of currants between two uneven sheets of shortcrust. A palm-sized slice with a pricked and sugared top.',
        fruit,(34,27),states=[('distant','Distant','The cut layer and crust on a thin low-cost square.',lambda:fruit(True))])
