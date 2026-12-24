"""Open pot-board dresser. Zero against the wall, facing +Z. Keep the
rack, drawer and board datums across distances. A single static draw call
is sufficient when closed. The moving state separates one drawer only.
"""
from oldpaint import *
from build import part
from metalpress import pressing
import shapely

JADE='487872';SEA='65958a';AQUA='78a79c';EGG='a6c6ac';TEAL='305954';SHADE='26433c'
OAK='ba8453';EDGE='e0af75';HONEYSUCKLE='cf985d';WALNUT='734526'
GOLD='d48a35';SUN='ffd98b';BRONZE='8c541d';SHADOW='723f22'
RUN=.304
PERIOD=3.84
WIDE=1.628
BOARD=.182
COOK=.854
HIGH=[1.216,1.575,1.894]
def rail(m,heights,z,depth,y,c,s=1):
    # A sawn lower curve. Triangulate monotone strips, with one upper
    # edge per cut. Endgrain meets the two pillars at the outer limits.
    n=m.tile/.244
    start=len(m.faces)
    for a,b in zip(heights,heights[1:]):
        x,l=a;X1,h=b
        q=np.array([[x,l,z],[X1,h,z],[X1,y,z],[x,y,z]])*.001
        p=q+Z*depth*.001
        m.face(p,c,Z,uv=p[:,[0,1]]*n)
        m.face(q,tint(c,.86),-Z,uv=q[:,[0,1]]*n)
        m.face([q[0],p[0],p[1],q[1]],tint(c,.91),-Y,uv=uvbox(x*.001*n,l*.001*n,(X1-x)*.001*n,n*.001*depth))
    retile(m,start)
def cornice(m):
    l=m.lod
    if l==2:
        timber(m,(0,2067,141),(1528,86,282),JADE)
        timber(m,(0,2119.5,152),(1590,19,304),AQUA)
        return
    # A central inverted fan and a pair of drooping points. The rack
    # stays usable to the full depth behind the saw cuts.
    curve=[(0,2011),(54,1997),(87,1997),(117,2005),(128,2024),(169,2048),(211,2065),
      (267,2072),(336,2076),(399,2070),(449,2057),(476,2037),(481,2014),(492,2007),
      (513,2007),(522,2013),(534,2024),(570,2045),(629,2053),(677,2051),(706,2038),(730,2009)]
    if l:curve=[curve[i] for i in (0,2,4,6,8,10,13,15,17,19,21)]
    rail(m,[(-x,y) for x,y in curve[:0:-1]]+curve,240,29,2082,SEA)
    timber(m,(0,2090,142),(1548,16,284),TEAL,b=2)
    timber(m,(0,2103,148),(1578,10,296),AQUA)
    timber(m,(0,2117,152),(1590,18,304),JADE,b=2.9)
    timber(m,(0,2127.5,153),(1596,3,306),EGG)
def foot(m,x,z,front=True):
    l=m.lod
    if l==2:
        timber(m,(x,308.5,z),(66,617,66),JADE,skip='Y')
        return
    if not front:
        timber(m,(x,308.5,z),(64,617,64),TEAL,skip='Y',b=1.7)
        return
    start=len(m.faces)
    profile=[(21.,0,TEAL),(22,8,JADE),(28,17,SEA),(28.21,22,JADE),(22,31,SEA),
          (17.4,45,JADE),(20.6,107,JADE),(25,112,AQUA),(25,124,TEAL),(24,130,SEA)]
    shaft=[(25,193,JADE),(26,202,AQUA),(21,208,TEAL),(20,217,JADE),(25,222,AQUA),
        (19.5,235,JADE),(16,278,TEAL),(19.65,399,SEA),(24,433,AQUA),(27,458,SEA),
        (26,470,JADE),(21,478,JADE),(19.4,484,TEAL),(24,490,SEA),(25,498,JADE),(26,505,AQUA)]
    if l:
        profile=[profile[i] for i in (0,2,4,5,6,9)]
        shaft=[shaft[i] for i in (0,4,6,9,12,15)]
    for path in (profile,shaft):
        rows=[(*q,(q[1]+47)*m.tile*.001/.244) for q in path]
        if path is profile:rows.insert(0,(0,0,TEAL,m.tile*.149))
        pressing(m,rows,8 if not l else 6,axis=Y,at=V(x,0.,z)*.001,ref=X,u=(0,m.tile*.681))
    retile(m,start)
    timber(m,(x,161.5,z),(64,63,64),JADE,b=1.7)
    timber(m,(x,561.,z),(64,112,64),SEA,skip='Y',b=1.4)
    if not l:
        m.cylinder(V(x,164,z+32)*.001,V(x,164,z+33)*.001,.0047,OAK,7,caps=True)
