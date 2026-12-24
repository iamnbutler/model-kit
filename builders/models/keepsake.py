"""A small frame mitred in four, incised with a gilt bead.
Picture origin is the centre of the flat seat facing the room.
The portrait itself stays separate. The easel foot and rear edge
both land exactly on the supporting plane.
"""
from oldpaint import *
from build import part
TILT=-10.
BACK=7.84
FOLD=.1
CARD=(.105,.143)
SADDLE=V(0.,FOLD,BACK*.001)
def seat(wall=False):
    R=rot(0. if wall else TILT,X)
    return R@SADDLE,R
def picture(name,wall=False,**kw):
    p,R=seat(wall)
    return part(name,*p,angles=(0.,0. if wall else TILT,0.),**kw)
# inset from outer edge, depth, colour of the strip ending here, finish
CLOSE=[
 (0,0,'49302a','w'),(0,9.2,'6d402d','w'),(.8,10.75,'8a5135','w'),
 (1.9,11.42,'af7549','w'),(3.34,11.42,'75412b','w'),(4.03,10.73,'4c2721','w'),
 (4.91,10.73,'382220','w'),(5.4,11.64,'a26339','w'),(7.21,13.06,'8f5736','w'),
 (9.98,13.42,'77412a','w'),(12.25,12.63,'5b3026','w'),(13.27,11.46,'432321','w'),
 (13.83,11.46,'3b271e','w'),(14.49,12.29,'986334','b'),(15.23,12.52,'fad896','b'),
 (15.97,12.23,'e2b065','b'),(16.63,11.26,'ba7c3e','b'),(16.63,9.41,'684025','b'),
 (17.24,8.84,'583e2a','w'),(19.7,8.84,'ead8b9','m'),(20.21,8.84,'b19563','m'),
 (22.64,8.84,'f6e5c6','m'),(23.24,8.84,'dec490','m'),(24.03,7.84,'cdac7a','m')]
MID=[CLOSE[i] for i in (0,1,3,5,9,11,14,16,17,19,20,22,23)]
FAR=[CLOSE[i] for i in (0,1,9,14,16,18,22,23)]
def recto(m,lev,wall):
    def ring(dist,z):
        return np.array([V(x,100+y,z)*.001 for x,y in rect(154-2*dist,200-2*dist)])
    profile=[CLOSE,MID,FAR][lev]
    outer=last=ring(*profile[0][:2])
    t=m.tile
    grain=.219
    shifts=V(.0,.021,.038,.055)
    travel=.017
    prev=profile[0][:2]
    for j,(u,v,c,kind) in enumerate(profile[1:]):
        line=ring(u,v)
        dist=math.hypot(u-prev[0],v-prev[1])*.001
        for i in range(4):
            a,b=i,(i+1)%4
            p=np.array([last[a],last[b],line[b],line[a]])
            # Edge length in x or y, arc length across the moulding.
            uv=None
            if kind=='w' and lev!=2:
                uv=np.column_stack((p[:,i%2]+.091+i*.081,np.array([travel,travel,travel+dist,travel+dist])+shifts[i]))*t/grain
            if kind=='m':uv=[(.41*t,.87*t)]*4
            m.face(p,tint(c,(1.,.969,1.011,.979)[i] if kind=='w' else 1.),uv=uv)
        prev=(u,v)
        travel+=dist
        last=line
    m.face(last,'eee0bd',Z,uv=[(.41*t,.87*t)]*4)
    m.face(outer,'684231',-Z,uv=uvbox(.05*t,.089*t,.706*t,.821*t))
    if not lev and not wall:
        for side in (-1,1):
            for y in (34,166):
                a=V(side*66,y,0)*.001
                m.box(a-.00056*Z,V(.015,.0046,.00135),'a37045')
                m.cylinder(a-.00115*Z,a-.00214*Z,.00176,'c39057',8,caps=True)
def easel(m,lev,R):
    # Drop a flared board from the pin, trim both bottom corners
    # with the level table and leave the visible rear face grained.
    pivot=R@V(0.,.138,-.00445)
    top=[pivot+X*x for x in (-.016,.016)]
    t=m.tile
    bottom=[V(x,0.,-.0974)for x in (-.024,.024)]
    a=V(0.,-.00053,.0021)
    z=.00447
    outer=np.array([bottom[0],bottom[1],top[1]-a,top[0]-a])
    inner=outer+z*Z
    for b,n,c in [(outer,-Z,'72412a'),(inner,Z,'624130')]:
        uv=np.column_stack((b[:,1]+.016,b[:,0]+.085))*t/.224
        m.face(b,c,n,uv=uv)
    for i,normal in enumerate((-Y,X,Y,-X)):
        j=(i+1)%4
        m.face([outer[i],outer[j],inner[j],inner[i]],'503425',normal,uv=[(.14*t,.58*t)]*4)
    if lev==2:
        m.box(pivot+Z*.002,V(.044,.012,.008),'875b35',R=R)
    else:
        m.cylinder(pivot-.024*X,pivot+.024*X,.00374,'bb844f',10 if lev==0 else 6)
        for x in (-.020,.020):
            m.box(pivot+x*X+R@V(0,.0068,.0028),V(.0064,.0166,.0036),'ae7440',R=R)
            if not lev:
                s=pivot+x*X+R@V(0,.01245,.0016)
                m.cylinder(s,s-R@Z*.00182,.00156,'d7a45f',8)
    if lev==0:
        # Short woven stay between the kick stand and the back.
        q=R@V(0.,.056,.00032)
        b=mix((bottom[0]+bottom[1])*.5,pivot,q[1]/pivot[1])+.0025*Z
        c=mix(q,b,.5)-.0023*Y
        def tape(at):
            return [at+x*X+y*Y for x,y in rect(.011,.0012)]
        ends=[tape(p)for p in (q,c,b)]
        for u,v in zip(ends,ends[1:]):
            for i,n in enumerate((-Y,X,Y,-X)):
                j=(i+1)%4
                m.face([u[i],u[j],v[j],v[i]],'725537',n,uv=[(.41*t,.87*t)]*4)
def build(lev=0,wall=False):
    blank=painted(lev)
    recto(blank,lev,wall)
    if wall:return blank
    m=painted(lev)
    R=rot(TILT,X)
    m.put(blank,R=R)
    easel(m,lev,R)
    return m
def make(add):
    add('gilt-mount','Gilt slip portrait frame','Objects',
        'frame photograph portrait image print easel gilt picture mount mat walnut bedside tabletop wall miter mitre hinge',
        'A walnut frame with a narrow gilt slip around the mount. Seat a 105 × 143 mm print at (0, 100, 7.84) mm before tilting −10° about X. The wall states are upright.',
        build,(24,13),base=('easel','On the easel'),states=[
        ('room','Room','Thinner detail on the brass slip.',lambda:build(1)),
        ('distant','Distant','The three bearing edges retained.',lambda:build(2)),
        ('wall','Wall','Mount flush to a wall at Z zero.',lambda:build(0,True)),
        ('wall-room','Wall across room','For a row of small prints.',lambda:build(1,True)),
        ('wall-distant','Distant wall','Untextured upright frame.',lambda:build(2,True))],
        summary='The face can take a separate, thin print. Pivot at the centre of the bottom rear edge in all six states.')
