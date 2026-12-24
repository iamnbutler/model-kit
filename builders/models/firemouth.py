"""One fixed shell, an iron leaf on gudgeons and a thumb latch.
The static shut state omits the chamber. Millimetres in the builder,
metres in the file. Floor centre datum. This is a scenery prop."""
from cinderpaint import *
from build import part
import random
def mm(*v):return .001*V(*v)
def M(p):return .001*np.asarray(p,dtype=float)

W=760;D=670;HEIGHT=1880
THROAT=402;SILL=564;SPRING=1410;RISE=147
R=(THROAT**2+RISE**2)/(2*RISE)
CY=SPRING+RISE-R
HINGE=V(-557,0,797)
HANDLE=V(551,1042,811)
SEAT=V(0,2112,-374)
CINDER='c96843';BLACK='282836';CAST='484754';EDGE='74727a';HEAT='f7c683'
def curve(l=0,grow=0):
    # A low segmental arch. The same samples parameterise the stones,
    # the lining and the two door castings.
    dx=THROAT+grow
    alpha=np.arcsin(dx/(R+grow))
    t=np.linspace(-alpha,alpha,[12,8,6][l])
    return np.stack([(R+grow)*np.sin(t),CY+(R+grow)*np.cos(t)],axis=1)
def wall(xy,z):
    xy=np.asarray(xy).reshape(-1,2)
    return M(np.column_stack([xy,z+np.zeros(len(xy))]))
def box(m,loc,size,col,style='iron',**kw):
    m.stamp(style,'box',M(loc),M(size),col,**kw)
def rod(m,a,b,r,col,n=8,style='stud',**kw):
    m.stamp(style,'cylinder',M(a),M(b),M(r),col,n,**kw)
def shell(m,lit):
    # Compose the front around a true void. No internal walls in the
    # distance impostor or the single-piece closed kiln.
    l=m.l
    half=THROAT
    y=SPRING
    arc=curve(l)
    def front(x0,x1,ya,yb,c):
        m.stamp('brick','face',wall([(x0,ya),(x1,ya),(x1,yb),(x0,yb)],D),c,Z)
    i=len(m.faces)
    m.box(mm(0,HEIGHT/2,0),mm(2*W,HEIGHT,2*D),CINDER,skip='ZY',tones={'y':'7a4439'})
    m.wash(i,'brick')
    if not lit:
        front(-W,W,0,HEIGHT,CINDER)
    else:
        front(-W,-half,0,HEIGHT,CINDER)
        front(half,W,0,HEIGHT,CINDER)
        front(-half,half,0,SILL,'ad5034')
        for (x,a),(q,b) in zip(arc,arc[1:]):
            m.stamp('brick','face',wall([(x,a),(q,b),(q,HEIGHT),(x,HEIGHT)],D),CINDER,Z)
        # Warm pale reveal with a cool back, leaving room for a separate
        # stack of bats. Darkness is a gradient, no hard light in the sheet.
        rear=-375
        colors=['906450','dcc2a2','f2c691','a86f4f']
        mouth=[(-half,SILL),*arc,(half,SILL)]
        for j,(a,b) in enumerate(zip(mouth,mouth[1:])):
            hint=X if not j else (-X if j==len(mouth)-2 else -Y)
            for k,(z,w) in enumerate(zip([rear,212,551],[212,551,D])):
                m.stamp('brick','face',np.vstack([wall([a],z),wall([a,b],w),wall([b],z)]),
                        [colors[k],colors[k+1],colors[k+1],colors[k]],hint)
        m.stamp('brick','face',wall(mouth,rear),'a27866',Z)
        m.stamp('brick','plane',mm(0,SILL,(D+rear)/2),.804,(D-rear)*.001,
            ['e8be90','e8be90','ae8069','ae8069'],Y,X)
    stone(m)
    # Overhanging cap and the low stack throat.
    box(m,(0,1900,0),(1586,40,1404),BLACK,skip='Y')
    lip=[(-793,-702),(793,-702),(793,702),(-793,702)]
    outer=[(-614,-564),(614,-564),(614,537),(-614,537)]
    def top(row,h):return M([[x,h,z] for x,z in row])
    a,b=top(lip,1920),top(outer,2012)
    for j in range(4):
        k=(j+1)%4
        m.stamp('clay','face',[a[j],a[k],b[k],b[j]],['84342b','84342b','c76543','c76543'],Y)
    m.stamp('brick','face',b,'bb6547',Y)
    if l<2:
        box(m,(0,2032,-374),(438,40,376),CAST,b=.018 if not l else 0,skip='y')
        rod(m,(0,2052,-374),SEAT,(175,154),EDGE,14 if not l else 9,'iron',caps=(False,True))
    else:rod(m,(0,2012,-374),SEAT,164,CAST,8,caps=(False,True))