def base(m,inside):
    l=m.lod
    for side in [-1,1]:
        foot(m,734*side,49,False)
        foot(m,734*side,469,True)
        timber(m,(734*side,164,259),(46,33,356),JADE)
        timber(m,(734*side,572,259),(43,83,356),JADE)
    timber(m,(0,165,261),(1404,34,487),SEA,b=2.5)
    if l!=2:
        timber(m,(0,153,508.5),(1404,11,8),TEAL,skip='zxX')
        timber(m,(0,166.2,508.5),(1404,15.4,8),AQUA,skip='zxX',b=1.8)
        timber(m,(0,552,45),(1404,130,25),TEAL,skip='xXY')
    curve=[(0,515),(17,515),(35,523),(58,546),(93,565),(154,579),(249,585),(379,587),(462,583),
       (527,570),(550,556),(571,548),(589,550),(610,563),(637,564),(668,553),(687,532),(702,511)]
    if not l:
        rail(m,[(-x,y)for x,y in curve[:0:-1]]+curve,464,27,617,JADE)
    elif l==1:
        curve=[curve[i] for i in (0,3,5,7,9,11,14,17)]
        rail(m,[(-x,y)for x,y in curve[:0:-1]]+curve,466,24,617,JADE)
    else:timber(m,(0,577.,469),(1404,80,34),JADE)
    if not inside:
        timber(m,(0,716.5,259),(1532,199,484),TEAL,skip='Y',b=2.61)
        return
    timber(m,(0,630,265),(1532,26,496),JADE)
    timber(m,(0,809.5,265),(1532,13,496),TEAL,skip='Y')
    timber(m,(0,723,29),(1532,160,24),TEAL,skip='Yy')
    for side in [-1,1]:
        timber(m,(side*502,721,271),(457,156,460),TEAL,skip='y')
        timber(m,(side*750,723,277),(32,160,472),JADE,skip='Yyz')
        timber(m,(side*251.5,723,277),(36,160,472),JADE,skip='Yyz')
def rack(m):
    l=m.lod
    timber(m,(0,835,274.5),(1628,38,549),HONEYSUCKLE,b=4.)
    if not l:
        timber(m,(0,812,524),(1556,8.,18),AQUA,b=1.5)
        timber(m,(0,805,524),(1542,6.,18),JADE)
    if l==2:
        timber(m,(0,1439,12),(1460,1170,24),TEAL)
    else:
        for k in range(12):
            gap=1460/12
            timber(m,((k-5.5)*gap,1468,12),(gap,1228,24),tint(JADE,1.+.034*sin(k*4.21)),skip='Yy',b=1.41)
    for side in [-1,1]:
        timber(m,(747*side,1468 if l<2 else 1439,134.5),(34,1228 if l<2 else 1170,269),
            SEA,skip='Yy',b=2.)
        if not l:
            timber(m,(747*side,890,279),(34,72,20),AQUA,b=2.)
            timber(m,(747*side,2055,276),(34,54,14),JADE)
    for i,y in enumerate(HIGH):
        y*=1000
        timber(m,(0,y-14,147),(1460,28,242),HONEYSUCKLE if not l else OAK,skip='Xx',b=2.88)
        if l==2:timber(m,(0,y+4.,113),(1460,8,11),TEAL)
        if l!=2:
            timber(m,(0,y-18,273),(1460,22,10),SEA,b=1.31)
            timber(m,(0,y-34,265),(1460,10,26),TEAL)
            # A low bar under the shoulder of leaning plates.
            timber(m,(0,y+4.,113),(1460,8,11),JADE,b=1.62)
    cornice(m)

def pull(m,x,y,z):
    prof=[(19.,0.,BRONZE),(20,2.38,GOLD),(17,3.,SUN),(11.46,4.42,BRONZE),
          (6.4,7.,BRONZE),(6,13.,GOLD),(11,17.,GOLD),(14.54,21.,BRONZE),
          (15.,26.,GOLD),(9.53,30.,SUN),(0,31.,GOLD)]
    if m.lod:prof=[prof[i] for i in [0,3,5,8,10]]
    pressing(m,prof,9 if not m.lod else 6,axis=Z,at=V(x,y,z)*.001)
def drawer(m,x,slide=0,inside=False):
    l=m.lod
    z=slide*1000
    timber(m,(x,723,z+511),(458,154,20),SEA,b=2.2)
    if l!=2:
        timber(m,(x,723,z+523),(428,128,4),TEAL,skip='z')
        timber(m,(x,723,z+528),(416,117,6),AQUA,skip='z',b=1.47)
    pull(m,x,723,z+(521 if l==2 else 531))
    if inside:
        # A 414 x 357 mm tray with a flat centre and no hidden bottom.
        timber(m,(x,649,z+308),(442,12,386),OAK)
        for side in (-1,1):
            timber(m,(x+side*214,718,z+308),(14,126,386),EDGE,skip='y')
        timber(m,(x,712.,z+122.5),(414,114,15),OAK,skip='yXx')
def travel(t):
    return RUN*(ramp(t,.174,1.372)-ramp(t,2.368,3.581))
def cabinet(level=0,moving=False,extended=False):
    m=painted(level)
    base(m,moving or extended)
    rack(m)
    for side in [-1,1]:drawer(m,503*side)
    if moving:
        keys=[(i*PERIOD/84.,0.,0.,travel(i*PERIOD/84.)) for i in range(85)]
        m.slide(len(m.faces),'Middle drawer',V(0.,.643,.115),keys)
    drawer(m,0,RUN if extended else 0.,moving or extended)
    return m
def make(add):
    add('potboard','Painted pot-board dresser','Furniture',
      'dresser kitchen furniture open welsh pot board plate rack oak shelves drawer dining cupboard green',
      'A green kitchen dresser with a scrolled cornice, turned legs and brass pulls. Rack boards at 1.216, 1.575 and 1.894 m. Counter at 854 mm. The pot board leaves 148 mm clear underneath.',
      cabinet,(24,13),base=('closed','Closed'),states=[
       ('slide','Open and close','Middle drawer moves 304 mm on its runners. A 3.84 second loop.',lambda:cabinet(moving=True)),
       ('open','Drawer out','A clear tray at 655 mm with its front pulled 304 mm out.',lambda:cabinet(extended=True)),
       ('room','Room','Lighter fittings and a simplified cornice.',lambda:cabinet(1)),
       ('distant','Distant','Flat colours, square legs and simple rails.',lambda:cabinet(2))],
       summary='Place against the wall at Z=0. Clear shelf depth 146 mm in front of the plate strips. Pot board at 182 mm.')
