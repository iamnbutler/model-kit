"""Cabinet for dresses and folded things. A continuous hanging rod,
a narrow fixed bank of shelves and two independently pinned leaves.
Closed variants omit the interior fittings. The pivot is on the wall.
"""
from linseed import *
from metalpress import pressing
from welsh import pull
from build import part
PERIOD=6.8
ARC=99.
ROD=V(-.341,1.777,.283)
LEVELS=(.187,.516,.834,1.174,1.513,1.921)
WIDTH=1.516
def pin(s):return V(.676*s,0.,.585)
def feet(m,x,z):
    if m.lod==2:
        timber(m,(x,55,z),(91,110,91),LEAD,skip='Y')
        return
    first=len(m.faces)
    leg=[(0,0,DEEP),(34,0,DEEP),(36,17,LEAD),(31,23,WOOD),
         (39,32,STORM),(50,47,LAKE),(54,61,OPAL),(54,73,STORM),
         (47,89,LEAD),(37,95,DEEP),(37,102,STORM),(48,110,LEAD)]
    if m.lod:leg=[leg[i]for i in (0,1,5,7,11)]
    pressing(m,[(r,h,c,(h+23)/244*m.tile) for r,h,c in leg],8 if not m.lod else 6,
        at=V(x,0,z)*.001,u=(0.,m.tile*1.22),phase=pi/8)
    retile(m,first)
def plinth(m):
    for x in (-656,656):
        for z in (74,502):feet(m,x,z)
    rows=[(110,124,1496,600,OPAL),(124,132,1488,596,LEAD),(132,158,1452,576,STORM),(158,162,1490,596,LINE),(162,187,1514,606,LAKE)]
    crown=[(1921,1942,1452,581,LEAD),(1942,1947,1472,592,LINE),(1947,1976,1488,596,STORM),(1976,1992,1504,603,OPAL),(1992,2008,1516,608,LAKE)]
    if m.lod==1:
        rows=[(110,132,1496,600,LEAD),*rows[2:]]
        crown=[(1921,1947,1472,592,LEAD),(1947,1976,1490,599,STORM),(1976,2008,1516,608,LAKE)]
    if m.lod==2:
        rows=[(110,162,1470,582,STORM),rows[-1]]
        crown=[(1921,1975,1453,578,STORM),(1975,2008,1516,608,LAKE)]
    for b,t,w,d,c in rows+crown:timber(m,(0,(t+b)/2,d/2),(w,t-b,d),c,b=min(2.23,(t-b)*.31))
def shell(m,fitted):
    l=m.lod
    plinth(m)
    if l==2 and not fitted:
        timber(m,(0,1054,276),(1452,1734,552),STORM,skip='yY')
        timber(m,(0,1054,563),(1436,1734,22),DEEP,skip='yYz')
        return
    timber(m,(0,1054,8),(1344,1734,16),WOOD if fitted else LEAD,skip='yY')
    for s in [-1,1]:
        timber(m,(s*699,1054,287),(54,1734,574),LAKE,skip='yY',b=2.4)
        if l<2:
            timber(m,(s*727,1054,282),(2,1574,418),DEEP,skip='x' if s>0 else 'X')
            timber(m,(s*729,1054,282),(2,1544,392),STORM,skip='x' if s>0 else 'X')
        if not l:
            for x in (683,711):timber(m,(s*x,1054,576),(6,1734,4),OPAL,skip='yYz',b=1.8)
    if not fitted:
        timber(m,(0,1054,532),(1344,1734,24),DEEP,skip='xXyY')
        return
    # Unobstructed left bay x -0.672 .. -0.010, z .016 .. .551.
    # Shelf tops on round datums in the right bay.
    timber(m,(0,1054,278),(20,1734,524),'9e6238',skip='Yy')
    for y in LEVELS[1:-1]:
        timber(m,(341,y*1000-11,274),(662,22,516),'c1844b',skip='xXz',b=2.46)
        if l==0:timber(m,(341,y*1000-11,534.5),(662,18,5),'deaa68',skip='z',b=1.2)
    start=len(m.faces)
    m.cylinder(V(-.672,1.777,.283),V(-.010,1.777,.283),.016,'deab68',12 if l==0 else 8,
        smooth=True,caps=False,uv=(0.,2.42*m.tile))
    retile(m,start)
    for x,s in [(-.672,1),(-.010,-1)]:
        a=V(x,1.777,.283)
        m.cylinder(a,a+s*.011*X,(.036,.030),'b87e3e',9 if not l else 6)
