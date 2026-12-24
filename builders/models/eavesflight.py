"""One-draw swallow with a flexible leading edge and a forked tail.

A bird flies along +X, with the pivot between its wing roots. Work in
millimetres until export. One body, no rig nodes, and a small number of
displacements move the wing surfaces together. All coordinates, markings
and flight poses are drawn for this object without a source mesh.
"""
from mesh import Mesh,V,X,Y,Z,unit,rot,tint
from revolving import split,join,accessor
from bluepinion import BODY,BACK,LINING,TAIL,WHITE,uv,atlas,ramp,rgb
from math import sin,cos,pi,radians,tau
from functools import lru_cache
from dataclasses import dataclass
import numpy as np

def normalized(v):
    n=np.linalg.norm(v,axis=-1)
    assert np.all(n>1.e-10),np.flatnonzero(n<1.e-10)
    return v/n[...,None]
def linear(c):
    v=np.clip(c/255.,0.,1.)
    return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def ext(p):return dict(min=p.min(0).tolist(),max=p.max(0).tolist())
@dataclass(frozen=True)
class Illustration:
    level:int
    def image(self):return atlas(self.level)
class Skin:
    def __init__(self):
        self.p=[];self.f=[];self.col=[];self.uv=[];self.ns=[];self.names=[]
    def mark(self,q,c=V(255,255,255),t=WHITE,n=None):
        self.p.append(q)
        self.col.append(rgb(c) if isinstance(c,str)else np.asarray(c,float))
        self.uv.append(t)
        self.ns.append(n)
        return len(self.p)-1
    def poly(self,*points,reverse=False):
        # A terminal ring may end in one shared tip.
        a=list(dict.fromkeys(points))
        if reverse:a=a[::-1]
        for i in range(1,len(a)-1):
            self.f.append((a[0],a[i],a[i+1]))
            self.names.append(self.tag)
    def grid(self,rows,side=1,loop=False):
        for u,v in zip(rows,rows[1:]):
            for j in range(0 if loop else 1,len(u)):
                self.poly(u[j-1],u[j],v[j],v[j-1],reverse=side<0)
    def finish(self,l):
        p=np.asarray(self.p,float)
        f=np.asarray(self.f,int)
        a,b,c=p[f].transpose(1,0,2)
        bc=np.cross(b-a,c-a)
        cross=normalized(bc)
        # Corner angles make the interpolation independent of the
        # diagonals of the long vane quads. Use separate shading on
        # the two sides. The knife edges share positions exactly.
        n=np.zeros_like(p)
        for i in range(3):
            a,b,c=p[np.roll(f,-i,axis=1)].transpose(1,0,2)
            w=np.arctan2(np.linalg.norm(bc,axis=-1),np.sum((b-a)*(c-a),axis=1))
            np.add.at(n,f[:,i],cross*w[:,None])
        for i,t in enumerate(self.ns):
            if t is not None:n[i]=t
        n=normalized(n)
        colors=np.rint(linear(np.asarray(self.col))*255.)
        colors=np.column_stack([colors,np.full(len(p),255)]).astype('u1')
        uv0=np.asarray(self.uv,float)/(1<<l)
        return (p*.001).astype('<f'),n.astype('<f'),colors,uv0,f.astype('<u2')
# X, centre Y, vertical radius and half-width, from tail to forehead.
TORSO=np.array([
    [-45.,2.,3.4,4.7],[-38.,2.1,7.2,8.1],[-26.,1.86,11.76,12.2],
    [-9.,.2,16.86,17.52],[8.,-.58,20.11,20.67],[22.,-.17,21.28,21.42],
    [33.,1.56,19.76,20.34],[39.,4.13,18.68,18.13],[46.,7.17,17.64,17.59],
    [53.,8.71,17.98,17.77],[60.,9.36,16.31,16.19],[66.,9.31,12.79,13.05],
    [70.71,8.85,6.83,8.32],[72.82,8.71,1.92,3.15]])