def stone(m):
    l=m.l
    pale=['e9bc88','d9a06b','eabe84','f9cd92','d29b68','ffcc8e']
    rng=random.Random(438)
    clear=curve(l)
    # Projected radial voussoirs at the crown, broken soot at the keystone.
    outer=(clear-[0,CY])*(1+112/R)+[0,CY]
    for i,(a,b,c,d) in enumerate(zip(clear,clear[1:],outer,outer[1:])):
        centre=i==len(clear)//2-1

        f=697 if not centre or l else 703
        dark=tint('b57755',.57 if not centre else .48)
        key='ffdfa0' if centre else rng.choice(pale)
        m.stamp('clay','face',wall([a,b,d,c],f),[dark,dark,key,key],Z)
        def edge(p,q,hint,color,start=D):
            m.stamp('clay','face',np.vstack([wall([p,q],start),wall([q,p],f)]),color,hint)
        edge(a,b,-Y,dark)
        edge(c,d,Y,key)
        if centre and not l:edge(a,c,-X,key,697)
        if centre and not l:edge(b,d,X,key,697)
    # The radial row ends a little above the straight sides. Fill the two
    # spandrels with a slanted head instead of leaving a hairline gap.
    for s in [-1,1]:
        a,c=clear[-1],outer[-1]
        col=rng.choice(pale)
        cut=(c[0],a[1])
        m.stamp('clay','face',wall(np.array([a,c,cut])*[s,1],697),col,Z)
        m.stamp('clay','face',np.vstack([wall(np.array([cut,c])*[s,1],697),wall(np.array([c,cut])*[s,1],670)]),col,s*X)
        box(m,(s*(c[0]+a[0])*.5,(a[1]+SILL)*.5,683.5),(c[0]-a[0],a[1]-SILL,27),col,'brick',skip='zYy')
    box(m,(0,521,683.5),(998,86,27),'f2bb82','clay',skip='z')
def ties(m):
    l=m.l
    for s in [-1,1]:
        for q in [-1,1]:
            # Rolled angle iron, in two strips. Leave the masonry visible.
            box(m,(s*721,957,q*681),(124,1840,22),'393943',skip='z' if q>0 else 'Z')
            box(m,(s*771.5,957,q*628),(23,1840,84),CAST,skip='xZ' if s==1 and q==1 else ('xz' if s==1 else 'X'+('Z' if q>0 else 'z')))
        if l<2:
            box(m,(s*551,1105,685),(74,1372,30),CAST,skip='z')
    for h in [115,413,1767] if l<2 else [105,1777]:
        for s in [-1,1]:
            box(m,(0,h,s*706),(1610,64,24),CAST,skip='z' if s>0 else 'Z')
            box(m,(s*793,h,0),(24,64,1388),CAST,skip='zZ')
            if not l:
                for q in [-1,1]:
                    rod(m,(s*724,h,q*718),(s*724,h,q*742),22,EDGE,6,caps=(False,True))
                    rod(m,(s*805,h,q*625),(s*825,h,q*625),20,EDGE,6,caps=(False,True))
                rod(m,(s*551,h,718),(s*551,h,748),23,'b87a46',6,caps=(False,True))
