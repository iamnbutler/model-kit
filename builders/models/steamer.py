"""Low shipboard recliner. A continuous seat with a rounded knee and
an ankle drop. The two swept arms curve into the forward pair of feet.
Floor pivot under the arms, +X toward the foot, +Y up, distances in m.
The upper surface of the open weave is the upholstery datum."""
from splitcane import Cane,X,Y,Z,V,unit,mix,rot,cos,sin,pi,tau,rgb,np
from math import radians
from build import part
from functools import lru_cache
# Coordinates of the seat, rear stretcher, footwell and low front rail.
DECK=.175
KNUCKLE=-.384
GRADE=radians(52.5)
UP=V(-cos(GRADE),sin(GRADE),0.)
PAD=V(sin(GRADE),cos(GRADE),0.)
ANCHOR=V(KNUCKLE,DECK,.0)
GUSSET=ANCHOR+UP*.677
FLAT=.206
BACK=-.643
FRONT=.376
SIDE=.327
UNDER=.058
SHOE=.348
FOOT=.473
HINGE=.042
LEVEL=[None,'room','distant']
TIP=V(FOOT,.096,.0)
BOW=np.array([[.206,.175],[.269,.171],[.327,.161],[.373,.148],
              [.413,.131],[.445,.113],[.473,.096]])
OAK='ebba94'
BERRY='bd7651'
BUFF='ffe5c6'
TIE='f7d7b3'
def line(x):
    if x<KNUCKLE:return DECK+(KNUCKLE-x)*np.tan(GRADE)
    return float(np.interp(x,BOW[:,0],BOW[:,1]))
def point(x):return V(x,line(x),.0)
def profile(l):
    ids=[[0,1,2,3,4,5,6],[0,2,4,6],[0,3,6]][l]
    return np.array([GUSSET,ANCHOR,*[point(BOW[i,0])for i in ids]])
def spruce(m,a,b,r=.013,style=OAK,wrap=False,seal=False,n=None,delta=37):
    m.bar(a,b,r,n or [6,5,4][m.level],start=seal,end=seal,
          c=style,wrap=wrap,phase=delta)
def bind(m,p,t,r=.0195,width=.023,c=BUFF):
    if m.level:return
    i=t*(.5*width)
    m.pole([p-i,p-i*.77,p+i],[r*.875,r,r],6,wrap=True,c=c,start=False,end=False,phase=142.)
def reel(m,s,pos,height,back):
    """An oiled ferrule, a cane bead and a turned sleeve. Leave the
    lower underside exactly planar at every reduction."""
    l=m.level
    section=np.array([(0.,16.7),(4.,19.5),(9.,18.8),(12.,16.7),(18.,17.8),
          (29.,23.3),(34.,23.1),(43.,19.8),(49.,18.1),(58.,18.6),(61.,21.3),
          (68.,21.4),(73.,17.8),(height*1000.,18.1)])
    if back:
        section[-1,1]=16.4
        section=np.vstack([section[:-1],[151.,18.8],[161.,21.],[176.,21.4],[182.,19.3],section[-1]])
    ids=list(range(len(section)))if not l else ([0,2,6,9,12,-1]if l==1 else [0,-1])
    h,r=section[ids].T*.001
    # The bias is a small kick at the foot of each post.
    k=np.ones_like(h) if l==2 else np.clip((h-.018)/.136,0.,1.)
    centres=np.c_[pos+(-.012 if back else .012)*(1-k),h,s*(SIDE+.003*(1-k))]
    c=[BERRY if i<3 else (BUFF if i in [5,9,10,11,14,15] else OAK)for i in ids]
    m.pole(centres,r,[7,5,4][l],end=False,c=c,
           wrap=[i in [1,2,8,9,10,11,14,15]for i in ids[:-1]],phase=77.)
