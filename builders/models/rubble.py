"""Weathered stonework for a sloping lane. Build one eight-course bed.
All maps are periodic, even where the mortar wanders. Keep a clear top
course for the raised coping. Original colours, noise and joint masks."""
from closework import Ground,Pixels,quantise,normals,fabric_orm
from pavers import ramp
from mesh import V,X,Y,Z,O,rgb,tint
from crossfall import FALL,RUN,RISE
from scipy.ndimage import gaussian_filter
from functools import lru_cache
from PIL import Image
import numpy as np
W=592
H=256
THICK=.244
CAP=6*RISE
BASE=5*RISE
ONE=W/4
PALETTE='cfa978 b09273 d1b389 c29968 c9a278 b38d65 e0c291 b59775 c19769 d4b37b c1a580 bb9d74'.split()
def field(seed,*scales):
    q=np.random.default_rng(seed)
    a=0.
    for s in scales:
        v=gaussian_filter(q.normal(size=(H,W)),s,mode='wrap')
        a+=v/max(1.e-9,v.std())
    return a/a.std()
def colour(a,b,u):return a+(b-a)*u[...,None]
def dist(x,y,r):
    u=r-x;v=r-y
    return r-np.hypot(np.maximum(u,0),np.maximum(v,0))-np.minimum(0,np.maximum(u,v))
@lru_cache(None)
def ashlar():
    yy,xx=np.mgrid[:H,:W]+.5
    q=np.random.default_rng(399)
    dust=field(621,.37,.713,1.14)
    pulp=field(17,.487,.8,2.3,4.1)
    pit=field(401,.69,1.17,1.83)
    shell=field(726,.72,2.16,4.48)
    wash=field(99,5.6,9.,37.,74.)
    seep=field(122,(32.,5.73),(6.389,.975),(65.,18.1))
    root=field(906,2.13,4.261,7.11,23.6,39.)
    trowel=field(922,(.772,5.8),(1.71,16.52),(.378,19.67))
    cracked=field(314,(1.75,1.17),(5.61,1.42),(.52,1.45))
    y=(yy+.391*dust+.352*pulp+.711*trowel+.325*wash)%H
    x=(xx+.324*dust+.419*shell+.527*cracked+.33*seep)%W
    # Irregular stretcher lengths. Corners are relieved individually,
    # not by narrowing all the blocks or trimming the texture tile.
    iy=np.floor(y/32.).astype(int)
    v=y%32.
    d0=np.minimum(v,32.-v)
    u=np.zeros_like(x);end=u.copy();rad=u.copy()
    tint0=np.zeros((*u.shape,3));rise=u.copy();tilt=u.copy()
    t=np.asarray([rgb(k)for k in PALETTE])
    for row,count in enumerate([4,7,6,8,7,6,7,7]):
        here=(iy==row)
        spans=q.uniform(.669,1.301,count)if row else np.ones(count)
        knots=np.r_[.0,spans.cumsum()/spans.sum()*W]
        phase=(q.uniform(.342,.521)if row%2 else q.uniform(.021,.179))*W/count if row else .0
        a=(x[here]+phase)%W
        i=np.clip(np.searchsorted(knots,a,'right')-1,0,count-1)
        lo=knots[i];hi=knots[i+1]
        end[here]=np.minimum(a-lo,hi-a)
        u[here]=(a-lo)/(hi-lo)
        tint0[here]=t[q.integers(len(t),size=count)][i]
        rad[here]=q.uniform(1.5,5.47,count)[i]
        rise[here]=q.uniform(.009,.016,count)[i]
        tilt[here]=q.uniform(-.0043,.0046,count)[i]
    chipped=ramp(-.616*pulp-.331*pit+.452*shell,1.27,2.317)
    d=dist(end,d0,rad)-chipped*2.87
    cover=ramp(d,.317,1.811)
    bevel=.671*ramp(d,.0,2.677)+.329*ramp(d,.633,6.67)
    powder=ramp(.647*wash+.519*root-.212*seep+.534*pit,.764,1.785)
    defects=ramp(-.679*pit+.229*shell-.355*cracked,1.143,2.263)
    iron=ramp(.592*shell+.641*pulp+.471*seep,1.353,2.684)
    buff=ramp(trowel*.537+pit*.39+.451*dust,1.037,1.929)
    crown=np.sin(np.pi*u)*np.sin(np.pi*v/32.)
    albedo=tint0*(.866+.127*bevel+.043*dust+.05*wash+.058*pulp+.034*trowel+.069*crown
                  -.126*chipped-.236*defects-.119*seep)[:,:,None]
    albedo+=V(33,27,13)*buff[:,:,None]+V(21,24,27)*powder[:,:,None]
    albedo=colour(albedo,rgb('8b5532'),iron*.52)
    bed=rgb('8e7c64')*(.856+.097*pulp+.113*trowel+.186*bevel)[:,:,None]
    green=ramp(.602*root+.374*seep+.37*shell+.33*dust+.667*(1.-cover),1.421,2.181)
    tone=colour(colour(bed,albedo,cover),rgb('606135')*(.813+.119*pit)[:,:,None],green)
    height=bevel*(rise+.00317*crown+tilt*(u-.5))+.00044*dust+.00038*pulp+.00054*trowel
    height+=-.00197*defects-.0011*chipped+.00039*shell+.00187*green
    dry=np.clip(.834-.076*bevel+.021*trowel+.071*pulp+.023*dust-.067*powder,.537,.956)
    occlusion=np.clip(.697+.311*bevel-.14*defects-.047*chipped,.527,1.)
    return quantise(tone),normals(height,(RUN/W+FALL/H)/2,.591),fabric_orm(dry,occlusion)
