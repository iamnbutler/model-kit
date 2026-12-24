"""One, two or more full roof bays and two end verges. The ridge runs
along X. At y=0 the gable, eave fascia and roof sit on the wall heads.
A displaced tile and a fitted flue are independent substitutions."""
from redcourse import *
import random
# Missing tiles are described by column and course, zero based.
# A 488 x 380 seat leaves room for the rim of the stack.
SLOT=(5,7,4,6)
GAP=(6,7,1,2)
G=V(0.,deck(-THROAT),-THROAT)
OXIDE='a5462b'; OIL='432c27'; COAL='292738'; COPPER='904231'; MOSS='617254'
ASH='6a5550'; OCHRE='e6bd75'; SOOT='29323d'; RUB='58626a'
def back(m,p,col,hint):
    n=len(m.faces)
    m.face(p,col,hint)
    m.cast(n)
def tie(m,a,b,size,col,ref=X,skip='zZ'):
    n=len(m.faces)
    m.beam(a,b,*size,col,ref=ref,skip=skip)
    m.cast(n)
def wing(m,x,wc,s,o,style=0):
    # The only dense topology is at the broken, rolled edge. Straight
    # runs of clay across ten courses share long faces. Split the bands
    # touching the well, and none of the bands that miss it.
    pts=stations(x,wc,m.l)
    def point(r,d,top=True):
        a,h=r
        return V(a,deck(d)+h if top else base(d),d*s)
    hole=SLOT if style==1 and s<0 else GAP if style==2 and s>0 else None
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        col=int(((a[0]+b[0])*.5-x)/COL)
        through=hole and hole[0]<=col<hole[1]
        for d,e in ([(0.,ROW*hole[2]),(ROW*hole[3],RUN)] if through else [(0.,RUN)]):
            p=[point(a,d),point(b,d),point(b,e),point(a,e)]
            m.facecap(p,o=o)
        # The tile edge has a real, even thickness at the gutter.
        h=.026
        va=point(a,RUN);vb=point(b,RUN)
        back(m,[va,vb,vb-h*Y,va-h*Y],[OXIDE,'b8582e','853933','60372d'],s*Z)
        back(m,[va-h*Y,vb-h*Y,point(b,RUN,False),point(a,RUN,False)],'422e2b',s*Z)
        if through:
            for d,f in [(hole[2]*ROW,s),(hole[3]*ROW,-s)]:
                back(m,[point(a,d),point(b,d),point(b,d,False),point(a,d,False)],'85392e',f*Z)
    def under(a,b,d,e,color=OIL):
        p=[point((v,0.),t,False) for v,t in [(a,d),(b,d),(b,e),(a,e)]]
        back(m,p,color,-Y)
    r=x+COL*wc
    if hole:
        left,right=x+COL*hole[0],x+COL*hole[1]
        top,btm=hole[2]*ROW,hole[3]*ROW
        under(x,left,0,RUN);under(right,r,0,RUN)
        under(left,right,0.,top);under(left,right,btm,RUN)
        for a,q in [(left,1),(right,-1)]:
            f=lambda d,k:point((a,0.),d,k)
            back(m,[f(top,True),f(btm,True),f(btm,False),f(top,False)],'67312c',q*X)
    else:under(x,r,0.,RUN)
def coping(m,x,r):
    # Barrel caps overlap the top row and have casting collars.
    def run(u,v,radius):
        path=np.linspace(-1.965,1.965,9 if m.l==0 else 6 if m.l==1 else 4)
        ps=[V(0.,CROWN-.011+cos(a)*radius,sin(a)*radius)for a in path]
        for i,(a,b) in enumerate(zip(ps,ps[1:])):
            back(m,[a+X*u,a+X*v,b+X*v,b+X*u],['aa4c31','a64431','b35a3c','bf603b'][i%4] if radius<.118 else 'cf784a',a+b-2*Y*(CROWN-.011))
    run(x,r,.114)
    if not m.l:
        for a in np.arange(x+.014,r,.488):
            # A proud socket with a little incrustation at the seam.
            run(a-.013,a+.013,.122)
            for t,s in [(a-.013,-1),(a+.013,1)]:
                p=V(t,CROWN-.011,0.)
                def draw(a,r):return p+r*V(0,cos(a),sin(a))
                angles=np.linspace(-1.965,1.965,9)
                for a,b in zip(angles,angles[1:]):
                    m.face([draw(a,.114),draw(a,.122),draw(b,.122),draw(b,.114)],'8e3827',s*X,uv=[(6*m.k,6*m.k)]*4)
