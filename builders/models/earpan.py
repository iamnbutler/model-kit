"""A wide footed earthenware pan with two pulled loop handles. The
return under each ear replaces two panels in the wall so handle and
bowl form a single closed shell. Grip outlines remain open in all cuts.
Profile measurements in mm. Both the rim and mouth stay horizontal."""
from shino import iron
from closework import stock
from mesh import *
from dataclasses import dataclass
STORE='two-ear-basin'
HEEL='62463a'
ASH='8c6750'
SEAL='63392b'
RAW='985534'
OXIDE='aa6241'
WASH='bf8257'
SALT='d1a070'
DARK='743a25'
WELL='78412f'
BASE=(99.62,0,HEEL)
L0=(166.,147.,RAW)
L1=(176.4,178.,OXIDE)
U0=(185.4,214.,OXIDE)
U1=(186.5,242.,WASH)
CREST=(183.,267.,SALT)
CUT=(173.,265.8,WASH)
DRIP=(192.4,254.8,OXIDE)
CLOSE=[(0,6,HEEL),(76.2,6,HEEL),(82.8,0,HEEL),BASE,(102.73,3.92,ASH),
   (101.7,18,HEEL),(97.1,31,HEEL),(96.1,39,ASH),(99.4,42,SEAL),
   (105.6,44,'b3795a'),(111,48,RAW),(128.5,63.44,RAW),(144.5,86,OXIDE),
   (158.7,119,OXIDE),L0,L1,(181.63,196.11,OXIDE),(181.9,198.67,DARK),
   (183.52,200.22,WASH),(184.74,206.83,OXIDE),U0,U1,(185.24,246.31,DARK),
   (189.4,249.36,OXIDE),DRIP,(191.12,261.16,WASH),CREST,CUT,(170.1,261.82,RAW),
   (171.41,218,RAW),(160.,166.,RAW),
   (149.,128.,RAW),(131.1,90.5,RAW),(104.3,64.1,RAW),(82.44,57,WELL),
   (0,51.49,WELL)]
ROOM=[(0,0,HEEL),BASE,(97.1,31,HEEL),(99.4,42,SEAL),(125,60,OXIDE),
    (150,98,OXIDE),L0,L1,(182.7,200.22,DARK),U0,U1,DRIP,CREST,CUT,(171.,223,RAW),
    (160.,166.,RAW),(118,75,RAW),(82,57,WELL),(0,51.49,WELL)]
FAR=[(0,0,HEEL),BASE,(99.4,42,SEAL),L0,L1,U0,U1,(192.4,267.,SALT),
    (173.,265.8,WASH),(143.8,136.,WELL),(0,51.49,'5f301f')]
# Ordered from heel to lip. Index 0 is the landing on the wall of the
# pan. Each section records axis, half-width and the thickness of the pull.
CURVE=[(171.2,162.5,20.,15.),(184.3,157.2,18.11,10.72),(197.,155.1,15.83,9.71),
    (208.4,157.2,14.89,9.25),(218.8,166.3,14.8,8.46),(225.5,183.4,14.6,8.87),
    (225.,203.2,15.8,9.6),(218.1,218.73,16.68,9.9),(207.12,227.,17.37,10.05),
    (194.4,228.27,19.5,11.5),(185.95,228.,22.,14.)]
def radial(t):
    return np.stack([np.cos(t),np.zeros(len(t)),-np.sin(t)],axis=-1)
def join(m,pts,norm,c,y0,dx,pts1,norm1,c1,y1):
    # Each station has four or eight sides. Split one into two when
    # walking from the square attachment into the pinched ribbon.
    n=len(pts);k=len(pts1)
    rows=((pts,norm,rgb(c),y0),(pts1,norm1,rgb(c1),y1))
    def emit(group):
        p=[];q=[];colour=[];uv=[]
        for side,j in group:
            a,b,t,g=rows[side]
            idx=j%len(a)
            p.append(a[idx]);q.append(b[idx]);colour.append(t)
            if dx:uv.append((dx*j/len(a),g))
        m.face(p,colour,norm=q,uv=uv or None)
    for i in range(min(n,k)):
        if n==k:emit([(0,i),(0,i+1),(1,i+1),(1,i)])
        elif k==n*2:
            emit([(0,i),(1,2*i+1),(1,2*i)])
            emit([(0,i),(0,i+1),(1,2*i+1)])
            emit([(0,i+1),(1,2*i+2),(1,2*i+1)])
        else:
            assert n==2*k
            emit([(0,2*i),(0,2*i+1),(1,i)])
            emit([(0,2*i+1),(1,i+1),(1,i)])
            emit([(0,2*i+1),(0,2*i+2),(1,i+1)])
