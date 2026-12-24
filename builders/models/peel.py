"""Thin oven-lip, ash blade, pierced paddle handle. The load plane extends
from 185 mm in front of the origin to 140 mm up the neck, 465 mm across.
"""
from pavers import cloud,ramp
from mesh import *
from colors import *
from finish import Pixels
from floors import quantise
from build import part
from shapely import Polygon,constrained_delaunay_triangles
from scipy.ndimage import gaussian_filter

def maple():
    n=224
    y,x=np.mgrid[0:n,0:n]+.5
    grain=cloud(n,764,[(.54,.61),(.47,1.69),(.34,4)])
    rng=np.random.default_rng(1321)
    f=gaussian_filter(rng.normal(size=(n,n)),(8,.67))
    f=f/f.std()
    dust=cloud(n,1672,[(.813,.51),(.51,1.4),(.63,3.3),(.49,7.42)])
    patina=ramp(np.maximum(abs(x-112)/107,abs(y-104)/112),.77,.987)
    scorch=1-ramp(y+grain*1.9+f*2,-3,44)
    lumen=1+.037*grain+.044*f-.082*patina-.371*scorch
    streak=.065*np.sin(.343*x+.21*f+.029*y)
    mid=(abs(x-112)+grain*.27<20.39)
    lumen+=streak+np.where(mid,.091,-.003)
    for gap in [48,91,132,173]:
        line=(x-gap)+f*.22
        lumen-=.238*np.exp(-(line/.74)**2)
        lumen+=.085*np.exp(-((line-1)/.75)**2)
    col=rgb('ca8847')*lumen[:,:,None]
    col-=(rgb('2f260d')*scorch[:,:,None])
    r=np.hypot((x-106)/81,(y-109)/59)
    flour=ramp(r+.087*dust,.534,.932)*(1-ramp(r+.114*dust,.993,1.392))
    flour*=np.clip(.35+.127*grain+.167*dust+.12*f,0,1)
    col+=(rgb('fff7d0')-col)*flour[:,:,None]
    # Additional strip on the right for the long handle.
    side=np.empty((n,32,3))
    side[:]=rgb('d29150')*(lumen[:,:32]*.47+.54)[:,:,None]
    for i in range(32):
        side[:,i]*=(1+.098*sin(i*.43+.37))
    return Pixels(quantise(np.hstack((col,side))))

def shovel():
    m=Mesh(paint=maple(),rough=.694,ao=.021)
    # Sections of the peel. Narrow the shoulders into the round grip.
    sections=[(-.252,.177,.001,.004),(-.244,.207,.001,.006),(-.218,.224,.0007,.016),
        (-.185,.2325,0,.0265),(.14,.2325,0,.0265),(.177,.222,0,.0265),
        (.201,.198,0,.0265),(.225,.117,.001,.0265),(.248,.057,.002,.0285),
        (.28,.028,.002,.031),(.345,.019,.001,.0355),(.65,.0179,.0002,.036),
        (1.239,.0169,0,.035),(1.431,.019,.0005,.0365)]
    last=None
    for i,(z,w,h,top) in enumerate(sections):
        b=min(.0028,(top-h)*.265) if i<9 else min(.0098,(top-h)*.277)
        band=[V(x,t+(h+top)/2,z) for x,t in rect(2*w,top-h,b)]
        if last is None:m.face(band,'562b1e',-Z,uv=[(112+a*451,9+t*900) for a,t,z in band])
        else:
            for j in range(8):
                ps=[last[j-1],last[j],band[j],band[j-1]]
                normal=np.mean(ps,axis=0)-V(0,(top+h)*.5,0)
                normal[2]=0
                if i<=9:
                    uv=[(112+x*451,103+z*384) for x,y,z in ps]
                    c=['bd8b6a','c9b797','ecc69a','d6a575','ffefce','ffffff','ffd59e','d5a67a'][j]
                else:
                    uv=[(240+x*361,7+(z-.28)*183) for x,y,z in ps]
                    c=['96653b','dfb789','efbb7e','d4a370','ffe8c2','f8e3be','f9dbae','ba804c'][j]
                m.face(ps,c,normal,uv=uv)
        last=band
    # Cut the suspension eye through a flat piece at the end of the grip.
    # Connect octagonal grip to a flat handle tab with a short full bevel.
    contour=[(-.022,1.449),(.022,1.449),(.022,1.503),(.016,1.515),(.007,1.52),(-.007,1.52),(-.017,1.514),(-.022,1.503)]
    hole=[(.0086*x,1.492+.0086*z) for x,z in circle(9)]
    tip=[V(x*.022,y,1.449) for y in [.006,.031] for x in [-1,1]]
    for j in range(8):
        # Join around the octagonal profile in XY.
        target=[0,1,1,3,3,2,2,0]
        ps=[last[j-1],last[j],tip[target[j]]]
        if target[j-1]!=target[j]:ps.append(tip[target[j-1]])
        hint=(last[j-1]+last[j])*.5-V(0,.0185,1.431)
        m.face(ps,'e8c491',hint,uv=[(238+x*423,83+y*692) for x,y,z in ps])
    for f in constrained_delaunay_triangles(Polygon(contour,holes=[hole])).geoms:
        for s,h in [(-1,.006),(1,.031)]:
            ps=list(f.exterior.coords)[:3]
            m.face([V(x,h,z) for x,z in ps],'fee4bb',s*Y,uv=[(240+x*489,44+(z-1.449)*636) for x,z in ps])
    for edge,s in [(contour,1),(hole,-1)]:
        for j,(x,z) in enumerate(edge):
            X0,z0=edge[j-1]
            if z==z0==1.449:continue
            ps=[V(X0,.006,z0),V(x,.006,z),V(x,.031,z),V(X0,.031,z0)]
            m.face(ps,'dcb57e' if s==1 else '764339',s*V(z-z0,0,X0-x),uv=uvbox(228,32,17,46))
    return m

def make(add):
    add('ash-peel','Long oven peel','Tools','bakery kitchen baker bread peel ash wooden paddle hand hole lifting oven shovel',
        'A taper at the hot end, a pierced handle at the other. Blade centre pivot. Load at Y 0.0265 m. The 17 mm eye is 1.492 m along +Z.',
        shovel,(52,49))
    add('hot-loaf','Bread out of the oven','Food','bakery peel oven bread wood lifting hot paddle loaf',
        'A fresh bloomer on the peel. Unload the bread by lifting it from the flat of the blade.',
        [part('ash-peel'),part('flour-bloomer',.004,.0265,-.025,-4.37)],(58,38))
