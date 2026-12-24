"""Oblong delivery hamper for a porter rack. Willow from the same
weaving block as the workbasket, recut to a longer repeat on four
corner posts. The two load ties are detachable."""
from mesh import *
from build import part
from withies import join_willow,Ground,Pixels
from smallpress import rim
from metalpress import strap
from porteur import PLATFORM,DECK
from support import first,geometry,surface
from layout import cluster
# w,d,r,y,base colour,unscaled v
FULL=[
 (454.,318.,31.,0.,'bf9b78',212.),
 (461.,325.,32.,5.,'975a40',201.),
 (461.,325.,32.,13.,'fff4d9',192.),
 (456.,320.,30.,16.,'bd9064',184.),
 (465.,327.,32.,43.,'ffedd0',130.),
 (489.,345.,41.,123.,'fff7e5',76.),
 (506.,358.,43.,205.,'fff1db',15.),
 (506.,358.,43.,211.,'ce966e',12.),
 (515.,367.,46.,216.,'db573f',211.),
 (518.,370.,48.,224.,'fce8ca',198.),
 (514.,366.,46.,231.,'ffe0b1',188.),
 (503.,355.,43.,234.,'fffce4',181.),
 (485.,337.,39.,231.,'efca9c',173.),
 (481.,333.,38.,224.,'dfab7c',164.),
 (482.,334.,38.,210.,'cb9066',10.),
 (481.,333.,38.,204.,'f9e3c6',15.),
 (463.,319.,35.,123.,'ffe1bf',76.),
 (438.,300.,27.,43.,'ebcfa9',130.),
 (429.,292.,26.,18.,'cb9d7b',147.),
 (426.,289.,26.,14.,'eec399',149.)]
def basket(l=0):
    if l<2:
        alb,n,orm=join_willow(l)
        m=Ground(paint=Pixels(alb),normal=n,orm=orm,relief=.926,occlusion=True,rough=.67,ao=.038)
        scale=alb.height/224.
    else:
        m=Mesh(rough=.701,ao=.026)
        scale=0.
    keep=[list(range(20)),[0,2,3,5,7,8,10,11,13,14,16,18,19],[0,3,7,9,11,14,19]][l]
    def profile(i):
        w,d,r,y,colour,v=FULL[i]
        p=rim(w,d,r,y,steps=[3,2,1][l])
        if l==2:
            colour={0:'7e3f28',3:'a85e31',7:'dda456',9:'873723',11:'dfad5f',14:'af7142',19:'75421f'}[i]
        return p,colour,v
    a,_,_=profile(11)
    edges=np.linalg.norm(np.diff(np.vstack((a,a[0])),axis=0),axis=1)
    u=np.r_[0,np.cumsum(edges)]*384.*5./sum(edges)
    for i,j in zip(keep,keep[1:]):
        p,c,v=profile(i)
        q,d,w=profile(j)
        if i<3:group='foot'
        elif j<=7:
            group='wall'
            if i==3:v=150.
        elif i<14:
            group='wale'
            if i==7:v=219.
            if j==14:w=157.
        else:group='inside'
        for k in range(len(p)):
            b=(k+1)%len(p)
            uv=scale*np.array([(u[k],v),(u[k],w),(u[k+1],w),(u[k+1],v)])
            m.face([p[k],q[k],q[b],p[b]],[c,d,d,c],smooth=group,uv=uv)
    for k,n in [(0,-Y),(19,Y)]:
        p,c,v=profile(k)
        uv=(p[:,[0,2]]*V(1001.,493.)+V(206.,76.))*scale
        m.face(p,c,n,uv=uv)
    if l==0:
        # A second overcast binding at the corners takes the knocks.
        # It meets both rolled rims. Extra detail is confined here.
        for s in (-1.,1.):
            for b in (-1.,1.):
                start=len(m.faces)
                path=[]
                for i in (2,4,5,6,8):
                    w,d,r,y,c,v=FULL[i]
                    path.append(V(s*(w*.5-r*.286),y,b*(d*.5-r*.286))*.001)
                m.pipe(path,[.005,.0065,.0067,.0062,.0045],'e6a67c',5,ref=unit(V(s,0,b)),caps=False)
                for h,(_,_,uv,*_) in enumerate(m.faces[start:]):
                    i,j=divmod(h,5)
                    uv[:]=uvbox(i*48.,158.+j*10.,48.,10.)
    return m
