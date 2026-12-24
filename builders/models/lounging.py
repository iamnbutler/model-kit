"""Bent cane reclining daybed. Coordinates in metres, +X toward the foot.
The sloping frame joins the horizontal bed at (KNEE, DECK). Place the daybed
on bare floor with its middle directly above the origin.
"""
from splitcane import *
from build import part
from caneproxy import proxy
# Centre-lines. Clear between arms, 704 mm. Pitch of back, 52.5 degrees.
BACK=-.783
ARM=-.171
TOE=.884
EDGE=.379
KNEE=-.434
DECK=.281
BASE=.162
GRADE=radians(52.5)
TOP=-.878
UP=V(-cos(GRADE),sin(GRADE),0)
PAD=V(sin(GRADE),cos(GRADE),0)
HIP=KNEE*X+DECK*Y
RISE=(KNEE-TOP)/cos(GRADE)
SKY=HIP+UP*RISE
NOSE=.468
DEFLECT=.046

def curve(rows):
    return np.array(rows,float)*.001

def edge_x(row,sg):
    return sg*EDGE*Z+V(row[0],row[1],0)

def foot(m,x,s,length):
    near=m.level==0
    med=m.level==1
    n=[7,5,5][m.level]
    z=s*EDGE
    # A turned fruitwood foot ending in a bulb and two narrow fillets.
    rows=np.array([
        (0,15.3),(5,17.9),(12,17.8),(19,14.9),(34,16.6),
        (59,25.4),(73,26.8),(89,23.7),(98,17.2),(104,16.1),
        (108,21.9),(114,22.2),(121,18.5),(128,24.5),(160,22.),
        (176,21.5),(length*1000,21.3)
        ])
    ids=[0,2,3,6,7,9,11,12,13,15,16] if near else [0,6,9,13,16]
    r=rows[list(ids)]
    q=V(x,0,z)+r[:,:1]*.001*Y
    dyes=[['c79872','eccbb2','b98961','e9c3a8','d7b698'][j%5] if j in [0,1,3,9,10,11,12,13] else 'eed1b4' for j in ids]
    m.pole(q,r[:,1]*.001,n,wrap=[i in [2,4,12,13,15] for i in ids[:-1]],c=dyes,
           phase=abs(x*630+s*151),end=x!=ARM)
def ties(m,p,d,r=.0228,width=.034):
    if m.level==2:return
    n=6 if m.level==0 else 5
    a=p-width*.5*d
    b=p+width*.5*d
    if m.level:
        m.pole([a,b],r,n,wrap=True,c='e6be8f')
    else:
        m.pole([a,a+.004*d,b],[r*.81,r,r*.821],n,start=False,end=False,wrap=True,c='e3c5a3')
def rail(m,a,b,d=.018,with_ties=False,wrapped=True,caps=False,**kw):
    n=[7,5,4][m.level]
    m.bar(a,b,d,n,start=caps,end=caps,wrap=wrapped,**kw)
    if with_ties and m.level==0:
        v=unit(b-a)
        for p in [a+v*.036,b-v*.036]:ties(m,p,v,d+.003,.022)
def deck(m):
    # Continuous sweep from rear post through the corner to the foot.
    n=[8,6,4][m.level]
    for s in (-1,1):
        z=Z*EDGE*s
        foot(m,BACK,s,DECK+(KNEE-BACK)*math.tan(GRADE)+.009)
        foot(m,ARM,s,.379)
        foot(m,TOE,s,DECK+.018)
        rail(m,BACK*X+BASE*Y+z,TOE*X+BASE*Y+z,.016,True,phase=92)
        rail(m,(BACK+.0018)*X+DECK*Y+z,(TOE-.0018)*X+DECK*Y+z,.020,True,phase=115,caps=True)
        m.pole([SKY+z,HIP+z],.021,n,start=True,end=False,wrap=True,phase=87)
        if m.level==0:
            ties(m,SKY+z-.042*UP,UP,.0237,.029)
            ties(m,HIP+z+.047*UP,UP,.0237,.024)
        a=V(BACK,BASE,0)+z;b=V(TOE,BASE,0)+z
        m.bay(a,b,b+(DECK-BASE)*Y,a+(DECK-BASE)*Y,tone='e4c5ac')
    for x in (TOE,BACK):
        for y in (BASE,DECK):
            a=V(x,y,-EDGE);b=V(x,y,EDGE)
            rail(m,a,b,.0176,with_ties=not m.level,phase=49)
        a=V(x,BASE,-EDGE);b=V(x,BASE,EDGE)
        h=DECK-BASE if x==TOE else DECK-BASE+(KNEE-BACK)*math.tan(GRADE)
        m.bay(a,b,b+h*Y,a+h*Y,tone='eeceac')
        if x==BACK:rail(m,a+h*Y,b+h*Y,.0179,phase=21)
    for p in ([HIP,SKY] if m.level else [HIP,SKY,SKY-.056*UP]):
        rail(m,p-Z*EDGE,p+Z*EDGE,.022 if p is SKY else .0179,p is SKY,phase=125,caps=p is SKY)
    # Seat deck and rake. Use the one repeated field, including beneath.
    a=HIP-Z*EDGE;b=HIP+Z*EDGE
    c=TOE*X+DECK*Y
    m.bay(a,c-Z*EDGE,c+Z*EDGE,b,tone='dfc4ab')
    m.bay(a,SKY-Z*EDGE,SKY+Z*EDGE,b,tone='fff1df')
    # A slim knee brace behind the back and two under the seat.
    if m.level==0:
        for p in [HIP+.346*UP, V(.327,DECK,0),V(.691,DECK,0)]:
            rise=PAD if p[0]<KNEE else Y
            rail(m,p-.013*rise-(EDGE-.005)*Z,p-.013*rise+(EDGE-.005)*Z,.015,phase=198)
