"""Honey-glazed flower buns. The split in the crust is silhouette geometry.
Sugar, tiny vesicles, crumb tears and glaze are three compact, co-located maps.
"""
from pavers import Ground,cloud,ramp
from mesh import *
from colors import *
from finish import Pixels,normals,matte
from floors import quantise
from build import part
from scipy.ndimage import gaussian_filter
from PIL import ImageFilter

def sugar(shape,rng,t=1):
    h,w=shape
    seeds=rng.random((h,w))
    grains=(seeds**(140/t))
    return np.clip(gaussian_filter(grains,.693)*6.81-.169,0,1)

def grainmap(n=192):
    v,u=(np.mgrid[:n,:n]+.5-n/2)/(.47*n)
    theta=np.arctan2(v,u)
    r=np.hypot(v,u)
    field=cloud(n,11,[(.33,11),(.45,4),(.41,1.5),(.4,.43)])
    fine=cloud(n,15,[(.4,1.5),(.71,.29),(.17,.48)])
    q=np.random.default_rng(317)
    sep=abs(np.sin(3*(theta+.594*r**.96)))
    k=ramp(r,.06,.26)*(1-ramp(r,.69,.95))
    incision=np.clip(1-sep*3.7+field*.067+fine*.054,0,1)*k
    seams=np.clip(1-abs(sep-.26)*5+field*.121+fine*.133,0,1)*k
    burn=.242+.169*ramp(r,.13,.4)+.24*(1-ramp(r,.53,.81))+.11*field+.065*fine
    burn+=.17*sep*(1-ramp(r,.54,.92))-.47*incision-.183*seams
    burn-=.39*(1-ramp(r,.058,.164))
    burn=np.clip(burn,0,1)
    honey=rgb('ffce6c')*(1-burn[:,:,None])+rgb('8e3315')*burn[:,:,None]
    a=honey+rgb('310c00')*(np.sin(burn*pi)**1.4)[:,:,None]
    a+=(rgb('f9da94')-a)*seams[:,:,None]*.68
    a+=(rgb('542216')-a)*incision[:,:,None]**2*.63
    # Blisters and burnt speckles gather on exposed folds.
    blisters=ramp(fine+.5*field,1.56,2.037)*ramp(1-r,.08,.41)
    a+=(rgb('732611')-a)*blisters[:,:,None]*.586
    sugar0=np.clip(sugar((n,n),q,2.246)*(1-ramp(r,.078,.839))*(1.093-.347*field),0,1)
    sugar0=np.maximum(sugar0, ramp(1-r,.886,.916)*.286*(1+field*.29))
    sugar0=np.maximum(sugar0, np.minimum(1,sugar((n,n),q,.89)*2.14)*(1-ramp(r,.21,.634)))
    a+=(rgb('fff9d5')-a)*sugar0[:,:,None]
    rough=np.clip(.389+.059*field+.052*fine+.188*incision+.15*ramp(r,.48,.87)+.23*sugar0,.261,.837)
    height=.101*field+.056*fine-.321*incision+.113*seams+.52*sugar0-.167*blisters
    a[:26,:26,:]=rgb('bd6d31')*(1+.078*field[:26,:26,None])
    col=quantise(a)
    nmap=normals(height*.001,.00114,.36,False)
    orm=matte(np.round(rough.reshape(n//2,2,n//2,2).mean((1,3))*31)/31)
    return col,nmap,orm

def bun(far=False):
    im,nmap,orm=grainmap()
    if far:
        im=im.convert('RGB').resize((96,96),Image.Resampling.LANCZOS).quantize(112,dither=Image.Dither.NONE)
        nmap=orm=None
    m=Ground(paint=Pixels(im),normal=nmap,orm=orm,repeat=False,rough=.556,ao=.016,relief=.91)
    # Six folded petals around an indented middle. The helical seam drifts
    # toward the heel. UV angle follows that drift.
    n=18 if far else 30
    sections=[(.25,.49,.063,.006,.009),(.61,.97,.041,.015,.003),(.818,1,.017,.004,.003),(.95,.816,0,0,0)] if far else [
      (.233,.468,.064,.009,.006),(.369,.749,.066,.014,.005),
      (.5,.959,.054,.021,.005),(.622,1.008,.038,.019,.002),(.756,.996,.018,.006,0),
      (.864,.938,.006,.002,0),(.963,.799,0,0,0)]
    crown=V(.001,.052,-.001)
    radius=.071
    rings=[]
    for v,k,h,d,w in sections:
        row=[]
        for i in range(n):
            a=i*tau/n
            if far:a+=(.044 if i%3==1 else -.044 if i%3==2 else 0)
            sep=abs(sin(3*a))
            pinch=(1-sep)**1.287
            t=a-.594*v**.96
            r=(radius*k-d*.58*pinch)*(1+.024*sin(a*4+.59)+.033*cos(a+.23)*k)
            y=h+(.0014*sin(5*a+.8)+.0019*sin(4*a)+.00065*cos(2*t))*min(1,h/.014)-pinch*d
            if h==0:y=0
            x=r*cos(t)*1.051+.001*(1-k)
            z=r*sin(t)*.967-.001*(1-k)
            uv=im.width*(.5+.47*v*V(cos(t),sin(t)))
            row.append((V(x,y,z),uv,tint('fffdfa',1-(.38 if far else .28)*pinch*min(d/.012,1))))
        rings.append(row)
    for j,b in enumerate(rings):
        for i in range(n):
            k=(i+1)%n
            if j:
                a=rings[j-1]
                ps=[a[i],a[k],b[k],b[i]]
            else:ps=[(crown,V(im.width/2,im.height/2),cream),b[k],b[i]]
            pos,uv,c=zip(*ps)
            m.face(pos,c,uv=uv,smooth='oven')
    # Shallow heel with a real flat base. Use smooth radial UVs on the underside.
    for i in range(n):
        a,b=rings[-1][i-1],rings[-1][i]
        m.face([a[0],b[0],O],'e8d7c2',-Y,uv=[(V(x,z)*.684+.068)*im.width for x,y,z in [a[0],b[0],O]])
    return m
def make(add):
    add('rosette-bun','Sugar-dusted flower bun','Food','glazed pastry bread bun brioche petals bakery breakfast roll tear sugar oven rosette picnic confectionery',
        'Six twisting folds with a sugar hollow at the centre. Set the flat baked heel on a plate. A 15 cm bun for a counter or breakfast tray.',
        bun,(23,35),states=[('distant','Distant','A lighter six-part roll for a shelf or tray.',lambda:bun(True))],
        summary='Painted honey crust, tangent-space bubbles and a separate glaze roughness map.')
