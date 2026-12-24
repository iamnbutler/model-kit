"""A hatchet with an open, punched eye in the forged head.

The origin is the centre of the cutting edge. The poll is up, the
haft runs to the right. Preserve this orientation for hanging or for
the matching wedge cut. Lengths here in mm. One material in the GLB.
"""
from math import tau,cos,sin,pi
import numpy as np
from mesh import X,Y,Z,V,tint,rgb,unit
from pollmetal import blank,timber,metal,SIZE
from shapely import Polygon,constrained_delaunay_triangles
from functools import lru_cache
from woodround import TOE,DEPTH,STEP
NAME='lb-ash-hand-axe'
HALF=21.341
HUB=115.651
EYE=(19.673,14.624)
HILT=449.42
STATES=['near','room','distant']
NUM=[12,8,6]
def bore(l):
    n=NUM[l]
    a=np.arange(n)*tau/n
    return np.stack([np.cos(a)*EYE[0],np.sin(a)*EYE[1]],1)
def point(y,width,left,right,c,bend,n):
    assert c>0 and width>c*.576
    # Square shouldered octagons, with two longer faces.
    along=np.linspace(0.,1.,n+1)
    def loc(x,z):return V(x,y+bend*(.002311*z*z+.0092*z),z)
    a=left+c;b=right-c
    side=width-c*.576
    q=[loc(side,left),loc(width,a),loc(width,b),
       loc(side,right),loc(-side,right),loc(-width,b),loc(-width,a),loc(-side,left)]
    q=q[:2]+[loc(width,a+t*(b-a))for t in along[1:-1]]+q[2:6]+[loc(-width,b+t*(a-b))for t in along[1:-1]]+q[6:]
    return np.asarray(q)
