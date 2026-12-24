"""Single chart for the iron and wood. Marks across the heel of the
poll, a light bevel, the rubbed end of the handle and a thin dark
collar below the eye. All pixels come from these functions.
"""
from mesh import V,Mesh
from finish import Surface,Pixels,matte,normals
from hearthgrain import field,step,grade
from math import sin,cos,tau
import numpy as np
from PIL import Image
from functools import lru_cache
from scipy.ndimage import map_coordinates
SIZE=[256,96,32]
def wood(r):
    y,x=np.mgrid[:91,:256]+.5
    shape=field(x,(4.091,18.2),r)
    long=field(x,(.646,8.226),r)
    grain=field(x,.442,r)
    t=(y-4.)/83.
    d=(x-18.)/222.
    v=y+shape*1.264+2.416*np.sin(x*.0724+np.sin(t*8.821))
    v+=1.237*np.cos(d*1.115+t*9.455)+.261*long
    line=np.cos(v*2.483)
    amber=.546-.046*line+.056*long+.056*shape+.056*grain+.094*step((d-.62)*5.31)
    amber-=.241*step((.183-d)*12.91)
    colour=grade(amber,['381a11','66341d','9b5830','b97745','db9954','f8d896'],[.062,.249,.423,.557,.739,.914])
    # Narrow old bands of red ochre remaining in the pores at the
    # foot of the grip. Dye on wood, never a separate ring.
    for u,b in [(.847,.009),(.894,.022),(.937,.012)]:
        stripe=step((b+.0047*grain+.006-abs(d-u))*242.)
        wash=np.dstack([151.+21.*grain,62.+16.*long,39.+7.*grain])
        colour+=stripe[:,:,None]*(wash-colour)*.891
    rough=.628+.073*grain+.039*shape-.221*step((d-.547)*7.184)
    height=.057*long+.067*grain-.036*line
    return colour,height,rough,np.zeros_like(height)
def black(r):
    y,x=np.mgrid[:165,:256]+.5
    v=(160.-y)/.879
    u=(x-128.)/1.934
    bloom=field(x,8.591,r)
    charcoal=field(x,2.146,r)
    scale=field(x,.774,r)
    grain=field(x,.375,r)
    fleck=step((charcoal*.51+bloom*.746+scale*.63+grain*.51-1.736)*1.73)
    value=.49+.06*bloom+.053*charcoal+.037*scale+.038*grain
    steel=grade(value,['262624','343632','4b5153','696965','8b867c'],[.086,.276,.491,.72,.907])
    scar=np.dstack([124.+16.*scale,68.+8.*bloom,35.+12.*charcoal])
    steel+=.896*fleck[:,:,None]*(scar-steel)
    # Filing marks turn across the edge as the bit curves.
    wipe=field(x,(5.23,.329),r)
    scuff=field(x,(.343,8.21),r)
    bright=.612+.073*wipe+.058*scale+.042*grain+.067*charcoal
    grey=grade(bright,['696761','989797','b4b2a7','dddccf'],[.128,.472,.636,.868])
    curve=.002311*u*u+.0092*u
    cut=step((14.774-v+curve+.702*charcoal)*.714)
    cut=np.maximum(cut,.516*step((v-151.)*.228))
    steel+=(grey-steel)*cut[:,:,None]
    rough=.551+.042*bloom+.044*charcoal+.066*grain-.298*cut+.11*fleck
    metal=.813+.051*scale-.513*fleck+.096*cut
    height=.106*grain+.198*charcoal+.099*scale-.19*fleck
    for a in [-.172,.076,.414,-.367]:
        t=u*np.cos(a)+v*np.sin(a)
        j=r.uniform(-24.,24.)
        mark=np.exp(-((t-j)*3.417)**2)*step((68.-abs(v-92.))*.073)
        steel+=mark[:,:,None]*63.
        height-=mark*.269
    return steel,height,rough,metal
def indexed(c,m):return c.convert('RGB').quantize(m,dither=Image.Dither.NONE)
@lru_cache
def maps(l):
    r=np.random.default_rng(71652)
    c,h,rgh,metal=[np.vstack([p,q])for p,q in zip(wood(r),black(r))]
    ink=Image.fromarray(c.clip(0,255).round().astype('u1'))
    refl=matte(rgh.clip(.176,.91),metal=metal.clip(.0,1.))
    bump=None
    if l:
        ink=ink.resize((SIZE[l],)*2,Image.Resampling.LANCZOS)
        refl=refl.convert('RGB').resize((SIZE[l],)*2,Image.Resampling.LANCZOS)
    else:bump=indexed(normals(h,1.198,.615,False),92)
    return indexed(ink,[113,69,31][l]),bump,indexed(refl,[51,34,21][l])
def blank(l=0):
    if l==2:return Mesh(rough=.584,metal=.137)
    ink,bump,orm=maps(l)
    return Surface(rough=.612,paint=Pixels(ink),repeat=False,normal=bump,relief=.741,orm=orm)
def timber(p,u,l):return V(17.+(p[0]+25.)*(232./487.),4.+82.*u)*(SIZE[l]/256.)
def metal(p,l):return V(128.+p[2]*1.934,251.-p[1]*.879)*(SIZE[l]/256.)
