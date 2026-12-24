"""Fine coils taken off the foot of a turned pot. Modelled as a single
triangular shaving, thick at the root and crumbling at the ends."""
from mesh import *
from colors import *
from build import part
import random
PALE=('935542','cc845e','f6bd8a','e8a879')
IVORY=('957054','d2ad79','fce3af','e3c08f')
RUST=('723e32','b06442','db8c61','cb7253')

def fold(m,points,c,rough=False):
    group=[None,object(),object()]
    def row(j):return points[j]*.001
    for j in range(len(points)-1):
        p,q=row(j),row(j+1)
        ctr=(p.mean(axis=0)+q.mean(axis=0))*.5
        for i in range(3):
            a=[p[i-1],p[i],q[i],q[i-1]]
            tone=[c[0],c[1],c[2]][i]
            fade=1.-.134*abs(j/(len(points)-1)-.58)-.078*(j%2 if rough else 0)
            col=tint(tone,fade)
            m.face(a,[col,col,tint(col,1.029),tint(col,1.029)],np.mean(a,axis=0)-ctr,smooth=group[i])
    m.face(row(0),c[3],(row(0)-row(1)).mean(axis=0))
    m.face(row(-1),c[3],(row(-1)-row(-2)).mean(axis=0))
def curl(l=0,s=0):
    m=Mesh(rough=.871,ao=.009 if not l else .007)
    seq=[]
    for q in np.linspace(0.,1.,[27,14,9][l] if not s else [18,10,6][l]):
        t=(q**1.12)*tau*(1.51 if not s else .856)-1.11
        out=V(sin(t),0.,cos(t))
        r=(7.+18.94*q) if not s else (10.3+8.2*q)
        a=(.22+.78*np.sin(pi*(.076+.871*q))**.638)
        if q==1:a=.346
        if not s:
            x=r*(1.+.13*cos(2*t+.24))+.61*cos(4*t+.236)
            w=(2.13+.42*sin(5*t))*a
            h=(9.7-.84*q+1.13*cos(t*4.2)+.47*cos(t*7.2))*a
            lift=max(0.,1.42*np.sin(2.*t+2.)-.46)+5.48*max(0.,.194-q)
        else:
            x=r*(.947+.047*cos(3*t))
            w=(1.81+.47*sin(5*t))*a
            h=(7.171+1.62*cos(t*3.6))*a
            lift=max(0.,2.1*cos(t*1.71)-.69)
        mid=x*out+lift*Y
        tip=(.1+.273*sin(2.37*t))*w*out
        seq.append(np.array([mid-w*.56*out,mid+tip+h*Y,mid+w*.61*out]))
    fold(m,seq,IVORY if s else PALE)
    return m
def flake(m,r,x,z,size,c):
    a=V(x*.001,0.,z*.001)
    s=size*.001
    p=[a+V(u*s*r.uniform(.74,1.14),0.,v*.61*s)for u,v in circle(5,r.uniform(0.,4.7))]
    top=a+V(s*.183,s*.771,-s*.098)
    for j in range(len(p)):
        m.face([p[j-1],p[j],top],[c[0],c[1],c[2]],Y)
    m.face(p,c[0],-Y)
def strips(l=0):
    r=random.Random(884)
    m=Mesh(rough=.867,ao=.007)
    for i,(x,z,phi,length,width) in enumerate([(0.,-12,3,55.,5.76),(-8,5,-11,36.,4.64),(17,7,-53,25.,3.62)]):
        seq=[]
        for u in np.linspace(0,1,[12,7,4][l]):
            dx=(u-.5)*length
            tail=1.-((u-.5)*1.87)**4
            w=width*tail
            dz=5.12*cos(u*5.+.947*i)
            y=max(0.,1.92*sin(2.*tau*u+i)-.772)
            tilt=.41*cos((1.3*u+.471*i)*tau)
            profile=np.array([V(dx,y+max(0,tilt),dz-.52*w),
                V(dx,y+(.48-.29*tilt)*w+1.36,dz+.028*w),
                V(dx,y+max(0,-tilt),dz+.51*w)])
            seq.append(profile@rot(phi).T+V(x,0,z))
        fold(m,seq,[RUST,PALE,IVORY][i],True)
    for j,(x,z,radius) in enumerate([(-20,-2,1.4),(22,-4,2.5),(-28,9.42,1.88),(-23,14,2.1),(-5,15,1.44),
                           (2,15,2.1),(8,-5,1.24),(25,14,1.89),(29,-5.62,2.27)]):
        if l and j%2:continue
        if l==2:continue
        flake(m,r,x,z,radius,[PALE,RUST,IVORY][j%3])
    return m
def make(add):
    for key,title,tag,desc,fn in [
        ('foot-ribbon','Long clay paring','coil spiral curl shaving orange','A thin loop of terracotta trimmed from the foot of a pot.',curl),
        ('buff-curl','Pale clay curl','pale buff curl shaving scroll','An open, broken loop of pale clay.',lambda l=0:curl(l,1)),
        ('short-trims','Short trimmings','offcuts shavings crumbs dust','Three curled ribbons, with a few brittle chips between them.',strips)]:
        add(key,title,'Tools','pottery workshop sweep debris floor clay trimmings wheel '+tag,
            desc+' Set the foot of the piece directly on the work surface.',fn,(16,42),
            states=[('room','Room','Fewer segments.',lambda b=fn:b(1)),
                    ('distant','Distant','Just the broad shapes for groupings.',lambda b=fn:b(2))],
            summary='Solid closed forms without transparency. A narrow triangular cut catches the light along one edge.')
