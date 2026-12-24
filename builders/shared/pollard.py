"""Weathered ash, kiln side. Dimensions are millimetres.
The deep break below a branch knot is cut in the bark. On the top
the annual rings wander around two unequal hearts and split into
dark checks near the ends. Scratches take a little fresh colour.
Only the light catching them comes from the world.
"""
from hearthgrain import field,step,grade,low
from finish import Pixels,normals,Surface
from mesh import Mesh,V
from PIL import Image
from math import cos,sin,tau,pi
import numpy as np
from functools import lru_cache
from scipy.ndimage import map_coordinates,gaussian_filter
SIZE=[512,128,32]
H=570.
U=125.
# Separate the strip at the back from the cap below. Both charts
# have padding. Y in the chart is down.
def side(r):
    w,h=512,238
    y,x=np.mgrid[:h,:w]+.5
    a=(x-7.)/498.
    t=(y-8.)/222.
    # Furrows in the bark are long and narrow with short broken
    # cross grain, slipping to one side of a knot in the cambium.
    shift=field(x,(24.,4.),r)*1.269+field(x,(8.,1.86),r)*.92
    vital=field(x,(2.06,2.27),r)
    rolled=x+shift+vital*.361
    crease=x*0.
    knot=x*0.
    for u,v,b in [(.278,.225,1.),(.571,.631,.91),(.864,.469,1.28)]:
        du=(a-u)*64./b;dv=(t-v)*23./b
        size=np.hypot(du,dv)
        branch=du*np.exp(-.511*size*size)
        rolled+=13.3*branch
        knot+=np.exp(-size*size*1.7)
        crease+=np.exp(-29.*(size-1.)**2)*(.61+.328*np.sin(du*2.137))
    def noise(pair):
        arr=field(x,pair,r)
        return map_coordinates(arr,(y,rolled),order=1,mode='grid-wrap')
    beam=noise((17.49,2.04))
    shade=noise((28.4,5.91))
    reach=noise((4.159,.817))
    crimp=noise((3.693,.436))
    grain=field(x,.363,r)
    check=step((-beam-.28*reach-.339*vital-.638)*2.32)
    broken=step((-reach-.324*grain-.519)*1.86)
    split=step((crimp+.431*reach+.326*grain-1.419)*1.79)
    fleck=field(x,(1.38,1.46),r)
    lichen=step((fleck*.777+shade*.737+grain*.258+vital*.43-1.223)*1.679)
    dye=.571+shade*.049+beam*.053+reach*.031+grain*.048+crimp*.033
    dye-=.248*check+.106*broken+.31*knot+.293*crease+.102*split
    dye-=.053*step((t-.628)*3.127)
    tone=grade(dye,['231912','3b2c23','5a4432','836954','917767','c6ad8e','e5d9c1'],[.079,.201,.329,.511,.59,.741,.921])
    grey=np.dstack((174.+12.3*grain,167.+15.4*grain,137.+11.5*grain))
    tone=tone*(1.-.87*lichen[:,:,None])+grey*.87*lichen[:,:,None]
    ridge=beam*1.813+grain*.427+.531*reach-3.916*check-1.117*broken-3.584*knot-2.86*crease-.897*split+.45*lichen
    return tone,ridge
def end(r):
    y,x=np.mgrid[:274,:512]+.5
    a=(x-256.)/.507
    b=(y-137.)/.507
    u=a-6.-13.*np.sin(.0057*b)+.723*np.sin(.061*b)
    v=b+13.5+9.*np.sin(.011*a)+.302*np.sin(.039*a)
    rho=np.hypot(u,v*.982)
    t=np.arctan2(v,u)
    fibre=field(x,(1.578,.442),r)
    patch=field(x,(22.1,9.947),r)
    grain=field(x,.343,r)
    earth=field(x,(2.773,3.014),r)
    ring=rho*(1.+.014*np.sin(3.*t-.419)+.021*np.cos(5.*t+.183))
    ring+=1.265*np.sin(.052*rho)+.714*np.sin(.147*u+.062*v)
    ring+=.501*np.sin(.043*v+.044*u)+.521*earth
    growth=ring*.171+.171*np.sin(.353*ring)
    late=np.cos(tau*growth)
    rays=.34*np.sin(191.*t+.16*ring)+.373*np.sin(289.*t)
    pores=np.exp(-(late-.94)**2*2.379)
    crush=step((rho-135.)*.015)
    checks=x*.0
    for angle,start,diam in zip(
       [-3.084,-2.813,-2.418,-1.781,-1.422,-1.131,-.381,.397,.732,1.493,1.892,2.591,2.833],
       [102.,172.,89.,146.,35.,94.,142.,104.,164.,36.,131.,119.,94.],
       [1.248,2.4,2.61,1.941,3.,1.182,1.4,2.871,1.188,1.497,1.153,1.686,2.091]):
        move=np.maximum(rho-start,.0)
        off=rho*np.sin(t-angle)+.774*np.sin(move*.072)+1.415*np.sin(move*.241+angle)
        line=np.exp(-(off/(diam+.01*move))**2)
        checks+=line*step(move*.037)*step(np.cos(t-angle))
    # Incisions are made with the edge most often parallel to Z.
    scrape=x*.0
    for j in range(53):
        yaw=r.normal(.017,.43)
        x0,z0=r.uniform(-158.,119.),r.uniform(-108.,109.)
        s=(a-x0)*cos(yaw)-(b-z0)*sin(yaw)
        length=(a-x0)*sin(yaw)+(b-z0)*cos(yaw)
        wid=r.uniform(1.1,2.19)
        k=r.uniform(.127,.917)*step((r.uniform(18.,65.)-abs(length))*.091)
        scrape+=(np.exp(-(s/wid)**2)-.591*np.exp(-((s-2.884)/wid)**2))*k
    tint=.698-.061*pores-.026*late+.026*rays+.038*grain+.017*fibre+.023*patch+.023*earth
    tint+=.066*crush-.054*step((rho-192.)*.166)-.524*checks-.268*scrape
    tone=grade(tint,['3d2820','764d32','926440','b2875e','d6ad7e','eed2a5','f6e0c4'],[.147,.314,.493,.609,.711,.816,.947])
    height=-.163*pores+.141*grain-2.177*checks-1.072*scrape
    return tone,height
@lru_cache
def maps(l):
    r=np.random.default_rng(45412)
    c1,h1=side(r)
    c2,h2=end(r)
    colour=Image.fromarray(np.vstack([c1,c2]).round().clip(0,255).astype('u1'))
    if l:colour=colour.resize((SIZE[l],)*2,Image.Resampling.LANCZOS)
    tooth=None
    if not l:
        relief=np.vstack([h1*.721,h2*1.47])
        tooth=normals(relief,2.453,.483,False).convert('RGB')
        tooth=tooth.resize((256,256),Image.Resampling.LANCZOS).quantize(91,dither=Image.Dither.NONE)
    return colour.quantize([121,74,32][l],dither=Image.Dither.NONE),tooth
def blank(l):
    if l==2:return Mesh(rough=.749)
    ink,bump=maps(l)
    return Surface(rough=.756,normal=bump,paint=Pixels(ink),repeat=False,relief=1.07)
def cap(p,l):
    return V(256.+p[0]*.507,375.+p[2]*.507)*(SIZE[l]/512.)
def rind(u,p,l):
    return V(7.+498.*u,8.+222.*(1.-p[1]/H))*(SIZE[l]/512.)