def material(l):
    a,n,r=ashlar()
    if l:
        size=[None,(296,128),(112,48)][l]
        a=a.convert('RGB').resize(size,Image.Resampling.LANCZOS).quantize(112 if l==1 else 59,dither=Image.Dither.NONE)
        n=r=None
    m=Ground(paint=Pixels(a),normal=n,orm=r,rough=.811,occlusion=r is not None,ao=.0)
    m.px=V(*a.size)
    return m
def pane(m,points,direction,tones,uv):
    m.face(points,tones,direction,uv=np.asarray(uv)*m.px)
def wall(l=0):
    # Two triangles across the full repeat, including all the joints.
    m=material(l)
    end=RUN/2.
    pane(m,[V(-end,0.,0.),V(end,0.,.0),V(end,-FALL,0.),V(-end,-FALL,.0)],
         Z,'ffffff',[(0,0),(1,0),(1,1),(0,1)])
    return m

def profile(l):
    # Cross section starts at the street-facing toe and goes up and
    # over the stone to the pavement. The broad, low peak sheds water.
    if l==2:
        return np.array([(.0,.0),(.0,BASE),(.0,CAP),(-THICK,CAP),(-THICK,BASE),(-THICK,.0)])
    p=[(.0,.0),(.0,BASE)]
    if l==0:
        p+=[(.012,BASE+.003),(.024,BASE+.018),(.024,CAP-.057),(.019,CAP-.041),(.008,CAP-.021)]
    else:p+=[(.023,BASE+.023),(.023,CAP-.027)]
    return np.array([*p,(-THICK*.5,CAP),*[(-THICK-z,y)for z,y in reversed(p)]])
def columns(l):
    # Keep the end sections at full dimensions to join the next bay.
    if l==2:return [(0.,.0),(1.,.0)]
    cuts=[(.0,.0)]
    for i in range(1,4):
        if not l:cuts.extend([(i/4.-.002,.0),(i/4.,1.),(i/4.+.002,.0)])
        else:cuts.append((i/4.,.0))
    return cuts+[(1.,.0)]
def guard(l=0):
    m=material(l)
    profile0=profile(l)
    path=columns(l)
    half=RUN/2.
    height=CAP
    nc=len(profile0)
    def pt(u,j,k):
        z,y=profile0[j]
        if y>BASE:
            z=-(THICK*.5)+(z+THICK*.5)*(1.-.029*k)
            y-=.0056*k
        return V(u*RUN-half,y,z)
    # Return the same material at the back. Retain the cap, side
    # cheeks and shadow line so a low camera can see the underside.
    def tint0(j):
        z,y=profile0[j]
        if y==.0:return rgb('a9a096')
        if y==BASE:return rgb('b3a69c')
        if y<BASE+.021:return rgb('937c68')
        if y>CAP-.033:return rgb('fff8e5')
        return rgb('e1d2bd')
    for i0,i1 in zip(path,path[1:]):
        u,d=i0;v,e=i1
        for j in range(nc):
            k=(j+1)%nc
            z,y=profile0[j];zz,h=profile0[k]
            direction=Z*(h-y)-Y*(zz-z)
            loop=[pt(u,j,d),pt(v,j,e),pt(v,k,e),pt(u,k,d)]
            tone=[tint(tint0(a),1.-.29*g)for a,g in [(j,d),(j,e),(k,e),(k,d)]]
            if min(y,h)==.0:
                tex=[((a[0]/RUN+.5)if h>y else(.5-a[0]/RUN),
                   (CAP-a[1])/FALL if h!=y else .055+.114*a[2])for a in loop]
            elif min(y,h)>=CAP-.033:
                # Use the unstained middle of one bed for the crown.
                tex=[((a[0]/RUN+.5),.0625+.338*(a[2]+THICK*.5))for a in loop]
            else:
                # Unfold the coping before cutting the V joints. Both
                # corners of a small bevel may be below the wall top
                # inside a cut, so derive V from the original profile.
                tex=[(a[0]/RUN+.5,.004+.118*(CAP-profile0[index,1])/(CAP-BASE))
                     for a,index in zip(loop,(j,j,k,k))]
            pane(m,loop,direction,tone,tex)
    for u in [.0,1.]:
        direction=X*(2.*u-1.)
        pivot=V((u-.5)*RUN,BASE+.077,-THICK*.5)
        for j in range(nc):
            k=(j+1)%nc
            p=[pt(u,j,0.),pt(u,k,0.),pivot]
            tex=[((a[2]+.661)/RUN,(CAP-a[1])/FALL)for a in p]
            pane(m,p,direction,[tint0(j),tint0(k),'fff2cf'],tex)
    return m
def make(add):
    for k,name,build,view,tags,desc in [
        ('terrace-face','Retaining wall in honey stone',wall,(24.,9.),'terrace bank retaining abutment cliff slope downhill terrain wall',
         'Upper edge centred at the pivot. Extends 2.928 m along X and 1.264 m down. Faces +Z. Repeat downwards and sideways. The buried back is open.'),
        ('hill-guard','Coped parapet for a steep street',guard,(-23.,22.),'guard parapet railing edge walkway hill alley drop wall coping balcony',
         'Centre the front toe over the retaining face, on the high pavement. The wall extends 244 mm behind the pivot and the coping sheds water on both sides. Length 2.928 m, height 948 mm.')]:
        add(k,name,'Materials' if k=='terrace-face' else 'Architecture','stone summer street ashlar masonry ochre limestone '+tags,desc,build,view,
            states=[('room','Street','Smaller colour sheet, with the same span.',lambda f=build:f(1)),
                    ('distant','Distant','A compact silhouette and a small, filtered colour map.',lambda f=build:f(2))],
            summary='One opaque draw. Irregular stretchers, pale mortar and moss in the joints share a repeating bed of stone.')