def grate(m):
    l=m.l
    # Cool ash in a recessed clean-out. Handle and ribs are separate
    # shapes up close, simplified at room distance.
    box(m,(0,264,694),(670,214,48),'2e303a',skip='z')
    box(m,(0,265,728),(592,166,20),CAST,skip='z')
    if l<=1:
        box(m,(0,236,741),(388,69,6),'191621','stud',skip='z')
        if not l:
            for j in range(-5,6):
                box(m,(j*34,235,752),(17,80,16),'635760','stud',skip='z')
            for s in [-1,1]:
                for h in [221,316]:
                    rod(m,(s*259,h,738),(s*259,h,752),13,EDGE,6,caps=(False,True))
            m.stamp('stud','pipe',M([(-107,316,736),(-107,316,790),(-88,316,801),(88,316,801),(107,316,790),(107,316,736)]),.013,'b57842',6,ref=Y,caps=False)
        else:box(m,(0,322,761),(206,31,46),bronze,'stud',skip='z')
def door(m,visible):
    l=m.l
    def shield(offset,low,back,front,col,base,inner):
        arc=curve(l,offset)
        span=THROAT+offset
        outline=[(-span,low),*arc,(span,low)]
        m.stamp('iron' if col==CAST else 'clay','face',wall(outline,front),col,Z)
        for i,(a,b) in enumerate(zip(outline,[*outline[1:],outline[0]])):
            side=[-X,*[Y]*(len(arc)-1),X,-Y][i]
            m.stamp('iron' if col==CAST else 'clay','face',np.vstack([wall([a,b],back),wall([b,a],front)]),base,side)
        if visible:m.stamp('iron' if col==CAST else 'brick','face',wall(outline,back),inner,-Z)
    # Shallow furnace lining; leaves clearance past the reveals while opening.
    if visible:
        shield(-47,614,626,707,'dd9b69','c28252','ffdca0')
    shield(48,521,706,760,CAST,'272632','352f33')
    if l<2:
        for h in [570,751,1356]:
            box(m,(-43,h,774.5),(807,47,31),'625963',skip='z')
        for s in [-1,1]:
            if not l:box(m,(s*421,1054,765),(44,730,10),'6b6062',skip='z')
        arc=curve(l,38);inner=curve(l,-5)
        for a,b,c,d in zip(arc,arc[1:],inner,inner[1:]):
            m.stamp('stud','face',wall([a,b,d,c],763),'8f745e',Z)
            m.stamp('stud','face',np.vstack([wall([a,b],763),wall([b,a],760)]),EDGE,Y)
            m.stamp('stud','face',np.vstack([wall([c,d],763),wall([d,c],760)]),BLACK,-Y)
        for j,r in [(0,-X),(-1,X)]:m.stamp('stud','face',np.vstack([wall([inner[j],arc[j]],760),wall([arc[j],inner[j]],763)]),BLACK,r)
        if not l:
            for h in [570,751,1356]:
                for x in [-389,-163,109,305]:
                    rod(m,(x,h,790),(x,h,801),14,EDGE,6,caps=(False,True))
            for s in [-1,1]:
                for h in [854,1054,1254]:
                    rod(m,(s*421,h,770),(s*421,h,779),11,EDGE,6,caps=(False,True))
        for h in [1457]:
            rod(m,(0,h,760),(0,h,786),94,'302e33',12 if not l else 8,'iron',caps=(False,True))
            rod(m,(0,h,786),(0,h,805),(73,66),'b57943',12 if not l else 8,caps=(False,True))
            if l:rod(m,(0,h,805),(0,h,822),46,'422e27',8,caps=(False,True))
            if not l:
                rod(m,(0,h,805),(0,h,807),50,'382a2b',12,caps=(False,True))
                rod(m,(0,h,807),(0,h,842),(29,22),'d59e54',8,caps=(False,True))
        # The handle sits inboard of the thumb turn's sweep.
        if not l:
            for h in [910,1170]:
                rod(m,(289,h,760),(289,h,776),39,'8e6240',8,caps=(False,True))
            m.stamp('stud','pipe',M([(289,910,775),(289,910,867),(289,932,889),(289,1148,889),(289,1170,867),(289,1170,775)]),
                    .017,'ca975d',7,ref=X,caps=False)
            rod(m,(289,944,889),(289,1136,889),23,'78472f',9,'clay',smooth=True)
        else:box(m,(289,1040,808),(47,256,96),'af7650','stud',skip='z')
    else:
        box(m,(315,1040,807),(66,284,94),'b77945','stud',skip='z')
        box(m,(-24,751,776),(791,51,32),EDGE,skip='z')
        box(m,(-24,1356,776),(791,51,32),EDGE,skip='z')
    if l<2:
        for h in [751,1356]:
            rod(m,(-557,h-37,797),(-557,h+37,797),43,'a6714d',10 if not l else 6,'iron')
            box(m,(-495,h,783),(126,45,33),'746968')
