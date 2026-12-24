"""A summer lime trained along a narrow street. The plane of the
canopy runs along Z. Set the foot on the walking surface, Y upwards,
+X towards the carriageway. Model, paint and wind authored here.

The crown is a continuous, opaque, watertight volume. At close range
individual leaves and seed bracts break its edge. No billboard or
alpha cards. All three cuts use the same profile and bent leader.
"""
from mesh import Mesh,V,X,Y,Z,O,unit,basis,tint,rgb,rot,mix
from pleachpaint import CROWN,BARK,WHITE,GREEN,GOLD,SEED,Paint,st
from math import cos,sin,tau,pi
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
NAME='pleached-lime'
LIGHT=rgb('ffffff')
def colour(key,x=1.):return np.clip(rgb(key)*x,0,255)
def smooth(a,b,v):
    x=np.clip((v-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)
def unit0(p):return p/np.linalg.norm(p,axis=-1,keepdims=True)
# x, height, z and local radius.
LEADER=[
 (.0,.0,.0,.109),(.0,.046,.0,.108),(-.004,.166,-.003,.089),
 (-.008,.412,.0,.077),(.006,.877,-.011,.0735),(.021,1.289,.008,.0705),
 (.024,1.603,.016,.069),(.016,1.72,.025,.079),(.012,1.783,.033,.085),
 (.012,1.876,.039,.069),(.021,2.05,.012,.066),
 (.042,2.302,-.024,.048),(.047,2.511,-.05,.033)]
LATERALS=[
    [( .016,1.774,.025,.064),(.054,1.894,.182,.059),(.09,1.947,.389,.043),
       (.136,2.081,.617,.038),(.141,2.27,.818,.025),(.122,2.586,.873,.014)],
    [(.013,1.906,.023,.052),(.044,1.994,-.165,.055),(.036,2.021,-.286,.041),
       (.042,2.131,-.545,.036),(.012,2.377,-.754,.027),(.031,2.614,-.853,.017)],
    [(.01,1.698,.019,.045),(-.073,1.792,-.034,.044),(-.146,1.98,-.079,.033),
       (-.21,2.087,-.23,.028),(-.239,2.234,-.314,.024),(-.2,2.642,-.348,.01)],
    [(.013,1.842,.038,.041),(.119,1.951,.078,.033),(.202,2.019,.044,.031),
       (.309,2.222,.0,.021),(.294,2.58,-.126,.015)],
    [(.112,2.018,.532,.029),(.094,2.129,.482,.024),(.024,2.266,.416,.02),(-.003,2.544,.314,.011)],
    [(.049,2.09,-.42,.024),(.129,2.173,-.396,.02),(.197,2.391,-.51,.013),(.199,2.541,-.526,.008)],
    [(-.143,1.985,-.091,.027),(-.224,2.049,.052,.025),(-.231,2.157,.217,.018),(-.181,2.517,.444,.009)]]
# Height at which the gardener has clipped away the lower shoots. A
# little extra space over the front of the walk for hats and parcels.
PROFILE=np.array([
  # y  x offset  z offset   half thickness  half length
  [2.179,.027,.056,.223,.464],
  [2.243,.032,.038,.328,.843],
  [2.342,.056,.024,.418,1.088],
  [2.572,.081,.012,.473,1.237],
  [2.839,.063,.026,.518,1.243],
  [3.189,.059,.013,.503,1.221],
  [3.485,.066,.014,.521,1.255],
  [3.747,.06,.015,.495,1.246],
  [3.996,.057,.024,.494,1.186],
  [4.185,.071,.03,.426,1.087],
  [4.312,.054,.039,.322,.814],
  [4.384,.053,.044,.196,.52]])
CUTS=(range(12),(0,2,3,5,7,9,11),(1,3,8,10))
def bark(m,l,rows,idx):
    q=np.array(rows)
    base=q[:,:3]
    radius=q[:,3]
    n0=len(rows)
    main=idx==0
    if l==1:
        pick=[0,2,5,6,8,10,12]if main else[0,2,n0-2,n0-1]if n0>5 else[0,1,n0-1]
    elif l==2:
        pick=[0,5,8,12]if main else[0,2,n0-1]
    else:pick=list(range(n0))
    r=radius[pick]
    p=base[pick]
    k=(9,6,4)[l]if main else(6 if idx<5 else 4,4,3)[l]
    tw=np.arange(k)*tau/k+.334+idx*.463
    path=unit0(np.diff(p,axis=0))
    mid=np.vstack([path[:1],unit0(path[1:]+path[:-1]),path[-1:]])
    if main:mid[0]=Y
    cross=basis(mid[0],X)[:,0]
    data=[];tone=[]
    for j,(c,a)in enumerate(zip(p,mid)):
        cross=unit(cross-a*np.dot(a,cross))
        ring=np.cross(a,cross)
        t=tw+sin(j*.992+idx)*.089
        v=np.cos(t)[:,None]*cross+np.sin(t)[:,None]*ring
        y=c[1]
        adjust=.056*np.sin(t*3.+y*2.728)+.037*np.cos(5*t+.17*y)
        if main:adjust+=(.09+.125*np.sin(t*4.+.16))*smooth(.351,.0,y)
        pts=c+v*(r[j]*(1.+adjust))[:,None]
        if j==0 and main:pts[:,1]=.0
        data.append(pts)
        root=.678+.313*smooth(.0,.44,y)
        top=1.-.274*smooth(1.804,2.277,y)
        w=top*root*(.963+.157*np.sin(t*2.+.341)+.119*np.cos(3*t+y))
        tone.append(w[:,None]*(rgb('84705a')if l==2 else LIGHT))
    data=np.stack(data);tone=np.stack(tone)
    # The trunk has a flat cut underneath and a separately shaded rim.
    for j,sgn in [(0,-1),(-1,1)]:
        if j==0 and main and not l:
            # Roots at the foot are lobed. Keep the fan inside the
            # polygon, even on the inward side of a root.
            for i in range(k):
                m.face([data[j,i],data[j,(i+1)%k],p[j]],rgb('5b4939'),side=-Y,uv=[WHITE]*3)
        else:m.face(data[j],rgb('5b4939'),side=sgn*mid[j],uv=[WHITE]*k)
    n=unit0(np.cross(np.roll(data,-1,1)-np.roll(data,1,1),np.gradient(data,axis=0)))
    for j in range(len(p)-1):
        for i in range(k):
            corners=((j,i),(j,(i+1)%k),(j+1,(i+1)%k),(j+1,i))
            a,b=np.array(corners).T
            u=np.array([i,i+1,i+1,i])/k
            h=(p[a,1]-.0)/2.701
            if not main:h=.19+(.45*(p[a,1]-1.59))+.021*idx
            uv=[st(BARK,x,1.-y)for x,y in zip(u,h)]
            m.face(data[a,b],tone[a,b],uv=uv if l<2 else None,norm=n[a,b])
def perimeter(l):
    n=(24,14,8)[l]
    phi=tau*np.arange(n)/n+.147
    # Use the same disturbance in all states. The higher two also
    # have a broken outline and individual leaves on the sky line.
    shape=[]
    tint0=[]
    for j in CUTS[l]:
        y,x,z,w,d=PROFILE[j]
        t=phi+.026*np.sin(y*7.976+phi*3.)
        rest=.057*np.cos(6.*phi-.742)+.031*np.sin(5.67*y+7.*phi)+.029*np.cos(y*9.9-phi*4.9)
        scallops=.038*np.sin(13.*t-5.31*y)*[1.,.846,.518][l]
        a=1.+rest+scallops
        ca=np.cos(t);sa=np.sin(t)
        # A box that has been clipped by hand, with round shoulders.
        ax=np.sign(ca)*abs(ca)**.773
        az=np.sign(sa)*abs(sa)**.807
        curl=.038*np.cos(t*3.17)+.047*np.sin(t*8.0+1.164)
        wave=.025*np.sin(t*13.+1.447*y)
        py=y+curl+wave
        row=np.stack([x+w*ax*a,py,z-d*az*a],1)
        shape.append(row)
        gain=(.637+.27*smooth(2.22,2.85,y)+.124*smooth(3.6,4.411,y))
        flutter=.982+.106*np.sin(4.*t+y*3.016)+.081*np.sin(9.*t-3.719*y)
        warm=mix(V(.903,.991,1.),V(1.101,1.009,.967),smooth(2.1,4.39,y))
        if l==2:
            warm=warm*mix(rgb('465728'),rgb('768339'),smooth(2.163,4.28,y))
        else:warm*=255.
        tint0.append(flutter[:,None]*warm*gain)
    data=np.stack(shape)
    # Normals on the clipped sides approach a low-frequency rounded
    # mass. The edge still shades each individually modelled shoot.
    v=np.roll(data,-1,1)-np.roll(data,1,1)
    u=np.gradient(data,axis=0)
    raw=unit0(np.cross(v,u))
    axis=np.column_stack([np.cos(phi),np.zeros(n),-np.sin(phi)*.497])
    away=unit0(axis)
    stable=unit0(np.roll(raw,1,1)+raw*3.+np.roll(raw,-1,1)+away[None,:]*1.166)
    normal=unit0(.638*stable+.362*raw)
    return data,normal,np.stack(tint0)
def head(m,l):
    p,n,col=perimeter(l)
    rows,k=p.shape[:2]
    mean=np.mean(p,axis=0)
    widths=np.linalg.norm(np.diff(np.vstack([mean,mean[0]]),axis=0),axis=1)
    around=np.cumsum(np.r_[.0,widths])/np.sum(widths)
    for j in range(rows-1):
        y0,y1=PROFILE[np.array(CUTS[l])[j:j+2],0]
        ay=(y0-2.131)/2.301;by=(y1-2.131)/2.301
        for i in range(k):
            corners=((j,i),(j,(i+1)%k),(j+1,(i+1)%k),(j+1,i))
            a,b=np.array(corners).T
            forward=around[i];back=around[i+1]
            u=[forward,back,back,forward]
            # Twice around the paint roll, with a real seam on each side.
            if i>=k//2:u=[s-around[k//2] for s in u];span=1.-around[k//2]
            else:span=around[k//2]
            uv=[st(CROWN,h/span,1.-v)for h,v in zip(u,[ay,ay,by,by])]
            m.face(p[a,b],col[a,b],norm=n[a,b],uv=uv if l<2 else None)
    for a,sgn in [(0,-1),(-1,1)]:
        c=p[a].mean(0)+Y*.086*sgn
        norm=Y*sgn
        def uv(q):
            return st(CROWN,.493+.344*(q[0]-c[0]),.459+.284*(q[2]-c[2]))
        peak=col[a].mean(0)*(1.107 if sgn==1 else .76)
        for i in range(k):
            j=(i+1)%k
            nx=n[a,[i,j]]
            corner=unit0(nx+norm*.763)
            m.face([p[a,i],p[a,j],c],[col[a,i],col[a,j],peak],side=norm,
                norm=[*corner,norm],uv=[uv(q)for q in [p[a,i],p[a,j],c]]if l<2 else None)
    return p,n
# A broad heart with two folded surfaces. The stem goes a short way
# through the crown to make a real joint. The silhouette and the rib
# are geometry. No coplanar surface or invisible underside.
def lip(m,o,t,w,d,box,tone,hue=0):
    pointing=unit(t)
    u=unit(np.cross(pointing,d))
    n=np.cross(u,pointing)
    size=np.linalg.norm(t)
    root=o-.14*t
    tip=o+t
    l=o+.262*t+u*w*.504
    r=o+.319*t-u*w*.474
    high=o+t*.315+n*(.103*w)
    low=o+t*.303-n*(.095*w)
    ring=[root,l,tip,r]
    edge=[(.491,.083),(.015,.386),(.497,.992),(.976,.391)]
    for peak,sign in [(high,1),(low,-1)]:
        key=st(box,.501,.471)
        a=tone*(1.028 if sign==1 else .824)
        for i in range(4):
            j=(i+1)%4
            orient=sign*n
            col=[a*[.62,.883,1.,.963][idx]for idx in [i,j]]
            normal=[unit(orient+unit(v-peak)*.341)for v in [ring[i],ring[j]]]
            m.face([ring[i],ring[j],peak],[*col,a],side=orient,norm=[*normal,orient],
                   uv=[st(box,*edge[i]),st(box,*edge[j]),key])
def twig(m,p,n,j,i,rng,sub=False):
    j%=len(p);i%=p.shape[1]
    normal=n[j,i]
    tangent=unit(np.cross(normal,X if abs(normal[1])>.79 else Y))
    rise=unit(np.cross(tangent,normal))
    lean=rng.uniform(-1.21,1.3)
    roll=rise*cos(lean)+tangent*sin(lean)
    reach=rng.uniform(.099,.172)
    if sub:reach*=.84
    wind=.79*rng.uniform(-1.,1.)+(.1 if j>4 else -.56)
    path=normal+.591*roll+wind*Y
    heading=unit(path)
    cross=unit(np.cross(heading,tangent))
    if j==0 and heading[1]<-.41:reach*=.873
    pigment=LIGHT*rng.uniform(.849,1.05)*(.92 if j<3 else 1.)
    # Lay the leaf with its rib inclined to the branch.
    box=GOLD if j>=6 and rng.random()<.613 else GREEN
    if not sub and j>2 and rng.random()<.198:box=SEED
    up=unit(cross+.71*tangent*rng.uniform(-1.,1.))
    lip(m,p[j,i],heading*reach,reach*rng.uniform(.684,.946),up,box,pigment)

def finish(m,l):
    m.both=False
    if l!=1:return m
    m.faces=[(p,c,uv*.5,n,normal,g)for p,c,uv,n,normal,g in m.faces]
    return m
def tree(l=0,report=None):
    m=Mesh(rough=.869,paint=Paint(l)if l<2 else None)
    def mark(j):
        if report is not None:report.append((j,len(m.faces)))
    bark(m,l,LEADER,0)
    mark('Leader')
    for j,row in enumerate(LATERALS[:[7,4,2][l]]):
        bark(m,l,row,j+1)
        mark('Lateral '+str(j+1))
    p,n=head(m,l)
    mark('Crown')
    if l<2:
        rng=np.random.default_rng(1933+l)
        count=(30,10)[l]
        # A few small shoots above and below the clipped line, some
        # on the corners, and just a few breaking up the broad sides.
        holes=[(j,i)for j in [1,len(p)-2,2,len(p)-3,3,4]for i in range(p.shape[1])]
        prob=np.array([(3.2 if j in (1,len(p)-2)else 1.01)*
            (.93+.84*abs(sin(tau*i/p.shape[1])))for j,i in holes])
        picked=[]
        for idx in rng.choice(len(holes),len(holes),p=prob/sum(prob),replace=False):
            j,i=holes[idx]
            tip=p[j,i]
            if picked and min(np.linalg.norm(np.array(picked)-tip,axis=1))<.244:continue
            twig(m,p,n,j,i,rng,bool(l))
            picked.append(tip)
            if len(picked)==count:break
        assert len(picked)==count
    mark('Tips')
    return finish(m,l)
def make(add):
    add(NAME,'Pleached lime','Nature','street avenue narrow tree lime linden espalier landscape leaf summer walkway foliage pruning',
        'A high clear stem with a narrow, clipped canopy. Set the foot on the pavement, with the long side parallel to Z and +X towards the street.',
        tree,(65.,8.),base=('near','Street level'),
        summary='One opaque draw. The crown follows the kerb, leaving room for a sign or a shop window behind it. The three cuts share one ground mark.',
        states=[
            ('room','Across the street','Fewer shoots, a smaller sheet of leaves and the same line above the pavement.',lambda:tree(1)),
            ('distant','Down the avenue','A simple crown and fork. Vertex colours replace the leaf sheet.',lambda:tree(2))])
