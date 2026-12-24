"""A small cotton headrest. A narrow filled welt follows all four seams.
Bottom-centre pivot. Width along X, open diamond stitching toward +Y.
"""
from facing import *
from build import part
from scipy.interpolate import RectBivariateSpline
from pavers import ramp
from scipy.special import expit
W=.58
D=.429
BASE='eddac0'
def square(u,v):
    # Inward draw of broad edges, a slight bias in the ticking and small
    # corners which rise as the stuffing pulls against the seam.
    u=np.asarray(u);v=np.asarray(v)
    edge=1.-u*u;cross=1.-v*v
    c=abs(u*v)**3
    x=.5*W*u*(.932+.056*v**4-.021*c*c)
    z=.5*D*v*(.903+.082*u**4-.028*c*c)
    x+=.00275*np.cos(8.62*v+u*3.4)*abs(u)**3+.0016*np.cos(23*v+2*u)*u**4
    z+=.00321*np.sin(10.7*u-2.*v)*v**4+.00174*np.cos(19.2*u+7.1*v)*v**2+.008*u
    y=.056+.00947*np.sin(u*4.21-v*2.84)+.0038*np.sin(v*11.46+2.81*u)+.006*c
    y+=.0038*np.sin(16*u+4*v+.281)*v**6+.0041*np.sin(13*v-2.85*u)*u**4
    y+=.016*u**4*v**3
    return np.stack((x,y,z),axis=-1)
def textile(u,v,top):
    q=square(u,v)
    x,_,z=np.moveaxis(q,-1,0)
    d=np.maximum(0.,(1.-u*u)*(1.-v*v))
    cover=d**.549
    if top:
        # A shallow depression in the centre and gathers leading out into
        # the corners. Diagonal puckers in the cloth are not symmetry-matched.
        x0=x-.016;z0=z-.018
        well=np.exp(-(x0/.116)**2-(z0/.077)**2)
        h=.0027+.097*cover-.039*well
        h+=.0086*np.sin(4.51*u+3.42*v)*d+.0051*np.sin(13*v+3.24*u)*d
        for s,k,a,b,c in [(1,-1,.82,21,.028),(-1,-1,1.26,26,.024),(1,1,.93,24,.019),(-1,1,.787,18,.024)]:
            t=(s*u+k*v)*.5
            ridge=(s*u-k*v)-.064*np.sin(t*5.82)
            h-=c*np.exp(-((ridge*a)/.083)**2-((t-.659)/.346)**2)
            h+=.0041*np.sin(b*ridge+3.2*t)*np.exp(-((t-.776)/.235)**2)
        # A light diagonal quilting stitch nips the face in a little.
        rr=np.cos(x*102.46-z*88.32)*np.cos(x*102.46+z*88.32)
        h-=.00321*rr**10
        h=.00268+ramp(d,.001,.054)*(h-.00268)
        q[...,1]+=np.maximum(.00268,h)
    else:
        q[...,1]=np.maximum(0.,q[...,1]-.00271-cover*.093)
    return q
def stamp(lev):
    w,h=556,430
    y,x=np.mgrid[:h,:w]+.5
    x=.638*(x-w*.5)/w
    z=.493*(y-h*.5)/h
    a=x*102.46/pi; b=z*88.32/pi
    mint=(1.-ramp(np.maximum(abs(2*x/W),abs(2*z/D)),.78,.901))
    def line(u,v):
        band=np.abs(u-np.rint(u))
        pulled=np.exp(-(band/.051)**2)*(.024+.063*ramp(np.cos(71*v),-.61,.34))
        leaf=np.exp(-((band-.079)/.066)**2)*.036
        return leaf-pulled
    grid=mint*(line(a+b,a-b)+line(a-b,a+b))
    t=np.abs(np.cos(a*pi)*np.cos(b*pi))
    rosette=t**27*.076*mint
    tone=rumple(x,z,.631,3491)+grid-rosette
    shade=rgb(BASE)*tone[:,:,None]
    p=quantise(shade)
    if lev:p=p.convert('RGB').resize((218,168),Image.Resampling.LANCZOS).quantize(42,dither=Image.Dither.NONE)
    return p
def rest(lev=0):
    if lev<2:
        img=stamp(lev)
        m=Fabric(img,.638/img.width,lev,rough=.871,ao=.0284)
        m.both=False
        base=rgb('ffffff')
        uv=lambda p:(np.asarray(p)[...,[0,2]]/[.638,.493]+.5)*img.size
    else:
        m=Mesh(rough=.866)
        base=rgb(BASE)
        uv=lambda p:np.zeros((*np.asarray(p).shape[:-1],2))
    cols,rows=[(18,14),(10,8),(6,5)][lev]
    def steps(n):
        x=np.linspace(-1,1,n+1)
        return .296*x+.704*np.sin(pi*.5*x)
    u,v=np.meshgrid(steps(cols),steps(rows))
    sides=[]
    for top in [True,False]:
        p=textile(u,v,top)
        sides.append(p)
        g=object()
        if not top and lev<2:
            # The backing lies flat against a seat. Retain the perimeter
            # and the start of the curve with a much sparser centre.
            from scipy.spatial import Delaunay
            jj,ii=np.mgrid[:rows+1,:cols+1]
            sel=(ii==0)|(jj==0)|(ii==cols)|(jj==rows)
            sel|=((ii%3)==2)&((jj%3)==2)
            uvw=np.stack([u,v],2)[sel]
            f=Delaunay(uvw).simplices
            for q in p[sel][f]:
                m.face(q,base*.984,uv=uv(q),smooth=g)
            continue
        for j in range(rows):
            for i in range(cols):
                ix=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
                q=p[tuple(np.array(ix).T)]
                if not top:q=q[[0,3,2,1]]
                if (j+i)%2:q=np.roll(q,1,axis=0)
                m.face(q,base if top else base*.984,uv=uv(q),smooth=g)
    def edge(v):
        return np.concatenate([v[:-1,0],v[-1,:-1],v[:0:-1,-1],v[0,:0:-1]])
    a,b=map(edge,sides)
    middle=(a+b)*.5
    run=np.roll(middle,-1,axis=0)-np.roll(middle,1,axis=0)
    outside=np.cross(run,Y)
    outside/=np.linalg.norm(outside,axis=1,keepdims=True)
    stages=[(a,.933)]
    if not lev:stages.extend([(middle+outside*.00291,.847)])
    elif lev==1:stages.append((middle+outside*.002,.895))
    stages.append((b,.926))
    for (hi,c),(lo,d) in zip(stages,stages[1:]):
        group=object()
        for i in range(len(hi)):
            q=np.array([hi[i-1],lo[i-1],lo[i],hi[i]])
            m.face(q,[base*c,base*d,base*d,base*c],outside[i-1],uv=uv(q),smooth=group)
    return m
def make(add):
    add('quilted-rest','Diamond-stitched headrest','Textiles','pillow cushion headrest quilting daybed ecru linen welt sofa bed bolster',
        'A small headrest with a compressed underside and a shallow hollow in the quilted face. Height from the back surface, long edge along X.',
        rest,(23,43),states=[('room','Room','One welt and a lighter face pattern.',lambda:rest(1)),
        ('distant','Distant','Unprinted with the same dent and tucked corners.',lambda:rest(2))])