def body(s,l):
    s.tag='Breast and crown'
    idx=(list(range(14)),[0,2,4,5,7,9,10,11,12,13],[0,3,5,8,10,12])[l]
    rows=TORSO[idx]
    n=(12,8,4)[l]
    rings=[]
    for i,(x,h,a,b)in enumerate(rows):
        ring=[]
        for j in range(n):
            angle=j*tau/n
            # A broad brow and a narrower lower mandible.
            yy=cos(angle)
            width=1.+(.07*ramp(x,28.,54.)+.032)*yy
            v=min(j,n-j)*2./n
            p=V(x,h+yy*a,sin(angle)*b*width)
            if l==2:
                c='283d58'if j==0 else '192039'
                if yy<-.2:c='eed4a7'if x<41. else'ba5d41'
                if i==len(rows)-1:c='9c422d'if j==0 else '201c2c'
                color=rgb(c)
            else:
                shade=1.-.128*ramp(x,-14.,-48.)-.128*ramp(v,.573,1.)-.177*ramp(x,63.,74.)*ramp(v,.41,.68)
                color=np.full(3,255.*shade)
            ring.append(s.mark(p,color,uv(BODY,(x+45.)/127.,v)))
        rings.append(ring)
    s.grid(rings,loop=True)
    for j,ring in enumerate([rings[0],rings[-1]]):
        s.poly(*ring,reverse=j==0)
    return rings
def bill(s,l):
    s.tag='Upper mandible'
    # An insect-catcher has a wide gape behind a small triangular bill.
    if l==2:
        ring=[s.mark(V(68.,y,z),'151624')for y,z in [(8.,8.),(12.,.0),(8.,-8.),(5.,.0)]]
        tip=s.mark(V(82.,7.,.0),'181829')
        for i in range(4):s.poly(ring[i],tip,ring[i-1],reverse=True)
        return
    ring=[]
    data=[(62.81,7.27,14.93,4.11),(72.8,8.12,8.28,4.17),(78.53,7.47,3.59,2.11)]
    if l:data=data[::2]
    for i,(x,y,w,h)in enumerate(data):
        points=[]
        for a,b,t in [(1.,.0,'475168'),(.414,.871,'262535'),(.0,1.,'201e28'),(-.227,.889,'a36b4e'),
                    (-.67,.0,'36283a'),(-.227,-.889,'a36b4e'),(.0,-1.,'201e28'),(.414,-.871,'262535')]:
            if l and a in (.414,-.227):continue
            points.append(s.mark(V(x,y+a*h,b*w),t))
        ring.append(points)
    tip=s.mark(V(82.17,6.87,.0),'0d1421')
    s.grid(ring+[[tip]*len(points)],loop=True)
    s.poly(*ring[0],reverse=True)
def eyes(s,l,bodyrings):
    if l==2:return
    p=np.asarray(s.p)
    f=np.array([face for face,name in zip(s.f,s.names)if name=='Breast and crown'])
    for side in (-1,1):
        s.tag='Dark eye'
        n=unit(V(.392,.315,side))
        a=unit(np.cross(Y,n))*side
        b=np.cross(n,a)*side
        guide=V(58.98,14.746,15.51*side)
        # Intersect the real LOD head along the optic axis. The edge of
        # the dark lid is embedded just inside the fitted skin.
        v=p[f]
        m=np.stack([v[:,1]-v[:,0],v[:,2]-v[:,0],-np.broadcast_to(n,v[:,0].shape)],axis=-1)
        ok=np.abs(np.linalg.det(m))>.0001
        r=np.linalg.solve(m[ok],(guide-v[ok,0])[:,:,None])[:,:,0]
        hits=r[(r[:,0]>=0.)&(r[:,1]>=0.)&(r[:,0]+r[:,1]<=1.)]
        centre=guide+hits[:,2].max()*n
        layers=[(5.443,4.591,-1.454,'162033'),(4.457,4.119,.379,'80624c'),(3.572,3.467,1.212,'1c1722')]
        if l:layers=layers[:2]
        sections=10 if not l else 6
        rings=[]
        for j,(w,h,d,color)in enumerate(layers):
            row=[]
            for i in range(sections):
                t=i*tau/sections
                col=tint(color,.861-.271*sin(t))
                if l and j:col=rgb('141728')
                q=centre+w*cos(t)*a+h*sin(t)*b+d*n
                row.append(s.mark(q,col))
            rings.append(row)
        tip=s.mark(centre+n*1.759,'101421')
        s.grid(rings+[[tip]*sections],side,True)
        if l:
            # A single triangle still catches a point of daylight.
            s.tag='Catchlight'
            # Start exactly on the existing corneal apex. The two
            # other corners slope away over the radial facets.
            pins=[]
            for x,y,z in [(0.,0.,1.759),(1.71,.17,1.418),(.59,1.961,1.372)]:
                pins.append(s.mark(centre+x*a+y*b+z*n,'ede0bd',n=n))
            s.poly(*pins,reverse=side<0)
        if not l:
            s.tag='Catchlight'
            glint=centre+1.279*a+1.357*b+n*1.677
            edge=[]
            for j in range(6):
                t=tau*j/6.
                q=glint+.967*cos(t)*a+.794*sin(t)*b-.27*(cos(t)+sin(t))*n
                edge.append(s.mark(q,'f7f4df'if j<4 else 'bdd1df',n=n))
            s.poly(*edge,reverse=side<0)