def field(m,side,*pts,**kw):
    # Woven panels have a single thickness. Orient each side and
    # the seat outwards, including across the shared corner edges.
    i=len(m.faces)
    m.bay(*pts,**kw)
    for k in range(i,len(m.faces)):
        p,c,tex,n,u,slot=m.faces[k]
        assert n is None and abs(u@side)>.18
        if u@side<0.:
            order=[0,3,2,1]
            m.faces[k]=p[order],c[order],tex[order],None,-u,slot

def floorpan(m):
    l=m.level
    path=profile(l)
    edge=Z*SIDE
    # Continuous spacing of the cane through the round run-out.
    length=.0
    for a,b in zip(path,path[1:]):
        field(m,Y,a-edge,b-edge,b+edge,a+edge,offset=length,tone=BUFF)
        length+=np.linalg.norm(b-a)
    for p in [GUSSET,TIP]:
        spruce(m,p-edge,p+edge,.0172,BUFF,True,True)
        for s in [-1.,1.]:bind(m,p+Z*s*(SIDE-.032),Z,.019)
    for v in ([ANCHOR,(GUSSET+ANCHOR)*.5-.011*PAD,point(FRONT)-.011*Y] if not l else [ANCHOR]):
        if l==2:continue
        spruce(m,v-edge,v+edge,.0127,OAK,l==0)
    if not l:
        for v in [point(.013)-Y*.0121,GUSSET-UP*.048-.014*PAD]:
            spruce(m,v-edge,v+edge,.0117,TIE,True)
    for x in [BACK,FRONT]:
        p=V(x,UNDER,0)
        if l!=2:spruce(m,p-edge,p+edge,.0126,OAK,True)
        end=point(x)
        field(m,(-X if x==BACK else X),p-edge,p+edge,end+edge,end-edge,tone=OAK)
        if not l and x==BACK:
            p=end-PAD*.0133
            spruce(m,p-edge,p+edge,.0124,TIE,True)
    for s in [-1.,1.]:
        z=s*edge
        # Scallop between head and knees slims the frame in profile.
        a=point(BACK)+z;b=point(FRONT)+z
        reel(m,s,BACK,line(BACK),True)
        reel(m,s,FRONT,line(FRONT),False)
        m.pole(path+z,.0176,[8,6,4][l],phase=183.,c=OAK)
        bind(m,a+UP*.059,UP,.0206,.037)
        bind(m,ANCHOR+z+UP*.058,UP,.0196)
        bind(m,ANCHOR+z+X*.042,X,.0198)
        bind(m,TIP+z+V(-.032,.0184,0.),unit(V(1,-.56,0)),.02)
        rim=np.array([V(BACK,UNDER,0.),V(-.383,.065,.0),V(-.178,.084,0),
                      V(.022,.087,.0),V(.193,.075,.0),V(FRONT,UNDER,0.)])+z
        rim=rim[[0,2,3,5]]if l==1 else(rim[[0,5]]if l else rim)
        if l<2:m.pole(rim,.0126,[6,4][l],wrap=True,c=TIE,start=False,end=False,phase=27.)
        # One field on each side, even behind the verticals.
        for u,v in zip(rim,rim[1:]):
            c=point(v[0])+z;d=point(u[0])+z
            if u[0]<KNUCKLE:
                w=mix(u,v,(KNUCKLE-u[0])/(v[0]-u[0]))
                field(m,s*Z,u,w,ANCHOR+z,d,tone='d4ad8b')
                if v[0]-KNUCKLE<.0011:continue
                u=w;d=ANCHOR+z
            field(m,s*Z,u,v,c,d,tone='d4ad8b')
        if l<2:
            spruce(m,a-.007*Y,point(KNUCKLE)+z,.0123,TIE,True)
            q=V(BACK,.165,.0)+z
            spruce(m,q,ANCHOR+z,.0147,BUFF)
            spruce(m,V(KNUCKLE,.065,.0)+z,ANCHOR+z,.0128,BUFF,True)
            if not l:
                bind(m,q+Y*.032,Y,.02,.026)
                spruce(m,rim[-2],point(.193)+z,.0123,TIE,True)
