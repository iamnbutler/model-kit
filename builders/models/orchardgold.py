"""Small golden pear with a bent neck and a cinnamon-coloured cheek.
One surface from the blossom to the cut end of the stalk. A precise
three-point rest also locates the version turned on its side.
"""
from mesh import *
from closework import cloud,plane_field,normals,quantise,fabric_orm,Pixels,Ground,ramp
from build import part
from scipy.spatial import ConvexHull
from gardenpea import resting
import trimesh

@lru_cache(None)
def freckle():
    n=208
    y,x=np.mgrid[:n,:n]+.5
    t=tau*x/n
    h=1-y/n
    russet=cloud(n,2147,[(.47,.31),(.42,3.1),(.47,6.2)])
    grain=cloud(n,281,[(.63,.21),(.42,.57),(.23,1.37)])
    lines=plane_field(n,323,[(.62,.72,5.41),(.51,5.63,38.2),(.49,3.81,11.16)])
    mist=cloud(n,174,[(.43,1.94),(.61,8.43),(.42,4.13)])
    face=.91*np.cos(t-.79+.261*np.sin(t*3.+h*1.4))+.061*mist+.063*lines-.17*(h-.54)**2
    red=ramp(face,.452,1.1)*ramp(h,.061,.32)*(1-ramp(h,.49,1.))
    fresh=ramp(.111*russet+.129*lines+.78*h,.13,.88)
    flesh=rgb('ecce40')+(rgb('909e31')-rgb('ecce40'))*fresh[:,:,None]
    flesh+=(rgb('c44225')-flesh)*red[:,:,None]
    tinting=1.+.034*grain+.045*mist+.049*lines+.017*russet
    dots=ramp(grain-.28*lines+.31*russet,1.523,2.49)
    stem=ramp(h+.014*russet+.029*mist,.882,.954)
    bottom=1.-ramp(h+.013*mist,.025,.093)
    crack=ramp(.42*mist-.19*grain+russet,.921,1.771)
    bark=stem+bottom+.226*crack
    pores=dots*ramp(h,.018,.16)
    ink=flesh*tinting[:,:,None]
    ink+=(rgb('83411b')-ink)*np.clip(.768*pores+.724*bark,0.,1.)[:,:,None]
    ink+=(rgb('ecd472')-ink)*np.roll(pores,1,0)[:,:,None]*.351
    depth=.000021*grain+.000017*lines-.000075*pores+.000022*crack+.000054*bark
    rough=.462+.038*grain+.038*mist-.049*lines+.086*pores+.229*bark
    return quantise(ink),normals(depth,.187/n,.497),fabric_orm(rough,np.clip(1-.13*pores,.67,1.))
# Radius, height and offset at the stem side in mm. The axis bends as
# the neck recedes. Keep the two lowest stations off the table except at
# the bearing ring. Avoid copying a vertical seam around the three feet.
POME=[(0,3.7,0),(3.82,2.33,.12),(10.13,0.,.2),(18.294,2.15,.031),(24.29,6.19,-.151),
      (29.21,12.419,-.81),(32.953,21.26,-.95),(34.634,30.86,-1.12),
      (33.612,39.41,-.85),(30.411,48.126,-.454),(25.36,56.51,.191),(20.614,62.2,1.471),
      (16.33,70.72,2.376),(13.87,79.126,3.977),(11.841,84.879,5.324),(8.533,88.751,6.753),
      (4.597,89.679,7.096),(2.033,87.91,7.225)]
STEM=[(1.871,89.817,7.329),(1.742,96.273,9.716),(1.46,103.753,14.13),
     (1.68,110.847,16.11),(2.163,113.1,16.023)]