# Shoulder elevation, elevation of the hand, wrist sweep, feather
# pitch, tail pitch, extra streamer separation. The base position at
# zero is also the gliding silhouette. A rise folds the hand back and
# presents its edge. The downstroke opens the hand against the air.
@dataclass(frozen=True)
class Stroke:
    arm:float=7.
    tip:float=-2.6
    sweep:float=0.
    pitch:float=0.
    tail:float=-2.
    open:float=0.
GLIDE=Stroke()
PHASES=[GLIDE,
    Stroke(-19.,-18.,1.1,2.3,-4.,-1.),
    Stroke(-29.,-34.,3.,-5.,-5.,-2.18),
    Stroke(-13.,-36.,10.,-12.,-4.,-2.41),
    Stroke(14.,-15.,15.5,-19.,.5,-2.),
    Stroke(43.,31.,13.1,-13.4,3.,1.61),
    Stroke(48.,64.,5.,-4.,1.6,2.),
    Stroke(34.,39.,2.4,3.,-.8,1.)]
TIMES=np.array([.0,.115,.23,.341,.498,.655,.768,.883,1.])
# Main hinge at 83 mm, then a fan of hand feathers. Trailing edge
# scallops are in the silhouette. Taper past the last long secondary.
BLADE=np.array([
    [9.,32.5,-15.], [19.,34.4,-17.4], [31.,35.8,-20.2],
    [41.,36.9,-19.3], [48.8,38.2,-21.4], [54.6,39.2,-19.7],
    [63.7,41.6,-21.3], [69.1,42.8,-19.1], [77.73,44.6,-20.17],
    [83.2,45.13,-17.4], [92.,44.25,-18.76], [98.,42.7,-15.8],
    [109.,38.67,-17.39], [114.,36.1,-15.93],[127.5,27.92,-19.2],
    [144.8,13.4,-24.3], [158.,-1.82,-28.7], [170.,-19.6,-34.42],
    [177.,-40.,-40.]])
PROFILES=(list(range(len(BLADE))),[0,2,4,6,9,11,14,16,17,18],[0,5,9,14,16,18])
VANES=([.0,.107,.31,.525,.744,1.],[.0,.263,.638,1.],[.0,.42,1.])
def spine(pose):
    # Integrate elevation and sweep in the span direction. A common
    # curve for the three meshes keeps the tips locked on LOD changes.
    z=BLADE[:,0]
    q=.5*(z[:-1]+z[1:])
    def bend(x):
        wing=ramp(x,18.,39.)
        return np.deg2rad(4.+wing*(pose.arm-4.)+ramp(x,66.,101.)*(pose.tip-pose.arm)
                                   -ramp(x,144.,171.)*(6.64+.137*pose.sweep))
    a=bend(q)
    b=np.deg2rad(pose.sweep*ramp(q,58.,111.))
    r=np.stack([-np.sin(b),np.cos(b)*np.sin(a),np.cos(b)*np.cos(a)],axis=1)
    points=np.cumsum(np.vstack([V(.0,8.7,z[0]),r*np.diff(z)[:,None]]),axis=0)
    return points,bend(z)