def tie(l=0):
    # Short leather clasp at the +X side of a rack. Reference is its
    # outside edge, top face. Return goes around the 14 mm square rail
    # and finishes behind the steel buckle. A 20 mm leather thong.
    m=Mesh(ao=.033,rough=.515,metal=.162)
    trace=np.array([(-19.96,42.),(-20.59,13.),(-15.47,2.4),(-15.47,-15.4),
        (1.53,-15.4),(1.53,1.64),(-13.31,12.27),(-16.24,20.),(-15.61,29.),
        (-12.47,53.),(-10.23,77.)])
    if l:trace=trace[[0,1,2,3,4,5,7,10]]
    path=np.c_[trace,np.zeros(len(trace))]*.001
    strap(m,path,.022,.0028,'71311f',Z)
    rotmat=rot(-5.73,Z)
    p=V(-.0127,.051,.0)
    top=V(-.01073,.071,.0)
    if not l:
        for s in [-1.,1.]:
            m.box(p+V(.0014,0.,s*.0123),(.0036,.021,.0034),'d69c46',R=rotmat)
            m.box(p+V(.0014,s*.0098,0),(.0036,.0031,.026),'f1c167',R=rotmat)
        m.cylinder(top-.0058*X,top+.00267*X,(.0042,.003),'f0c16b',7)
        m.box(p+V(.0021,-.003,0),(.0026,.013,.0028),'eaba60',R=rotmat)
    else:m.box(p,(.005,.013,.025),'dfab52',R=rotmat)
    return m
def loaded(l=0):
    state=[None,'street','distant'][l]
    row=[part('porter-hamper',state=state)]
    # Two packages side by side and a fresh parcel resting across
    # them. Reuse the same model and measure each placement from its
    # actual paper folds rather than the twine's bounding box.
    code='distant' if l else None
    vals=[(-.098,0.,90.,.784),(.098,.001,-90.,.784),(.006,.003,1.1,1.11)]
    objs=[]
    for x,z,yaw,size in vals:
        obj=part('tied-parcel',x,0.,z,yaw,size,state=code)
        if len(objs)<2:y=.014
        else:
            a=geometry(obj)
            y=first(np.concatenate(objs),a)[0]
        if len(objs)==2 and not l:
            # Folds and bow knots support the crossing package at a
            # slight incline. Carry the measured tilt with the load.
            obj['translation']=[.0059392,0.,.0033218]
            obj['rotation']=[-.002200027,.009598217,-.000437802,.99995142]
            y=first(np.concatenate(objs),geometry(obj))[0]
        obj['translation'][1]=round(y,7)
        row.append(obj)
        objs.append(geometry(obj))
    if l<2:
        for s in (-1.,1.):
            for z in (-.085,.085):
                row.append(part('rack-buckle',s*.251,0.,z,90.*(1.-s),state=state))
    return row
def courier(l=0,moving=False):
    state=(['ride','coast'] if moving else [None,'street','distant'])[l]
    return [part('carrier-cycle',state=state),*cluster(loaded(l),*(PLATFORM*.001))]
def make(add):
    add('porter-hamper','Willow carrier hamper','Transport',
        'cycle delivery basket market flowers willow porter hamper newspapers carrying cargo tradesman',
        'A rectangular willow hamper with reinforced corners. The 454 × 318 mm base fits a porter rack. Interior bed 14 mm above the bottom. Opening 481 × 333 mm.',
        basket,(29,31),states=[('street','Street','Baked willow with a lighter wrapped rim.',lambda:basket(1)),('distant','Distant','Colour only.',lambda:basket(2))])
    add('rack-buckle','Leather rack tie','Transport','luggage carrier bicycle bike cargo strap leather buckle rack clip',
       'Closes around a 14 mm square tube. Seat the origin on the outside top edge of the rack, +X out, +Z along the bar.',
       tie,(47,23),states=[('street','Street','Banded strap.',lambda:tie(1))])
    add('parcel-round', 'Parcel round', 'Transport',
        'delivery bicycle hamper parcels basket mail messenger courier cargo low-poly pedalling animation riding',
        'Three brown paper parcels on a cycle with an empty sign space and a brass bell.',
        courier(0), (-58, 17),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('parked', 'Parked', 'Three brown paper parcels on a cycle with an empty sign space and a brass bell.'),
            ('street', 'Parked, street', 'Parcel round · street.', courier(1)),
            ('distant', 'Parked, distant', 'Distant parts at the same placements, for views across a street.', courier(2)),
            ('ride', 'Riding', 'Pedals and wheels turning. Move along +Z at 2.78136 m/s to match the gearing.', courier(0, True)),
            ('ride-street', 'Riding, street', 'Pedals and wheels turning. Move along +Z at 2.78136 m/s to match the gearing.', courier(1, True)),
        ])
