"""Rolled-lip fireclay. The body, waste, strainer and drain holes form
one closed manifold. The foot is flat and there are two broad areas on
the counter for a board. Section dimensions in millimetres.
"""
from smallpress import *
from build import part
from butlers import SINK,RIM,at_sink
from lemonpeel import onbar
from layout import cluster
WASTE=V(0.,.042,-.056)
FILL='f0e6cf';GLAZE='fff7e7';LIP='fffbee';BONE='f7f1e0';POOL='e5e2d3';FIRED='d7ba97'
SALT='c6c1a8';SHADE='ac9f88';NICKEL='969b8e';LIGHT='d5d7c1';RING='978872';LOW='524638';DARK='211d1c'
def profile(level):
    p=[(886,602,48,0,FIRED),(903,622,42,5,FILL,1),(910,636,40,12,FILL,1),
       (916,643,37,29,BONE,1),(924,651,32,265,GLAZE,1),(934,660,32,286,BONE,1),
       (931,657,34,300,GLAZE,1),(919,646,36,307,LIP,1),(906,631,40,310,LIP,1),
       (840,543,52,310,GLAZE),(825,530,57,307,LIP,2),(813,518,61,299,GLAZE,2),
       (806,514,62,281,BONE,2),(796,506,66,108,BONE,2),(789,497,71,83,BONE,2),
       (777,486,74,69,BONE,2),(753,462,77,59,POOL,2),(718,427,78,54,POOL,2)]
    if level==1:p=[p[k] for k in (0,2,4,5,7,8,9,11,13,15,17)]
    if level==2:p=[p[k] for k in (0,4,8,9,11,16)]
    return p
def sink(level=0):
    l=level
    m=Mesh(rough=.243,ao=.054 if l<2 else 0,metal=.018)
    _,edge=shell(m,profile(level),n=3-level,start=(FIRED,))
    n=len(edge)
    def disc(r,h):
        t=circle(n,pi/n)
        return WASTE+.001*(r*t[:,0,None]*X+r*t[:,1,None]*Z+(h-42.)*Y)
    def slope(r,h,c):
        nonlocal edge
        pts=disc(r,h)
        band(m,edge,pts,c)
        edge=pts
    if not l:
        slope(101,44,POOL)
        slope(62,42,POOL)
        slope(53,41,SALT)
        slope(49,40,SHADE)
        slope(46,41,NICKEL)
        slope(43,42,LIGHT)
        slope(37,42,NICKEL)
        slope(33,38,RING)
        slope(31,37,LOW)
        holes=[]
        for k in range(7):
            p=WASTE.copy()
            if k:p+=rot(k*60.+14.)@X*.019
            r=.0065 if k else .0058
            def loop(y,r):
                return np.asarray([p+X*cs*r+Z*sn*r+Y*(y-.042) for cs,sn in circle(7)])
            top=loop(.037,r+.0007)
            inner=loop(.035,r)
            bottom=loop(.023,r)
            holes.append(top)
            band(m,top,inner,LIGHT)
            band(m,inner,bottom,LOW)
            cover(m,bottom,DARK)
        punched(m,edge,holes,NICKEL)
    else:
        slope(49,41,POOL)
        if l==1:
            slope(44,42,LIGHT)
            slope(37,42,NICKEL)
            slope(30,37,RING)
        cover(m,edge,LOW)
    return m
def make(add):
    add('fireclay-sink','Rolled fireclay sink','Kitchen',
        'scullery sink kitchen basin ceramic belfast butler drain plug strainer fireclay glaze wash',
        'A 934 × 660 mm earthenware basin. Height 310 mm. Centre it on its flat foot with the apron towards +Z and waste towards the wall.',
        sink,(29.,35.),base=('near','Close'),states=[
        ('room','Room','A plain waste and rounded rim.',lambda:sink(1)),
        ('distant','Distant','A faceted but open well.',lambda:sink(2))],
        summary='The rolling lip, sloping well and seven deep strainer holes form one closed volume. The narrowing at the foot clears a cabinet face.')