# A single roll returns into each post. There is space for a blanket
# between the top and the smaller support on the inside of the loop.
SWEEP=np.array([[-731.,626.,19.],[-683.,573.,21.],[-625.,525.,23.],
    [-559.,489.,22.],[-488.,466.,22.],[-412.,452.,23.],[-324.,445.,24.5],
    [-243.,441.,25.5],[-166.,440.,26.],[-89.,444.,26.],[-27.,452.,27.],
    [25.,462.,29.],[60.,465.,31.],[90.,458.,31.],[110.,439.,29.],
    [118.,411.,26.],[113.,384.,23.],[101.,352.,21.],[84.,316.,20.],
    [66.,268.,18.],[52.,220.,17.],[42.,170.,17.]])*.001
def arms(m,s):
    l=m.level
    indices=[np.arange(len(SWEEP)),[0,2,4,6,8,10,12,14,16,18,20,21],[0,3,7,12,15,21]][l]
    x,y,r=SWEEP[indices].T
    z=SIDE+.011*np.clip((x+.73)/.2,0.,1.)
    mid=np.c_[x,y,s*z]
    m.pole(mid,r,[8,6,4][l],hint=Z,start=False,end=False,c=BUFF,phase=93.)
    if l==2:return
    side=Z*s*(SIDE+.009)
    for k in [0,7,10,15]:
        along=unit(np.r_[SWEEP[k+1,:2]-SWEEP[k,:2],.0])
        p=np.r_[mix(SWEEP[k,:2],SWEEP[k+1,:2],.51),.0]
        p[2]=s*(SIDE+.011*np.clip((p[0]+.73)/.2,0.,1.))
        bind(m,p,along,(SWEEP[k,2]+SWEEP[k+1,2])*.502+.00165,.021 if k else .028)
    rise=np.array([[-.29,.175],[-.195,.204],[-.115,.246],[-.057,.29],[-.019,.34],[-.002,.387],[.0,.452]])
    pos=rise if not l else rise[[0,2,4,6]]
    m.pole(np.c_[pos,np.repeat(s*(SIDE+.002),len(pos))],.0136,[6,4][l],c=OAK,wrap=True,start=False,end=False)
    spruce(m,V(-.514,.341,0.)+side,V(-.433,.453,.0)+side,.014,BUFF,True)
    if not l:
        # Hand-turned boss in the ear of the arm. No open ends.
        centre=V(.067,.428,.0)+side
        m.pole(centre+s*Z*np.array([[-.017],[.008],[.024],[.03],[.032]]),
           [.021,.022,.024,.015,.0061],9,hint=X,c=[BERRY,OAK,BUFF,OAK,BERRY],
           start=False,end=True,phase=71.)
        bind(m,V(.052,.219,s*(SIDE+.011)),unit(V(.014,.052,0)),.0204,.032)
def recliner(l=0):
    m=Cane(l)
    floorpan(m)
    for s in (1.,-1.):arms(m,s)
    return m
ID='scallop-steamer'
def make(add):
    add(ID,'Low cane steamer chair','Furniture',
      'steamer chair wicker recliner rattan low cane chaise compact veranda lounge seat scroll',
      'A low woven recliner with four turned feet, a bowed deck and a pair of large rolled arms. The short end curves down under the calves. Floor pivot below the two arms with the foot end along +X.',
      recliner,(33.,18.),base=('near','Hand turned'),states=[
        ('room','Room','Reduced collars and weave with the rounded profile.',lambda:recliner(1)),
        ('distant','Distant','Opaque weave and simple supports.',lambda:recliner(2))],
      summary='Single primitive. Woven split cane, bound joints and polished rods occupy three lanes of one finish. The two nearer meshes retain the open weave.')