def wing(s,l,pose,side):
    s.tag='Far wing'if side<0 else'Near wing'
    centers,angle=spine(pose)
    rows=PROFILES[l]
    surfaces=[]
    for top in ([1,-1] if l<2 else [1]):
        v=[]
        for i in rows:
            z,edge,hem=BLADE[i]
            u=(z-9.)/168.
            chord=edge-hem
            # The outer blade has a little washout. Breathing room
            # for the twisted primary tips on a folded upstroke.
            pitch=radians((1.6-6.1*u+.024*pose.tip)+pose.pitch*ramp(u,.099,.826))
            normal=V(0,cos(angle[i]),-sin(angle[i]))
            forward=cos(pitch)*X+sin(pitch)*normal
            lift=cos(pitch)*normal-sin(pitch)*X
            feather=[]
            for j,d in enumerate(VANES[l]if chord else [.0]):
                # Close both sides along the leading and trailing edges.
                cover=chord*(1.-.441*ramp(u,.316,.92))
                arc=sin(pi*d)*cover
                y=.036*arc+.068*arc*(1.46-d)*top
                center=edge-.298*chord
                p=centers[i]+X*center+forward*((.298-d)*chord)+lift*y
                p[2]*=side
                tex=uv(BACK if top>0 else LINING,u,d)
                shade=1.-.155*ramp(u,.138,.0)-.036*cos(u*35.)*ramp(d,.42,1.)
                if not chord:shade=.977
                color=np.full(3,255.*shade)
                if l==2:
                    c='182640'if j!=1 else '344565'
                    color=tint(c,(1.-.107*u))
                feather.append(s.mark(p,color,tex))
            v.append(feather if chord else feather*len(VANES[l]))
        s.grid(v,side*top)
        surfaces.append(v)
    # The root lies entirely inside the body. At the large scale,
    # close its underside as well for a complete disconnected piece.
    if len(surfaces)==2:
        a,b=surfaces
        ends=a[0]+b[0][-2:0:-1]
        s.poly(*ends,reverse=side>0)
# Fractions of tail width, x coordinate of edge and half-width there.
FORK=np.array([
    [0.,-58.,.0],[.19,-60.1,6.2],[.399,-65.7,12.87],[.58,-72.2,19.17],
    [.73,-83.71,25.71],[.812,-94.7,30.8],[.918,-114.12,37.93],
    [1.,-120.7,42.42]])
def tail(s,l,pose,side):
    s.tag='Streamer'
    stations=([.0,.311,.587,.81,1.],[.0,.449,.733,1.],[.0,1.])[l]
    tip=FORK[(list(range(8)),[0,2,4,6,7],[0,4,6,7])[l]]
    for top in ([1,-1] if l<2 else [1]):
        grid=[]
        for u in stations:
            row=[]
            for v,end,outer in tip:
                x=-28.45+(end+28.45)*u
                # Order the vanes by angle as well as by span. Even a
                # closed fork leaves daylight between both streamers.
                slope=.398*(1.-(1.-v)**1.37)
                z=6.25*v+(-x-28.45)*slope
                # Shallow roof down from the ridge on each side.
                rib=.536*(1.-v*v)+.096*sin(9.*v)
                h=(1.81-1.12*v*v)*cos(.5*pi*u)
                t=1.06*sin(pi*v)*cos(.5*pi*u)
                y=2.48+rib+h-.078*z+2.663*u**3+(1.21+t)*(1.-v**6)*(1.-u)*top
                openangle=radians(pose.open*v)
                a=radians(pose.tail)
                q=V(x+28.45,y,z)
                p=rot(-np.rad2deg(a),Z)@V(q[0]*cos(openangle)+q[2]*sin(openangle),
                    q[1],-q[0]*sin(openangle)+q[2]*cos(openangle))
                p[0]-=28.45
                p[2]*=side
                chrome=uv(TAIL,u,v)
                color=tint('19243a'if l==2 else 'ffffff',(.813 if top<0 else 1.)*(1.-.208*(1.-u)**2))
                row.append(s.mark(p,color,chrome))
            grid.append(row)
        # dWidth cross dLength points toward the underside for +Z.
        s.grid(grid,-side*top)

def shape(l,action=GLIDE):
    cloth=Skin()
    cap=body(cloth,l)
    bill(cloth,l)
    eyes(cloth,l,cap)
    for side in [1,-1]:
        wing(cloth,l,action,side)
        tail(cloth,l,action,side)
    return cloth