def trough(m,x,r,s,full=True):
    # Continuous eave datum shared by end caps, outlets and the drip rail.
    path=[(-.065,.227),(-.046,.168),(-.019,.142),(.017,.142),(.048,.164),(.067,.222),
          (.075,.225),(.082,.216),(.077,.201),(.065,.198),(.053,.157),(.019,.129),(-.022,.129),(-.055,.158),(-.074,.224)]
    if m.l:path=[(-.066,.227),(-.034,.15),(.042,.151),(.068,.219),(.078,.212),(.049,.14),(-.041,.139),(-.076,.223)]
    p=[V(0.,y,s*(GUTTER+z)) for z,y in path]
    for i,(a,b) in enumerate(zip(p,[*p[1:],p[0]])):
        n=np.cross(X,a-b)*s
        back(m,[a+x*X,a+r*X,b+r*X,b+x*X],'333c40' if i<len(p)//2 else '526165',n)
    # Fascia rests on the outside wall head behind the long gutter.
    for z,c,k in [(HALF,'694434',-s),(WALL,'986346',s)]:
        back(m,[V(x,0.,s*z),V(r,0.,s*z),V(r,base(z),s*z),V(x,base(z),s*z)],c,k*Z)
    back(m,[V(x,0.,s*HALF),V(r,0.,s*HALF),V(r,0.,s*WALL),V(x,0.,s*WALL)],'5e3e32',-Y)
    m.box(((x+r)/2,.239,s*(WALL+.028)),(r-x,.065,.056),'634032',skip='xX'+('z' if s==1 else 'Z'))
    if not full:return
    if m.l<2:
        for a in np.arange(x+.306,r,.732):
            tie(m,V(a,.237,s*WALL),V(a,.149,s*(GUTTER-.018)),(.052,.027),'495155',skip='z')
            m.box((a,.158,s*(WALL+.014)),(.044,.149,.028),'44474a',skip='z' if s==1 else 'Z')
    if not m.l:
        for x0 in np.arange(x+.609,r,.732):
            tie(m,V(x0,.149,s*WALL),V(x0,.204,s*1.862),(.074,.085),'814634',skip='z')
def slipped(m):
    # A dark cavity beneath one missing half-barrel. One pale timber
    # batten shows through. The tile has slid down over the following row.
    x0=0.;d=ROW;h=.147
    m.box((x0+COL*.5,base(d*1.626)-.044,d*1.5),(COL+.037,.034,d+.045),'261e29')
    tie(m,V(x0-.068,base(d*1.674)-.018,d*1.674),V(x0+COL+.068,base(d*1.674)-.018,d*1.674),(.024,.051),'956e45',ref=Y)
    profile0=stations(0,1,m.l)
    def point(a,r,top):
        x,y=a
        q=d+h+r*d
        return V(x,deck(q)+y+.032+.008*(1.-r)-(0. if top else .032),q)
    for a,b in zip(profile0,profile0[1:]):
        q=[point(a,0,1),point(b,0,1),point(b,1,1),point(a,1,1)]
        uv=[V(20.+34.*(6+j/COL),57.+36*t)*m.k for j,t in [(a[0],0.),(b[0],0.),(b[0],1.),(a[0],1.)]]
        m.face(q,'dda991',Y,uv=uv)
        back(m,[p-.032*Y for p in q],'60281c',-Y)
        for j,s in [(0,-1),(1,1)]:
            back(m,[point(a,j,1),point(a,j,0),point(b,j,0),point(b,j,1)],'a35032',s*Z)
    for a,s in [(profile0[0],-1),(profile0[-1],1)]:
        back(m,[point(a,0,1),point(a,1,1),point(a,1,0),point(a,0,0)],OXIDE,s*X)
def bay(l=0,style=0):
    m=Tile(l)
    for s in [-1,1]:
        wing(m,-HALF,12,s,0,style)
        trough(m,-HALF,HALF,s)
    coping(m,-HALF,HALF)
    if style==2:slipped(m)
    return m
def verge(l=0):
    # Place at the inside face of the end wall. The positive X edge is
    # exposed. Rotate the same end through 180 degrees for the left side.
    m=Tile(l)
    w=EXT
    for s in [-1,1]:
        wing(m,0.,2,s,0.)
        trough(m,0.,w,s,False)
        back(m,[V(.244,0.,0.),V(.244,0.,s*HALF),V(.244,base(HALF),s*HALF),V(.244,base(0.),0.)],'f4dfb3',X)
        back(m,[V(w,0.,s*HALF),V(w,0.,s*WALL),V(w,base(WALL),s*WALL),V(w,base(HALF),s*HALF)],'845242',X)
        for a in [0.,w]:
            if a==0.:continue
            p=V(a,base(0.),0.);q=V(a,base(RUN),s*RUN)
            for i,j in [(0.,HALF),(HALF,WALL),(WALL,RUN)]:
                l0,r0=V(a,base(i),s*i),V(a,base(j),s*j)
                back(m,[l0,r0,r0+.104*Y,l0+.104*Y],OXIDE,X)
            join=len(m.faces)
            tie(m,p+V(.006,.016,0.),q+V(.006,.016,.024*s),(.049,.159),'784937',skip='z')
            tie(m,p+V(.034,.062,0.),q+V(.034,.062,.027*s),(.012,.024),'ba8852',skip='z')
            for pos,*_ in m.faces[join:]:
                tip=np.abs(pos[:,2])<.096
                pos[tip,1]+=s*pos[tip,2]*PITCH
                pos[tip,2]=0.
        a=V(w,.201,s*GUTTER)
        m.box(a,(.012,.154,.169),RUB,b=.003 if not l else 0.)
    coping(m,0.,w)
    m.cylinder(V(w,CROWN-.01,0),V(w+.023,CROWN-.01,0),.117,'b05732',10 if not l else 6,caps=(False,True))
    return m
def make(add):
    for code,label,fn,desc in [
        ('red-bay','Rolled pantile roof bay',bay,'A two-sided clay roof, 2.928 m along the ridge. Place on the wall head and repeat on X. The paired half-rounds meet the gutters on either side.'),
        ('chimney-bay','Pantile bay with stack opening',lambda l=0:bay(l,1),'A cut-out on the negative Z pitch. Fit the stack at X 0, Y 0.7795, Z −0.950.'),
        ('slipped-bay','Pantiles with a slipped tile',lambda l=0:bay(l,2),'One loose tile on the positive Z pitch. Its shadow falls across the next lap, showing the dark batten behind.'),
        ('red-verge','Gable and pantile verge',verge,'Finish a pantile roof at the inner face of the end wall. Eaves to +X. Turn 180 degrees on the left.')]:
        add(code,label,'Architecture','workshop roof pottery clay fired terracotta red gable tile pantile slate pitched gutter eave building modular',
          desc,fn,(27 if code!='chimney-bay' else 154,27),
          states=[('room','Street','Fewer rolls and a lighter surface.',lambda f=fn:f(1)),
             ('distant','Distant','A flat pitch, simplified gutter and matching ends.',lambda f=fn:f(2))],
          summary='A repeatable double pitch, with worn clay, lichen, water tracks, lead gutters and shaped eaves.')