def joints(m,s,active):
    # Each flange is fixed to its timber and stays on its own side of
    # the barrel. Include a short length of pin fixed to the lower knuckle.
    pinat=pin(s);n=10 if not m.lod else 6
    for y in (.332,1.759):
        origin=pinat+y*Y
        if active:
            m.cylinder(origin-.039*Y,origin+.039*Y,.009,'cc8e48',n,smooth=True)
            m.box(origin+V(-.014*s,0,-.004),(.032,.064,.0065),'a06939')
            m.box(origin+V(-.023*s,0,-.0077),(.017,.061,.004),'ddae5a')
        else:
            for t in (-1,1):
                b=origin+t*.039*Y;e=b+t*.021*Y
                m.cylinder(b,e,.00908,'98653c',n,smooth=True)
                if not m.lod:m.cylinder(e,e+t*.006*Y,(.0104,.0075),'dfa94e',n)
                m.box(origin+V(s*.017,t*.0495,-.006),(.033,.017,.008),'be8848')
                m.box(origin+V(s*.026,t*.0495,-.010),(.017,.015,.004),'b87a37')
def leaf(m,s):
    l=m.lod
    x=336*s
    if l!=2:
        # Actual frames surround the painted panels. The top panel is
        # replaced on the front only, retaining grain on its rear.
        for u in (-1,1):timber(m,(x+u*295,1054,565),(76,1726,28),LAKE,b=2.74)
        for y,h in [(247,112),(694,92),(1866,102)]:
            timber(m,(x,y,565),(514,h,28),LAKE,skip='xX',b=2.24)
        for y,h,dec in [(475.5,345,False),(1277.5,1075,True)]:
            timber(m,(x,y,565),(514,h,13),STORM,skip='xXyY')
            timber(m,(x,y,574),(478,h-34,5),LEAD,skip='z'+('Z' if dec else ''),b=1.73)
            if dec:front(m,V(x,y,576.5),478,h-34,s)
            elif l==0:
                timber(m,(x,y,577.73),(418,h-82,2.46),STORM,skip='z',b=1.04)
            for j in [-1,1]:
                timber(m,(x+j*248,y,574),(18,h,5),OPAL,skip='z',b=1.21)
                timber(m,(x,y+j*(h*.5-8.5),574),(478,17,5),OPAL,skip='z',b=1.18)
                if l==0:
                    timber(m,(x+j*242,y,577.5),(4,h,2),LINE,skip='z')
                    timber(m,(x,y+j*(h*.5-14),577.5),(478,4,2),LINE,skip='z')
        joints(m,s,True)
        pull(m,40*s,998,579)
        if l==0:
            p=V(.04*s,.956,.579)
            m.cylinder(p,p+.003*Z,.0095,'c08543',10)
            m.box(p+V(0.,-.008,.002),(.008,.018,.003),'cd9958')
            m.cylinder(p+.003*Z,p+.00374*Z,.0035,'2a1f19',8)
    else:
        timber(m,(x,1054,566),(666,1726,26),LAKE)
        for y,h in [(475.5,329),(1277.5,1059)]:
            timber(m,(x,y,580),(486,h,2),LEAD,skip='z'+('Z' if y>500 else ''))
            if y>500:front(m,V(x,y,581),486,h,s)
        a=V(.04*s,.998,.579)
        m.cylinder(a,a+.031*Z,(.011,.017),'e59946',5)
def swing(t,s):
    v=t+(.245 if s>0 else -.115)
    return s*ARC*(ramp(v,.45,2.28)-ramp(v,4.34,6.39))
def press(level=0,state='closed'):
    m=enamel(level)
    shell(m,state!='closed')
    if level<2:
        for s in (-1,1):joints(m,s,False)
    for s in (-1,1):
        a=enamel(level)
        leaf(a,s)
        centre=pin(s)
        if state=='turn':
            m.joint(len(m.faces),'Hanging space' if s<0 else 'Linen shelves',centre,
                [(t,swing(t,s),0.,0.)for t in np.linspace(0.,PERIOD,96).tolist()])
        R=rot(s*ARC if state=='open' else 0.)
        m.put(a,centre-R@centre,R)
    return m
def make(add):
    add('tulip-press','Tulip wardrobe','Furniture',
      'wardrobe cupboard armoire press linen clothes hanger rod bedroom flower painted tulip folky folk art shelf doors hinge moving',
      'Two hand-painted doors over turned feet. Closed for dressing a room. The open and moving states have a clothes rail to the left and a set of shelves to the right.',
      press,(24,13),base=('closed','Closed'),states=[
       ('room','Room','Simplified fittings and moulding.',lambda:press(1)),
       ('distant','Distant','Omit the interior and use a small copy of the flowers.',lambda:press(2)),
       ('open','Open','Both doors turned out 99 degrees.',lambda:press(0,'open')),
       ('room-open','Room open','Both bays accessible.',lambda:press(1,'open')),
       ('turn','Opening','Two doors opening on brass hinges.',lambda:press(0,'turn')),
       ('room-turn','Room opening','Moving doors with lighter hardware.',lambda:press(1,'turn'))],
      summary='Back at Z zero. Diameter 32 mm rail at Y 1.777 m, Z 0.283 m. Shelves at 187, 516, 834, 1174 and 1513 mm.')