def arms(m,s):
    n=[8,6,5][m.level]
    at=Z*EDGE*s
    # The swept arm begins just under the bolster. Tuck in at the elbow,
    # rise again into a knop over the smaller post, then turn downward.
    path=curve([(-808,769),(-733,677),(-674,618),(-611,568),(-546,528),
                (-484,497),(-421,475),(-344,460),(-282,458),(-236,463),
                (-192,474),(-172,479),(-151,477),(-139,466),(-139,451),
                (-148,436),(-161,415),(-169,395),(-172,368),(-171,298)])
    widths=.001*V(22,24,25,25,24.2,24.2,25,25.5,26,26,28.7,28.7,29,29,27.2,25.2,22.7,22.4,21.95,21.68)
    ids=list(range(len(path))) if m.level==0 else [0,2,4,6,8,10,12,14,16,18,19] if m.level==1 else [0,3,6,8,12,15,19]
    rows=np.c_[path,np.zeros(len(path))]+at
    m.pole(rows[ids],widths[ids],n,end=False,hint=Z,start=True,c='f6dfba',phase=8+s*31)
    # Flat split cane. The face reaches into the thicker rolled border.
    # The panel sits just inside the outer roll in the two arms.
    stop=10
    lo=V(BACK,DECK,.0)+at;hi=V(ARM,DECK,.0)+at
    bottom=DECK*Y+at
    stations=[j for j in ids if j<=stop]
    if stations[-1]!=stop:stations.append(stop)
    pos=np.copy(rows)
    pos[0]=at+V(BACK,DECK+(KNEE-BACK)*math.tan(GRADE),0)
    pos[stop]=at+V(ARM,NOSE,0)
    length=ARM-BACK
    # V is vertical. First and last U can be cut short to the nearest
    # warp repeat. Retain the same pattern through all changes of slope.
    for i,j in zip(stations,stations[1:]):
        a,b=pos[i],pos[j]
        l=bottom+X*a[0];r=bottom+X*b[0]
        u0=(a[0]-BACK)/PITCH
        u1=(b[0]-BACK)/PITCH
        n0=math.floor(u0/(REED*10))*(REED*10)
        u0,u1=u0-n0+LEFT,u1-n0+LEFT
        uv=np.array([[u0,0],[u1,0],[u1,(b[1]-DECK)/PITCH],[u0,(a[1]-DECK)/PITCH]])
        pts=np.array([l,r,b,a])
        if u1>RIGHT:
            m.bay(l,a,b,r,tone='ffecce')
        else:
            m.face(pts,'ffeddc',s*Z,uv=uv)
    if m.level!=2:
        curl(m,s)
        ties(m,V(ARM,.347,s*EDGE),Y,r=.0247,width=.049)
def curl(m,s):
    # Small raised scroll on each outside return. Begin at a tightly
    # wound centre. Fade into the thicker shoulder of the handrail.
    n=15 if m.level==0 else 9
    t=np.linspace(0.,1.,n)
    angle=t*tau*1.37-1.24
    radius=.0034+.029*t
    pos=np.column_stack((-.16+np.cos(angle)*radius,.46+np.sin(angle)*radius,s*(EDGE+.0255-.006*t)))
    thick=.0047+.005*t
    m.pole(pos,thick,5 if m.level==0 else 4,hint=Z,c='e5bf9a',start=True,end=False,wrap=False)
def chaise(level=0):
    if level==2:
        from canebake import finish
        return finish(proxy(),chaise(0))
    m=Cane(level)
    deck(m)
    for s in [-1,1]:arms(m,s)
    return m

def make(add):
    add('caned-chaise','Rolled-arm chaise','Furniture','chaise longue daybed wicker rattan bent wood cane lounge reed seat veranda armchair',
        'Reclining cane bed with arched elbow rests, a turned foot under each return and a pair of raised scrolls. Head to the left, foot along +X. Place the centre of the floor span at the origin.',chaise,(42,17),
        states=[('room','Room','Lighter turning and smaller finish sheet. The woven panels still admit light.',lambda:chaise(1)),
                ('distant','Distant','Solid woven panels, simplified arms and feet for a small silhouette.',lambda:chaise(2))],
        summary='One material across the complete frame. Paired vertical strands, a passing weft and spiral lashings are baked into the cane finish.')