def ear(m,l,sign,lower,upper):
    stations=([0,1,2,3,4,5,6,7,8,9,10],[0,1,3,5,6,8,9,10],[0,3,5,7,10])[l]
    u=-Z*sign
    rows=[]
    depth=0.
    uvscale=getattr(m,'tile',0)/197.
    for ii,j in enumerate(stations):
        r,y,w,h=CURVE[j]
        if ii:
            x0,y0,*_=CURVE[stations[ii-1]]
            depth-=uvscale*math.hypot(x0-r,y0-y)
        if j in (0,10):
            strip=lower if not j else upper
            a=unit(strip[3]-strip[0])
            normals=[unit(k*u+g*a+X*sign*.431)for k,g in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            rows.append((np.array(strip),normals,OXIDE,depth))
        else:
            x0,y0,*_=CURVE[j-1]
            x1,y1,*_=CURVE[j+1]
            v=unit(Y*(x1-x0)-sign*X*(y1-y0))
            pts=[];ns=[]
            shoulder=(.87+.131*sin(j*.6))
            for c,s in circle(8 if not l else 4,-.75*pi):
                scale=1. if not l else 1.195
                offset=(c*u*w+s*v*h)*scale
                pts.append((X*sign*r+Y*y+offset)*.001)
                ns.append(unit(c*u/w+s*v/h))
            rows.append((np.array(pts),ns,tint(WASH,shoulder),depth))
    for a,b in zip(rows,rows[1:]):join(m,*a,uvscale*89,*b)
def pan(l=0):
    prof=(CLOSE,ROOM,FAR)[l]
    n=(18,14,10)[l]
    m=stock(iron(),l==1,.506)if l<2 else Mesh(rough=.602)
    m.ao=(.036,.028,.02)[l]
    pitch=getattr(m,'tile',0)/197.
    # Exactly four vertices at each root. Use the wider ordinary
    # chord everywhere else to keep the small number of sides.
    edge=(.121,.135,.159)[l]
    half=n//2
    theta=np.r_[-edge,np.linspace(edge,pi-edge,half)[:-1]]
    assert len(theta)==half
    ring=radial(np.r_[theta,theta+pi])
    points=[(r*ring+h*Y)*.001 for r,h,_ in prof]
    normals=[unit(V(y1-y0,r0-r1))for (r0,y0,_),(r1,y1,_)in zip(prof,prof[1:])]
    uv=0
    holes=[prof.index(L0),prof.index(U0)]
    def shade(c):return tint(c,V(.871,.844,.813))if l==2 else rgb(c)
    for j,((r0,y0,a),(r1,y1,b))in enumerate(zip(prof,prof[1:])):
        def norm(k):
            q=normals[j]
            if 0<=j+k<len(normals)and normals[j+k]@q>.721 and abs(q[1])<.998 and abs(normals[j+k][1])<.998:
                q=unit(q+normals[j+k])
            return ring*q[0]+Y*q[1]
        start,end=points[j],points[j+1]
        n0,n1=norm(-1),norm(1)
        a,b=shade(a),shade(b)
        v=uv-pitch*math.hypot(r0-r1,y0-y1)
        for i in range(n):
            if j in holes and i in (0,half):continue
            t=(i+1)%n
            p=[start[i],start[t],end[t],end[i]]
            ns=[n0[i],n0[t],n1[t],n1[i]]
            cs=[a,a,b,b]
            tx=uvbox(pitch*985*i/n,v,pitch*985/n,uv-v)if pitch else None
            if not r0 or not r1:
                e=1 if not r0 else 2
                p.pop(e);ns.pop(e);cs.pop(e)
                if tx:tx.pop(e)
                ns[0 if not r0 else -1]=Y*(1. if not r1 else -1.)
            m.face(p,cs,norm=ns,uv=tx)
        uv=v
    for j,sign in [(0,1),(half,-1)]:
        def strip(k):
            a,b=points[k:k+2]
            return [a[j],a[j+1],b[j+1],b[j]]
        ear(m,l,sign,strip(holes[0]),list(reversed(strip(holes[1]))))
    return m
def make(add):
    add(STORE,'Two-eared mixing basin','Containers',
        'pottery ceramic mixing glaze pan basin terracotta kitchen open footed handles loops large red clay iron slip pot',
        'Two folded handles, a rolled rim and a tall dark foot. A 346 mm opening and 267 mm overall height. Centre at the bottom of the foot.',
        pan,(26,22),base=('near','At hand'),states=[
          ('room','Room','Simpler pulls and a shorter profile.',lambda:pan(1)),
          ('distant','Distant','Broad planes with the same paired openings, height and footprint.',lambda:pan(2))],
        summary='Single opaque surface with two real through-holes. A narrow incised band marks the shoulder.')
