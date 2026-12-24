"""An axle-centred wire wheel. +Z is forward, +X is the positive spin
axis. Both wheels of a carrier cycle use precisely this profile."""
from smallpress import Alloy,Pixels,matte
from mesh import *
from metalpress import pressing
from revolving import split,join
# Ground plane and animated travel in metres, dimensions below in mm.
R=.332
WHEELBASE=1.118
REAR=V(0.,R,-WHEELBASE/2.)
FRONT=V(0.,R*.75,WHEELBASE/2.)
PERIOD=2.25
SPEED=tau*R*3/PERIOD
DARK='2e2a31'
CORK='eed29a'
INK='1d303b'
PLUM='6e2132'
RED='a33738'
OX='87272a'
BRASS='d39a49'
BROAD='ffe1a0'
NICKEL='d0c8b2'
WIRE='989b97'
SILVER='edf3e3'
HIDE='884226'
CORDOVAN='54231c'
BAND='bcc3ba'
def finish(l):
    # Small 2x2 areas with enough padding for linear sampling. Frame
    # enamel, polished hardware, rubber and worn leather in one pass.
    if l==2:return Mesh(rough=.599,metal=.118)
    k=np.repeat(np.repeat(np.array([[0,1],[2,3]]),12,axis=1),12,axis=0)
    rough=np.choose(k,[.325,.243,.748,.556])
    metal=np.choose(k,[.184,.877,.007,.039])
    return Alloy(Pixels(Image.new('RGB',(24,24),'white')),matte(rough,metal),ao=.036 if not l else .021)
def kind(m,start,index):
    for _,_,st,*_ in m.faces[start:]:
        st[:]=[6+12*(index%2),6+12*(index//2)]
def rod(m,a,b,r,c,n=7,caps=False,mat=0):
    a,b=np.asarray(a),np.asarray(b)
    f=len(m.faces)
    m.cylinder(a*.001,b*.001,np.asarray(r)*.001 if not np.isscalar(r) else r*.001,c,n,caps=caps,smooth=True)
    if mat:kind(m,f,mat)
def strong(m,l):
    # From the inside edge of the chrome well upwards along one
    # sidewall to the tread, returning on the other side.
    for s in (-1.,1.):
        if l==0:
            section=[(273,0,WIRE,1),(276,12.6,NICKEL,1),(288,14.,SILVER,1),
                     (297,20.4,CORK,2),(311,22.1,'efd6a8',2),
                     (319,20.3,'4a4040',2),(329,12.6,'39353b',2),(332.,0.,DARK,2)]
        elif l==1:
            section=[(273.,0.,WIRE,1),(287,14.,NICKEL,1),(306,22.,CORK,2),(322,18.,'39353b',2),(332.,0.,DARK,2)]
        else:
            section=[(273.,0.,'c1b8a4',0),(302.,23.,'8c8172',0),(332.,0.,DARK,0)]
        if s>0:section.reverse()
        n=[28,20,12][l]
        v=np.array([y*Y+z*Z for y,z in circle(n)])
        # Insert midpoints along just the tread edge. Keep the inner
        # rings light. Normals remain radial on the inserted samples.
        for a,b in zip(section,section[1:]):
            i=len(m.faces)
            r1,x1,c1,k1=a;r2,x2,c2,k2=b
            p=(r1*v+X*x1*s)*.001
            q=(r2*v+X*x2*s)*.001
            def ns(o,r):
                return np.array([unit((r-304)*u+X*o*s) for u in v])
            def end(row):
                r,x,c,k=row
                return ns(x,r) if r>289 else (v*(-1.) if r<275 else X*s+v*-.071)
            a1=end(a);a2=end(b)
            # Normal is split at chrome/rubber boundary. Avoid vertex
            # colour blending across the section bead.
            if not l:
                if min(r1,r2)==297:c1=c2=CORK
                if max(r1,r2)==297:c1=c2=DARK
                if max(r1,r2)==319:c1=c2='40393b'
            for j in range(n):
                ps=[p[j-1],p[j],q[j],q[j-1]]
                cs=[c1,c1,c2,c2]
                nn=[a1[j-1],a1[j],a2[j],a2[j-1]]
                if max(r1,r2)==332 and l<2:
                    d=unit(v[j]+v[j-1]);e=d*R
                    if r1==332:
                        ps=[p[j-1],e,p[j],q[j],q[j-1]]
                        cs=[c1,c1,c1,c2,c2]
                        nn=[a1[j-1],d,a1[j],a2[j],a2[j-1]]
                    else:
                        ps=[q[j],e,q[j-1],p[j-1],p[j]]
                        cs=[c2,c2,c2,c1,c1]
                        nn=[a2[j],d,a2[j-1],a1[j-1],a1[j]]
                    # Use the internal edge between the added point and
                    # the opposite ring, never a sliver along the arc.
                    for ids in ([0,1,4],[4,1,3],[1,2,3]):
                        m.face([ps[u] for u in ids],[cs[u] for u in ids],norm=[nn[u] for u in ids])
                else:m.face(ps,cs,norm=nn)
            kind(m,i,max(k1,k2))
def hub(m,l):
    k=len(m.faces)
    if l==0:
        v=[(0,46,'9e9081'),(8.,46.,'756c65'),(9.5,35.,NICKEL),(23.5,32.,SILVER),
            (23.5,27.,'ada899'),(15.,26.,WIRE),(14.,20.,NICKEL)]
        p=[(r,-h,c) for r,h,c in v]+list(reversed(v))
        pressing(m,p,8,axis=X,ref=Y)
    elif l==1:
        pressing(m,[(0,-46,WIRE),(15,-34,NICKEL),(16,34,NICKEL),(0,46,WIRE)],7,axis=X,ref=Y)
    else:rod(m,-46*X,46*X,17.,WIRE,4)
    kind(m,k,1)
    n=[32,20,10][l]
    for j in range(n):
        # Alternate flanges, with leading and trailing spokes on each
        # flange. Offset the crossings axially at the spoke eye.
        s=2*(j%2)-1
        a=tau*j/n
        t=1 if (j//2)%2 else -1
        end=rot(math.degrees(a),X)@(Y*276.+X*s*1.7)
        start=rot(math.degrees(a)+t*(58 if l==0 else 27),X)@(Y*(18 if not l else 11)+X*s*(30+t*1.7))
        if not l:
            rod(m,start,end,1.115,mix(rgb('a3a9a2'),rgb('d8dbca'),.214*(1+s)),3,mat=1)
        else:
            # Each of these bilateral spoke vanes covers less than a
            # pixel at normal street distance. No cutout texture.
            c='aab1ad' if j%2 else 'b7bab0'
            d=unit(np.cross(X,end-start))*[1,1.52,2.19][l]
            q=np.array([start-d,start+d,end+d,end-d])*.001
            k=len(m.faces)
            m.face(q,c,X);m.face(q,c,-X);kind(m,k,1)
    if not l:
        rod(m,259*Y,277*Y,3.1,DARK,5,(True,False),2)
        rod(m,262*Y,271*Y,3.5,BRASS,6,mat=1)
def wheel(l=0):
    m=finish(l)
    strong(m,l)
    hub(m,l)
    return m
