"""A hollow right-angle brass draw tap. The throat replaces an
opening in both walls. The turn key rises from one flat of the
casting. All three use the same edges and have no internal caps.
"""
from stavebody import *
from mesh import circle
BRASS='bb7d3c'
SUN='e1a84c'
CUT='ecba63'
AGING='718566'
OXIDE='596f5a'
NAIL='755135'
SALT='9b632e'
SADDLE='5b3c29'
HOLE='372a20'
DEEP='251b19'
@dataclass
class Mouth:
    c:np.ndarray
    uv:np.ndarray
    pigment:np.ndarray
    n:int
    def frame(self,x,y):
        v=(y-self.c[0,1])/(self.c[2,1]-self.c[0,1])
        width=mix(self.c[1,0],self.c[2,0],v)
        u=x/(2.*width)+.5
        w=np.array([(1.-u)*(1.-v),u*(1.-v),u*v,(1.-u)*v]).T
        assert np.min(w)>0.
        return w@self.c,w@self.uv,w@self.pigment
    def collar(self,obj,offset,sg=1):
        loc,uv,pig=self.frame(offset[:,0],TAP+offset[:,1])
        p=np.vstack([self.c,loc])
        u=np.vstack([self.uv,uv])
        c=np.vstack([self.pigment,pig])
        step=self.n//4
        assert self.n in [8,4]
        for a in range(4):
            b=(a+1)%4
            i=4+a*step
            j=4+b*step
            if step==1:rows=[[a,b,j,i]]
            else:rows=[[a,b,i+1],[a,i+1,i],[b,j,i+1]]
            for q in rows:
                assert np.cross(p[q[1]]-p[q[0]],p[q[-1]]-p[q[0]])[2]>0.
                obj.face(p[q],c[q],Z*sg,u[q])
        return loc

def grip(m,p):
    # The corners of the flat are ordered along -X and +Z.
    c=p.mean(0)
    def section(x,y,d,t):
        return c+np.array([[x,y,-d],[-x,y,-d],[-x,y,d],[x,y,d]])+[.0,.0,t]
    if m.l==0:
        profile=[(10.,4.,10.,.0,OXIDE),(10.,10.6,10.,.0,SALT),
          (8.,12.3,8.,.0,CUT),(6.2,12.3,6.2,.0,NAIL),(5.9,25.1,6.,.0,BRASS),
          (9.,27.4,6.5,.0,OXIDE),(43.8,28.,5.5,.0,SADDLE),
          (48.1,29.2,6.7,.0,BRASS),(49.3,39.7,7.6,.0,SUN),
          (43.3,41.,5.7,.0,AGING),(11.4,42.,5.5,.0,BRASS),
          (8.4,42.9,4.3,.0,CUT)]
    elif m.l==1:
        profile=[(7.7,4.,7.,.0,OXIDE),(6.5,25.,6.5,.0,BRASS),
          (47.,27.,6.7,.0,NAIL),(47.,39.,7.,.0,BRASS),(11.4,39.4,5.3,.0,SUN)]
    else:
        profile=[(5.,24.,7.,.0,NAIL),(43.,27.,7.,.0,BRASS),(43.,39.,7.,.0,SUN)]
    for x,y,d,t,color in profile:
        up=section(x,y,d,t)
        key=kit.BLUE if color in [AGING,OXIDE]else kit.GOLD
        for i in range(4):
            j=(i+1)%4
            m.face([p[i],p[j],up[j],up[i]],tint(color,[1.03,.918,1.045,.965][i]),uv=key)
        p=up
    m.face(p,AGING if m.l==0 else SUN,Y,kit.BLUE if m.l==0 else kit.GOLD)

