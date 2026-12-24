"""Segmented arches for residential entrances, signboards and covered walks.
Small units use an elliptical reveal and an oversize, tapering keystone.
"""
from mesh import *
from colors import *
from mortar import grit,render,paste,white
from surfaces import inset,board
from plaster import enamel_strip
from build import part
from projectors import rebate
from jambs import close
import random

def arc(x,y,a,b,t):
    return V(x+a*cos(t),y+b*sin(t),0)

def surround(m,x,y,rx,ry,d,z,t,uv,n=13,key=.037,gap=.003,back=0,seed=11):
    # Radial joints with tapered undersides. Gaps are bedded on mortar.
    rng=random.Random(seed)
    at=lambda a,b,V0=0:arc(x,y,rx+b,ry+b,a)+V0*Z
    for j in range(n):
        a,b=pi*j/n,pi*(j+1)/n
        k=(j==n//2 and n%2)
        extra=key if k else 0
        dep=z+extra*.5
        delta=gap/(2*rx)
        ia,ib=a+delta,b-delta
        u,v=ia-(.03 if k else 0),ib+(.03 if k else 0)
        if j==n//2-1:u,v=ia,ib-.03
        if j==n//2+1:u,v=ia+.03,ib
        u0=at(ia,-extra*.38,dep)
        u1=at(ib,-extra*.38,dep)
        v0=at(u,d+extra,dep)
        v1=at(v,d+extra,dep)
        U0=at(a,0,back)
        U1=at(b,0,back)
        V0=at(a,d,back)
        V1=at(b,d,back)
        texture=uv(rng,j)
        shade=rng.uniform(.921,1.084)
        m.face([u0,v0,v1,u1],tint(t,shade),Z,uv=texture)
        centre=V(x,y,0)
        m.face([u0,u1,U1,U0],'9f8270',centre-(u0+u1)/2+Z*dep)
        m.face([v0,V0,V1,v1],'c8a780',v0+v1-centre*2)
        m.face([u0,U0,V0,v0],'9b7c5e',u0-u1)
        m.face([u1,U1,V1,v1],'ad9178',u1-u0)
    return m

def halfdisc(m,x,y,w,h,z,c,uv,n=16,N=Z):
    o=V(x,y,z)
    for j in range(n):
        a,b=pi*j/n,pi*(j+1)/n
        p=[o,o+arc(0,0,w,h,a),o+arc(0,0,w,h,b)]
        m.face(p,c,N,uv=[uv(u-x,v-y) for u,v,*_ in p])

def floret():
    p=Paint(216,96,ss=4,bg='72412a')
    p.grad((0,0,216,96),'663828','d48236')
    q=random.Random(91)
    for i in range(51):
        x=4.3*i
        p.line([(x,1),(x,95)],q.choice(['904b2f','a25732','e6a75d']),q.uniform(.41,2.417))
    for i in range(8):
        a=pi*(i+.5)/8
        t=V(cos(a),-sin(a))
        d=V(sin(a),cos(a))
        points=[V(108,96)+t*26]+[V(108,96)+t*(67-21*cos(u))+d*12*sin(u) for u in np.linspace(0,tau,25)]
        points.append(points[0])
        p.poly(points,q.choice(['efbd77','e9b563','fbd18c','dd9257']))
        p.line(points,'7e4c2f',1.05)
        p.line([j+V(.82,.76) for j in points],'f4d698',.85)
    for r,c,b in [(31,'763a25',3.4),(29,gilt,1.38),(22,'7a3d28',2)]:
        p.oval((108-r,96-r,108+r,96+r),c)
    return p.image().convert('RGB')

@lru_cache(None)
def paint(red):
    p=Paint(384,256)
    p.light=Paint(384,256,ss=1,bg='000000')
    rng=random.Random(781)
    cream0='92623d' if red else '898f6c'
    base='873933' if red else '204051'
    shadow='47242b' if red else '152431'
    grit(p,(16,5,151,103),('ac9078','ded1b4'),117)
    paste(p,render(97,135,88),7,116)
    glass=floret()
    paste(p,glass,161,155)
    mask=Image.fromarray(np.clip((np.array(glass,dtype=float)-47)*1.23,0,255).astype('uint8'))
    paste(p.light,mask,161,155)
    for j in range(2):
        inset(p,(174+j*105,4,100,143),base,'c49957',j==1)
    for i in range(2):
        enamel_strip(p,110+22*i,112,19,137,shadow,base,cream0,rng)
    return p

spring=2.043
dx=.555
dy=.462
def front(red=False):
    m=Mesh(ao=.117,paint=paint(red),glow=(1,.772,.437),rough=.595)
    # Tooling of the stone edges is painted. Stepped arch has a strong profile.
    def block(at,size,skip='z',tone=1):
        a,b,c=size
        p=uvbox(22,9,min(141,a*143),min(95,b*143))
        m.box(at,size,'af9074',uvs={'Z':p},tones={'Z':tint(white,tone),'Y':'d2ae87'},skip=skip)
    def oak(at,size,i,skip=''):
        uv=uvbox(112+22*i,114,15,132)
        if size[0]>size[1]:uv=uv[1:]+uv[:1]
        m.box(at,size,('622a28' if red else '192f39'),skip=skip,uvs={'Z':uv},tones={'Z':white})
    # Spandrel behind the cut-stone rim. Use vertical quads in place of
    # carving an arch out of a rectangular slab at runtime.
    for s in [-1,1]:
        p=V(s*dx,0,0)
        q=V(s*.74,0,0)
        m.face([p,q,q+Y*2.8,p+Y*2.8],white,Z,uv=uvbox(9,118,77,127))
        m.face([p,p-Z*.24,p-Z*.24+Y*spring,p+Y*spring],'927555',-s*X)
        m.face([q,q-Z*.24,q-Z*.24+Y*2.8,q+Y*2.8],'ad8f6f',s*X)
        # A pair of tall stepped jambs, an impost and a block at the foot.
        block((s*.623,.996,.056),(.139,1.992,.112),skip='zy')
        block((s*.631,.171,.12),(.181,.342,.069),skip='zy')
        block((s*.634,1.994,.078),(.194,.098,.156))
        block((s*.626,1.09,.118),(.051,1.451,.019),tone=1.04)
        oak((.517*s,1.011,-.061),(.076,2.022,.179),0,'yY')
        m.box((s*.493,1.075,.038),(.019,1.906,.021),'b48248',skip='z')
    for j in range(13):
        a,b=pi*j/13,pi*(j+1)/13
        p,q=arc(0,spring,dx,dy,a),arc(0,spring,dx,dy,b)
        hi=lambda p:V(p[0],2.8,0)
        pts=[p,q,hi(q),hi(p)]
        m.face(pts,white,Z,uv=[(55+u*77,121+(2.8-v)*152) for u,v,*_ in pts])
        m.face([p,q,q-.141*Z,p-.141*Z],'998671',V(0,spring-.3,0)-(p+q)*.5)
    surround(m,0,spring,dx,dy,.141,.115,'fff4e4',
             lambda rng,j:uvbox(rng.uniform(19,105),rng.uniform(9,48),43,43),13,.052)
    # A flat interior lining screens the half-round opening from behind.
    m.plane(V(0,1.4,-.24),1.48,2.8,'f2d9b5',-Z,uv=uvbox(9,118,91,127))
    halfdisc(m,0,spring,dx,dy,-.071,white,lambda x,y:(269+108*x/dx,251-96*y/dy),n=13)
    for i in range(1,8):
        a=pi*i/8
        point=arc(0,spring,dx*.973,dy*.973,a)
        d=unit(point-V(0,spring,0))
        m.beam(V(0,spring,-.056)+d*.069,point-Z*.056,.019,.024,'94612e',ref=Z,skip='Zz')
    oak((0,2.018,-.037),(1.07,.05,.158),0,'Xx')
    block((0,.029,-.049),(1.119,.058,.311),skip='y')
    # Six panels, a recessed slot and a centre muntin ready for the ring.
    m.box((0,1.0255,-.104),(.958,1.935,.055),'783730' if red else '243949',skip='XxYy')
    for s in (-1,1):
        oak((.431*s,1.026,-.06),(.096,1.934,.051),1,'YyxXz')
        for j,(y,h) in enumerate([(.517,.58),(1.2595,.655),(1.796,.201)]):
            m.box((.212*s,y,-.071),(.341,h,.022),earth,skip='zXxYy',uvs={'Z':uvbox(176+105*(j%2),6,96,139)},tones={'Z':white})
    oak((0,1.03,-.061),(.084,1.875,.046),1,'yYz')
    for y,t in [(.143,.168),(.8695,.125),(1.641,.109),(1.945,.097)]:
        oak((0,y,-.054),(.766,t,.049),0,'Xxz')
    m.box((0,.853,-.021),(.37,.08,.024),bronze,skip='z',tones={'Y':gilt})
    m.box((0,.85,-.006),(.298,.042,.013),pitch,skip='z')
    m.box((0,.861,.001),(.281,.032,.018),brass,skip='z',tones={'Y':gilt})
    m.box((.426,1.068,-.027),(.066,.197,.02),bronze,skip='z')
    m.lathe(V(.426,1.103,-.017),[(.035,0,brass),(.018,.046,bronze),(.04,.081,brass),(.035,.099,gold),(.016,.112,brass)],7,brass,axis=Z,smooth=True,caps=(False,True))
    return m

def distant(red=False):
    line=[(-.74,0),(-.658,.103),(-.528,.103),(-.432,-.061),(.432,-.061),(.528,.103),(.658,.103),(.74,0)]
    return close(rebate(front(red),(-.74,0,.74,2.8),line,(97,176)),line,0,2.8)

def make(add):
    add('arched-door','Arch over six panels','Architecture','front door fanlight late house stoop residential home blue red street key keystone glazed glass letter box apartment terrace panelled',
        'A recessed 1.48 m entrance with a tapering keystone and a bright glass fan. Set on the sill between two front room walls. Mount a knocker at Y 1.406, Z −0.038.',
        front,(22,12),base=('blue','Deep blue'),states=[
            ('red','Red paint','The same stone arch with a red door.',lambda:front(True)),
            ('distant','Distant blue','Two shallow stone jambs and a painted arch.',distant),
            ('red-far','Distant red','Red entrance with painted panels.',lambda:distant(True))])