def forging(l):
    pts=[
      (.0,TOE-.011,-50.739,50.971,.348,1.),
      (3.11,TOE-.011+3.11*STEP,-50.662,50.22,.631,.917),
      (15.193,TOE-.016+15.193*STEP,-49.472,49.526,1.238,.522),
      (22.71,4.724,-48.43,48.695,1.682,.421),
      (31.411,5.837,-45.878,47.329,1.841,.294),
      (54.136,9.717,-34.614,44.819,2.513,.127),
      (58.339,11.474,-31.215,38.711,2.814,.077),
      (76.127,16.95,-27.748,28.036,3.144,.0),
      (83.31,HALF,-27.834,27.834,3.624,.0),
      (147.991,HALF,-27.834,27.834,3.624,.0),
      (152.76,20.896,-27.38,27.38,3.68,.0),
      (160.58,20.81,-27.18,27.18,3.67,.0),
      (162.17,19.162,-25.767,25.767,2.382,.0)]
    use=[range(len(pts)),[0,2,4,5,7,8,9,11,12],[0,2,5,8,9,12]][l]
    # Keep the middle of the bit at Z zero. Its wedge is narrower
    # than the cut for its full height, at all three distances.
    n=[4,2,2][l]
    tips=[]
    for i in use:
        p=point(*pts[i],n)
        for j in (1+n//2,4+n+n//2):
            p[j,2]=.0
            p[j,1]=pts[i][0]
        tips.append((i,p))
    return tips,n
def steel(m,l):
    hoops,n=forging(l)
    def draw(points,ink,direction,mode='edge',flag=None):
        p=np.array(points)
        w=p.copy()
        # Orient each face in the plane with the largest projection.
        # At the shoulder the radius points sideways even when the
        # face turns out through the cheek. Use its geometric axis.
        main=np.argmax(abs(np.cross(p[1]-p[0],p[-1]-p[0])))
        if main==1:w[:,1]=p[:,1].mean()+.561*w[:,0]
        if main==2:w[:,2]=p[:,2].mean()+w[:,0]*.781
        uv=[metal(v,l)for v in w]
        # Keep the outer edge of the poll several texels away from
        # the start of the chart. The tip receives a bright bevel.
        uv=np.clip(uv,V(6.,96.)*(SIZE[l]/256.),V(250.,252.)*(SIZE[l]/256.))
        m.face(p*.001,ink,direction,uv=uv,smooth=flag)
    # Eye walls share all interface points with the forged head.
    cut=bore(l)*1.00069+V(HUB,.0)
    iron='5e6363'if l==2 else'fafbf8'
    shade='454953'if l==2 else'e0e2dd'
    light='adaea6'if l==2 else'ffffff'
    for a,b in zip(cut,np.roll(cut,-1,axis=0)):
        q=np.asarray([V(-HALF,*a),V(HALF,*a),V(HALF,*b),V(-HALF,*b)])
        d=V(.0,HUB,.0)-q.mean(0)
        draw(q,tint(shade,.746),d)
    for (j,p),(_,q)in zip(hoops,hoops[1:]):
        if j==8:
            for s in [-1.,1.]:
                r=p[abs(p[:,0]-s*HALF)<.0001,1:]
                h=q[abs(q[:,0]-s*HALF)<.0001,1:]
                area=Polygon(np.vstack([r,h[::-1]]),[cut])
                assert area.is_valid
                for a in constrained_delaunay_triangles(area).geoms:
                    tri=[V(s*HALF,u,v)for u,v in list(a.exterior.coords)[:-1]]
                    draw(tri,iron,s*X)
        for i in range(len(p)):
            a=(i+1)%len(p)
            if j==8 and abs(abs(p[i,0]+p[a,0])-2.*HALF)<.00001:continue
            patch=np.array([p[i],p[a],q[a],q[i]])
            axis=patch.mean(0)
            axis[1]=.0
            shoulder=(abs(p[i,0]-p[a,0])>.0001)
            ink=(light if j<2 or j>10 else iron if not shoulder else shade)
            draw(patch,ink,axis,flag=('iron',j) if (not shoulder and j<=7)else None)
    # The two lowest faces follow a very shallow curve. Span the
    # edge on matching intervals so no triangle closes the curve.
    for sign,(_,ring)in [(-1,hoops[0]),(1,hoops[-1])]:
        right=ring[:n+3]
        left=ring[n+3:][::-1]
        for i in range(len(left)-1):
            draw([left[i],right[i],right[i+1],left[i+1]],light if sign<0 else iron,Y*sign)


def shank(l):
    spec=[
        (-25.121,.0,.947,.931),
        (-23.723,.0,1.,1.),
        (21.372,.0,1.,1.),
        (31.483,.0,1.003,.983),
        (67.28,-.973,.99,.897),
        (114.96,-3.619,.937,.831),
        (166.72,-9.461,.908,.793),
        (224.2,-16.197,.863,.737),
        (298.92,-24.211,.807,.713),
        (356.681,-30.176,.859,.781),
        (387.214,-34.643,.88,.815),
        (407.18,-39.922,.97,.857),
        (429.763,-46.178,1.105,.928),
        (444.49,-49.811,1.081,.941),
        (HILT,-50.296,.861,.786)]
    chosen=[range(len(spec)),[0,1,2,4,6,8,10,12,14],[1,2,6,8,10,12,14]][l]
    count=NUM[l]
    for i in chosen:
        x,v,a,b=spec[i]
        xy=bore(l)*V(a,b)+V(v+HUB,.0)
        p=np.column_stack([x+np.zeros(count),xy])
        yield i,p
def haft(m,l):
    pieces=list(shank(l))
    n=NUM[l]
    def ink(i,j):
        t='ae6733' if i<2 else ('914526' if i>10 else 'c28145')
        return tint(t if l==2 else 'fffcf1',.947+.049*cos(.776*i+3.161*j))
    for (i,p),(k,q)in zip(pieces,pieces[1:]):
        for j in range(n):
            z=(j+1)%n
            poly=np.array([p[j],q[j],q[z],p[z]])
            d=poly.mean(0)-.5*(p.mean(0)+q.mean(0))
            uv=[timber(pt,v/n,l)for pt,v in zip(poly,[j,j,j+1,j+1])]
            col=[ink(i,j),ink(k,j),ink(k,z),ink(i,z)]
            m.face(poly*.001,col,d,uv=uv,smooth='shaft' if i in range(1,13) else None)
    for sign,q in [(-1,pieces[0][1]),(1,pieces[-1][1])]:
        u=q.mean(0)
        uv=[(V(96.,42.)+(pt-u)[1:]*1.78)*(SIZE[l]/256.)for pt in q]
        m.face(q*.001,'a16b38'if l==2 else'ffe1ab',X*sign,uv=uv)
def profile(m):
    # At distance the iron and the haft meet at a shared burnished
    # shoulder. A second opening on the far cheek is filled by the
    # end grain. Do not spend an extra loop on the inside of the eye.
    def zxy(y,w,z,h):
        half=V(w,y+h,z)
        p=np.array([V(w,y+h,-z),V(w,y,.0),half])
        return np.vstack([p,p[::-1]*V(-1.,1.,1.)])
    def body(y,w,z):
        return np.array([V(x*w,y,j*z)for x,j in [(1,-1),(1,1),(-1,1),(-1,-1)]])
    r0=zxy(.0,TOE-.011,50.4,5.913)
    r1=zxy(DEPTH,TOE-.016+DEPTH*STEP,49.,2.617)
    r2=body(81.,HALF,27.6)
    r3=body(162.,HALF,27.6)
    m.face(r0[[0,1,4,5]]*.001,'c0c1b4',-Y)
    m.face(r0[[1,2,3,4]]*.001,'c0c1b4',-Y)
    def side(p):
        q=p.mean(0)
        q[1]=.0
        return q
    for i in range(6):
        j=(i+1)%6
        points=np.array([r0[i],r0[j],r1[j],r1[i]])
        m.face(points*.001,'a4a5a0',side(points))
    for i,(a,b)in enumerate([(0,2),(2,3),(3,5),(5,6)]):
        j=(i+1)%4
        p=np.array([r1[z%6]for z in range(a,b+1)]+[r2[j],r2[i]])
        # Fan from the upper corner, beyond all near-collinear
        # vertices of the cutting edge.
        p=np.roll(p,1,axis=0)
        m.face(p*.001,'555b5b',side(p))
        if i%2:
            m.face(np.array([r2[i],r2[j],r3[j],r3[i]])*.001,'434744',Z*(2.-i))
    m.face(r3*.001,'777773',Y)
    def end(x,y,a,b):
        return np.array([V(x,y+h*a,j*b)for h,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
    for s in (1.,-1.):
        a=end(s*HALF,HUB,*EYE)
        edge=np.array([r2[0],r2[1],r3[1],r3[0]])*V(s,1.,1.)
        for i in range(4):
            j=(i+1)%4
            m.face(np.array([edge[i],edge[j],a[j],a[i]])*.001,'565b58',X*s)
        if s<0:
            m.face(a*.001,'955735',-X)
            continue
        shaft=V(.0,HUB,.0)
        for x,dy,ys,zs,c in [(172.,-11.,17.5,11.8,'9f5b30'),
            (337.,-29.,16.,11.,'bd7640'),(393.,-36.,18.,12.,'c57b3b'),
            (426.,-44.,21.,13.,'913820'),(449.,-49.9,18.,12.,'bb6e32')]:
            q=end(x,HUB+dy,ys,zs)
            for i in range(4):
                j=(i+1)%4
                box=np.array([a[i],a[j],q[j],q[i]])
                m.face(box*.001,c,box.mean(0)-.5*(a.mean(0)+q.mean(0)))
            a=q
        m.face(a*.001,'dc9650',X)
    return m
def build(l=0):
    m=blank(l)
    if l==2:return profile(m)
    steel(m,l)
    haft(m,l)
    return m
def make(add):
    add(NAME[3:],'Ash hand axe','Tools',
       'wood axe hatchet hand kindling cutting blade forged iron splitting adze tool haft',
       'A short curved ash handle passes through the eye. Pivot in the middle of the cutting edge. The poll is up. The grip lies along positive X.',
       build,(-34.,34.),summary='A punched iron head with a bright curved bit and a trace of red ochre at the heel of the worn handle.',
       states=[('room','Room','The same eye and bevel with smaller maps.',lambda:build(1)),
        ('distant','Distance','One connected volume in vertex colour.',lambda:build(2))],
       base=('near','Close'))