# Groups of two, three and four beats. The shapes stay shared even
# though the duration of each group is slightly different. Both ends
# of the loop are a held glide, safe to exchange for the static state.
SEGMENTS=(1,2,3,6,7,9,10,11,14,15,16,17,20,21,22,24,25,28,29,30)
LENGTH=7.2
def intervals():
    a=np.arange(33)/32.
    return LENGTH*(a+.00119*np.sin(tau*a*3.)+.000579*np.sin(tau*a*5.))
def timing(l=0):
    active=list(range(8))if l<2 else[0,2,4,5,6,7]
    time=[0.];rows=[np.zeros(len(active)-1)]
    clock=intervals()
    for j,(a,b)in enumerate(zip(clock,clock[1:])):
        if j in SEGMENTS:
            poses=active[1:]+[0]
            for i in poses:
                r=np.zeros(len(active)-1)
                if i:r[active.index(i)-1]=1.
                time.append(a+TIMES[i or 8]*(b-a))
                rows.append(r)
        else:
            time.append(b)
            rows.append(rows[0])
    return np.array(time),np.stack(rows),active[1:]
@lru_cache(maxsize=24)
def pose_at(l,idx):
    s=shape(l,PHASES[idx])
    return s.finish(l)
class Swallow(Mesh):
    def __init__(self,l=0,beating=False):
        super().__init__(paint=Illustration(l)if l<2 else None,rough=.712,both=l==2)
        self.l=l;self.beating=beating
    def arrays(self):return pose_at(self.l,0)
    def glb(self,name):
        data=super().glb(name)
        if not self.beating:return data
        doc,b=split(data)
        time,weights,indices=timing(self.l)
        mesh=doc['meshes'][0]
        prim=mesh['primitives'][0]
        targets=[]
        p,n,c,u,f=self.arrays()
        def stream(d,**kw):
            i=accessor(doc,b,d,'VEC3',**kw)
            doc['bufferViews'][doc['accessors'][i]['bufferView']]['target']=34962
            return i
        for idx in indices:
            a,bn,colour,v,faces=pose_at(self.l,idx)
            assert np.array_equal(c,colour) and np.array_equal(u,v) and np.array_equal(f,faces)
            dp=a-p;dn=bn-n
            targets.append(dict(POSITION=stream(dp,**ext(dp)),NORMAL=stream(dn)))
        prim['targets']=targets
        mesh['weights']=[0.]*len(indices)
        names=['Glide','Press','Low','Fold','Draw back','Lift','High','Catch']
        mesh['extras']=dict(targetNames=[names[i]for i in indices])
        t=accessor(doc,b,time,'SCALAR',min=[0.],max=[float(np.float32(LENGTH))])
        w=accessor(doc,b,weights.ravel(),'SCALAR')
        track=dict(name='Beats and glides',channels=[dict(sampler=0,target=dict(node=0,path='weights'))],
                      samplers=[dict(input=t,output=w,interpolation='LINEAR')])
        doc['animations']=[track]
        return join(doc,b)
def eaves():return Swallow()
def make(add):
    add('eaves-swallow','Swallow under the eaves','Nature',
        'swallow russet bird insectivore summer wing flight fork streamer tail feather wildlife animation',
        'A blue swallow with a russet bib, pearl bars on the tail and two long streamers. The pivot sits between the wing roots. The beak points along +X.',
        eaves,(37.,32.),
        summary='A single mesh and material at each distance. Seven glides break up the wing beats in a 7.2-second loop. Carry the origin along the flight path.',
        base=('glide','Glide'),
        states=[
          ('flight','In flight','Twenty wing beats in short bursts. The wrist draws back on the rise. The tail opens at the change of stroke.',lambda:Swallow(0,True)),
          ('room','Street glide','Fewer span sections, a smaller atlas and a simpler eye. Forward is +X.',lambda:Swallow(1)),
          ('room-flight','Street flight','Fewer wing sections. The same timing lets you switch on the same frame.',lambda:Swallow(1,True)),
          ('distant','Distant glide','Forked outline for the roofline. Colour comes from the vertices.',lambda:Swallow(2)),
          ('distant-flight','Distant flight','The same timing with five moving shapes, thin vanes and no texture.',lambda:Swallow(2,True))])