def pear(level=0):
    if not level:
        paint,normal,orm=freckle()
        m=Ground(paint=Pixels(paint),normal=normal,orm=orm,occlusion=True,ao=.0089,repeat=True)
    elif level==1:
        image=freckle()[0].convert('RGB').resize((64,64),Image.Resampling.LANCZOS).quantize(48,dither=Image.Dither.NONE)
        m=Ground(paint=Pixels(image),repeat=True,rough=.473,ao=.0055)
    else:m=Mesh(rough=.473,ao=.0055)
    ns=[16,12,8][level]
    data=[POME[i] for i in [list(range(len(POME))),[0,2,4,6,7,9,11,12,14,15,17],[0,2,5,7,9,12,15,17]][level]]
    branch=[STEM[i] for i in [range(5),[0,2,4],[2,4]][level]]
    n=[8,6,4][level]
    steps=[1]+[ns]*(len(data)-2)+[n]*(len(branch)+1)
    rows=[]
    for j,((r,y,x),count) in enumerate(zip(data+branch,steps)):
        loop=[]
        for i in range(count):
            a=i*tau/count
            lobe=sin(5*a+.374)+.29*sin(3*a+.251)-.14*sin(2*a+.15)
            z=1.817*sin(y*.066)*ramp(y,0.,61.)+.731*ramp(y,60.,112.)
            rr=r
            y1=y
            if count==ns:
                rr=r*(1.+(.021-.007*sin(.051*y))*lobe+.017*sin(2*a))
                y1+=.478*lobe*ramp(y,1.,4.1)
            if j>=len(data)-1:
                z=-.469+.796*ramp(y,90.,110.)
                y1+=.234*cos(a)
            point=V(x+rr*sin(a),y1,z+rr*cos(a))*.001
            if count==1:point=V(0.,y,0.)*.001
            loop.append(point)
        rows.append(loop)
    # Continuous length along the meridian, including the swirl at
    # the blossom end. Give the small stem its own flat colour.
    stalk='79522b'
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array(data)[:,:2],axis=0),axis=1))]
    uvy=202.-arc/arc[-1]*196.
    def skin(i,j):
        k=len(rows[j])
        h=rows[j][0][1]*1e3
        t=i/k
        uv=[208.*t,uvy[min(j,len(uvy)-1)]]
        c='ffffff' if level<2 else blend('e0c239','849832',ramp(h,32.,95.))
        if level==2:
            red=ramp(cos(tau*t-.78),.19,1.)*(1-ramp(h,44.,79.))
            c=blend(c,'c4592d',red*.781)
        if j<2 and h>1.6:c='79521f' if level else 'd4a067'
        if j>=len(data)-1:
            uv=[102.,4.]
            c=blend('a66831','d77a49',.411+.296*cos(tau*t*3.)) if level<2 else stalk
        return rows[j][i%k],c,(np.array(uv)*64./208. if level==1 else uv)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        def face(*idx):
            p,c,uv=zip(*[skin(i,g) for i,g in idx])
            m.face(p,c,uv=uv,smooth='peel' if j<len(data)-1 else 'stem')
        if len(a)==1:
            for i in range(len(b)):face((0,j),(i+1,j+1),(i,j+1))
        elif len(a)==len(b):
            for i in range(len(a)):face((i,j),(i+1,j),(i+1,j+1),(i,j+1))
        else:
            assert len(a)==len(b)*2
            for i in range(len(b)):
                face((i*2,j),(i*2+1,j),(i,j+1))
                face((i*2+1,j),(i+1,j+1),(i,j+1))
                face((i*2+1,j),(i*2+2,j),(i+1,j+1))
    m.face(rows[-1],'dfaa68',Y,uv=[(31.,1.4) if level==1 else (102.,4.)]*n)
    return m

def tilt(level=0):
    raw=pear(level)
    vertices,_,_,_,f=raw.arrays()
    obj=trimesh.Trimesh(vertices,f)
    assert obj.is_volume and obj.euler_number==2
    m=Ground(paint=raw.paint,normal=raw.normal,orm=raw.orm,occlusion=True,ao=.0089,repeat=True,rough=.473) if level<2 else Mesh(ao=.0055)
    r=rot(-89.,Z)@rot(-42.)
    m.put(raw,R=r)
    a,v=resting(m,r@obj.center_mass)
    for p,c,uv,norm,n,group in m.faces:
        p[:]=p@a.T+v
        n[:]=a@n
        if norm is not None:norm[:]=norm@a.T
    return m

def make(add):
    add('gold-pear','Russet-cheek pear','Food','fruit pear gold freckle russet pantry summer orchard market bough basket',
        'A small pear with a hooked stem, a blush on one side and a ring of russet at the base. The origin sits on the serving surface.',
        pear,(12,22),base=('ripe','Ripe'),states=[
         ('side','On its side','On the shoulder with the stalk bending to the right.',tilt),
         ('table','Table','Simpler skin and shape at table distance.',lambda:pear(1)),
         ('fallen','On its side at table distance','Shoulder-supported with the simpler skin.',lambda:tilt(1)),
         ('distant','Distant','Eight sectors around the waist. Just the russet blush and the hook.',lambda:pear(2))],
        summary='Seed end, turned skin and stem in one watertight mesh. The sideways versions balance around the volume centroid.')
    add('two-pears','Two pears','Food','fruit pear gold kitchen pantry summer orchard harvest',
        'One upright with a green shoulder and one turned on its cheek. Both origins on the table.',
        [part('gold-pear',-.039,0.,-.009,127),part('gold-pear',.024,0.,.037,17,state='side')],(19,28))