def sink(m):
    n=[8,4,4][m.l]
    u=circle(n,-pi/2.-pi/n)
    x,y=u.T
    outer,inner=[Mouth(*m.walls[a],n)for a in (False,True)]
    center=V(.0,TAP,measure(TAP))
    upright=outer.collar(m,u*[38.1,36.4])
    inside=inner.collar(m,u*(7.9 if m.l<2 else 6.4),-1.)
    def neck(d,r):
        return center+np.column_stack((x*r,y*r,np.full(n,d)))
    def bend(angle,ray,r):
        s,c=sin(angle),cos(angle)
        loc=center+V(.0,31.*(c-1.)-ray*s,73.+31.*s+ray*c)
        return loc+np.column_stack((x*r,y*(r*c),y*(r*s)))
    path=[]
    def to(p,color,metal=kit.GOLD,smooth=None,knob=False):
        path.append((p,color,metal,smooth,knob))
    full=m.l==0
    if full:
        to(neck(6.7,38.5),SADDLE,kit.RUST)
        to(neck(8.7,37.8),SALT)
        to(neck(9.447,31.),SUN)
        to(neck(13.,32.),OXIDE,kit.BLUE)
        to(neck(13.77,23.4),BRASS)
        to(neck(19.,18.1),AGING,kit.BLUE)
        to(neck(22.3,17.7),SUN)
        to(neck(23.37,19.7),SALT)
        to(neck(28.,19.7),BRASS)
        to(neck(28.1,17.7),NAIL)
    elif m.l==1:
        to(neck(10.,37.),SADDLE,kit.RUST)
        to(neck(13.,21.),BRASS)
        to(neck(26.,16.3),AGING,kit.BLUE)
    else:to(neck(20.,15.4),SALT)
    to(neck(55.,17.7),BRASS,kit.GOLD,None,True)
    if full:
        to(neck(57.1,16.3),SUN)
        to(neck(59.6,12.5),SALT)
    to(neck(73.,12.2),BRASS,kit.GOLD,'curve')
    q=[4,2,2][m.l]
    for i in range(q):
        a=(i+1)*pi/(2*q)
        to(bend(a,0.,12.2),BRASS,kit.GOLD,'curve')
    if full:
        to(bend(pi/2.,12.,12.64),AGING,kit.BLUE)
        to(bend(pi/2.,13.,14.37),NAIL)
        to(bend(pi/2.,22.,14.3),BRASS)
        to(bend(pi/2.,23.17,11.6),SUN)
    else:to(bend(pi/2.,22.,14.4),BRASS)
    to(bend(pi/2.,22.,8.38),OXIDE,kit.BLUE)
    if m.l==0:to(bend(pi/2.,17.2,8.18),NAIL,kit.RUST)
    to(bend(pi/2.,0.,7.614),HOLE,kit.DARK)
    for i in reversed(range(q)):
        a=i*pi/(2*q)
        to(bend(a,0.,7.614),DEEP,kit.DARK,'channel')
    to(inside,DEEP,kit.DARK)
    old=upright
    for j,(row,color,pig,g,k)in enumerate(path):
        for i in range(n):
            a=(i+1)%n
            f=[old[i],old[a],row[a],row[i]]
            if k and i==n//2:
                grip(m,np.array(f))
                continue
            t=tint(color,1.+.043*sin(13.7*i+1.293*j))
            if j==1 and i in (2,5)and m.l==0:t=rgb(AGING)
            m.face(f,t,uv=pig,smooth=g)
        old=row
    return m
def far(t):
    # One angular projection replacing the tap, joined by a complete
    # edge loop to the front flat. The reduced casting has a blind
    # end. Use one of the three bored taps on approaches to the yard.
    p,u,c=t.walls[False]
    t1,t2=143.,206.
    v0=V(-26.,t1,.0)
    q0=np.array([v0,V(26.,t1,.0),V(26.,t2,.0),V(-26.,t2,.0)])
    q1=np.array([V(-18.,92.,379.),V(18.,92.,379.),V(17.,182.,391.),V(-17.,182.,391.)])
    # Orthogonal on the flat, just as in the two corner triangles.
    uv=[];tint0=[]
    for v in q0:
        h=(v[1]-p[0,1])/(p[3,1]-p[0,1])
        w=mix(p[1,0],p[2,0],h)
        s=.5+.5*v[0]/w
        def bilinear(z):return mix(mix(z[0],z[1],s),mix(z[3],z[2],s),h)
        v[2]=bilinear(p)[2]
        uv.append(bilinear(u))
        tint0.append(bilinear(c))
    for i in range(4):
        j=(i+1)%4
        t.face([p[i],p[j],q0[j],q0[i]],[c[i],c[j],tint0[j],tint0[i]],Z,[u[i],u[j],uv[j],uv[i]])
        t.face([q0[i],q0[j],q1[j],q1[i]],['ae7635','dfa64e','ffd37a','c78b3a'][i],None,kit.GOLD)
    t.face(q1,'c78e42',Z,kit.GOLD)
    return t.m
def barrel(level=0):
    if level==3:return far(Tub(level).build())
    return sink(Tub(level).build()).m

def make(add):
    add('oak-rain-butt','Oak rain butt','Containers',
        'rain barrel tub garden tap spigot vessel staves oak water cooper brass iron hoop yard catchment gutter',
        'An open oak water butt with four worn hoops, an uneven rim and a curved brass tap. Place the base on the ground with the tap towards +Z. The head of the staves is about 800 mm high.',
        barrel,(32.,22.),summary='One opaque draw. Open tap on the three larger sizes. Fill at 752 mm with a regular polygon of apothem 241 mm. The front flat runs along X.',
        base=('empty','At the pump'),
        states=[
          ('room','By the door','Twelve staves around the water line, with worn hoops in the wood atlas and an open tap.',lambda:barrel(1)),
          ('distant','Across the garden','Eight flats on the water line. The inlet and tap are still open. Use a smaller sheet of colour beyond the gate.',lambda:barrel(2)),
          ('horizon','From a hill','A seven-sided water line. The bowl stays open and the projecting tap is solid. Use for a yard no more than a few pixels high.',lambda:barrel(3))])