def pins(m):
    for h in [751,1356]:
        if m.l==2:
            box(m,(-504,h,735),(157,106,95),BLACK)
        else:
            for s in [-1,1]:
                box(m,(-557,h+s*66,735),(67,42,81),CAST,skip='z')
                rod(m,(-557,h+s*66-24,797),(-557,h+s*66+24,797),42,EDGE,8 if not m.l else 6,'iron')
            for s in [-1,1]:
                rod(m,(-557,h+s*37,797),(-557,h+s*101,797),23,'c59460',8,caps=(False,True))
    rod(m,(551,1042,700 if m.l<2 else 670),(551,1042,798),25 if m.l<2 else 26,EDGE,8 if m.l<2 else 5,'iron',caps=False)
def latch(m):
    box(m,(497,1042,811),(200,56,26),'a56542')
    rod(m,(551,1042,824),(551,1042,844),38,'d59a51',8,caps=(False,True))
    if not m.l:
        m.stamp('stud','lathe',mm(405,1042,824),[(.016,0.,gold),(.024,.077,gold),(.030,.077,'853c20'),(.028,.097,'c2733f')],8,gold,axis=Z,caps=(False,True))
def partturn(m,fn,pivot,angle,axis,label,keys,animated):
    q=Soot(m.l)
    fn(q)
    i=len(m.faces)
    R=rot(angle,axis)
    m.put(q,at=(pivot-R@pivot)*.001,R=R)
    if animated:m.joint(i,label,pivot*.001,keys)
def cycle(a,b,time):
    times=np.linspace(a,b,13)
    t=np.linspace(0.,1.,13)
    c=time*t*t*(3.-2.*t)
    return [(0.,0.),*zip(times,c),(2.687,time),*[(5.375-x,y) for x,y in list(zip(times,c))[::-1]],(5.375,0.)]
def kiln(l=0,mode='shut'):
    m=Soot(l)
    visible=mode!='shut'
    swing=mode=='turn'
    shell(m,visible)
    ties(m)
    grate(m)
    pins(m)
    partturn(m,lambda q:door(q,visible),HINGE,-112 if mode=='open' else 0,Y,'Loading door',
             [(t,x,0,0) for t,x in cycle(.92,2.337,-112)],swing)
    partturn(m,latch,HANDLE,-97 if mode=='open' else 0,Z,'Thumb catch',
             [(t,0,0,x) for t,x in cycle(.174,.742,-97)],swing)
    return m
def make(add):
    add('firemouth','Firebrick decorating kiln','Architecture',
        'workshop ceramic pottery china kiln chamber oven metal hinge door firebrick arch furnace masonry',
        'A compact workshop kiln on its own plinth. Origin at floor centre, door toward +Z. Chamber floor at 564 mm. Stack seat at (0, 2.112, −0.374) m. Swing clears the left jamb.',
        kiln,(23,14),
        base=('near','Door closed'),states=[
            ('open','Loading','Refractory lining visible. Clear the floor at the left of the door.',lambda:kiln(mode='open')),
            ('turn','Release and open','Thumb latch turns first. The iron leaf opens 112 degrees and returns in 5.375 seconds.',lambda:kiln(mode='turn')),
            ('room','Room, closed','Same fittings, fewer rivets and a smaller colour sheet.',lambda:kiln(1)),
            ('room-open','Room, loading','A lighter chamber for open-front workshop scenes.',lambda:kiln(1,'open')),
            ('room-turn','Room, opening','Same timing and hinge lines.',lambda:kiln(1,'turn')),
            ('distant','Through a door','Closed casting and simplified straps.',lambda:kiln(2))],
        summary='One material across the brickwork, cast door, brass grip and clay. Static choices have one draw, moving ones have three.')
