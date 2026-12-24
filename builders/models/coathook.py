"""Beech hanger. The local Z axis is the centreline of a 32 mm rail.
A separate hook and bay make room for clothes to be fitted individually.
All three copies can use the same vertices and material in the assembly.
"""
from oldpaint import *
from build import part
from tulipcase import ROD
from metalpress import pressing
BEECH='d69b5e';HONEY='e2ab70';LIGHT='ffc888';DARK='ad703c'
def hanger(level=0):
    # A short flat on the underside rests on the crown of the rail.
    m=painted(level)
    r=.00235
    arc=[(-.2,-72),(-.24,-46),(-3,-36),(-10,-29),(-17,-22),(-20,-13),(-21,-3),
         (-20.5,5),(-17,11.9),(-11,16.55),(-6,18.35),(-2,18.35),(2,18.35),(6,18.35),
         (11,16.6),(17,12.),(20.45,5),(21,-4),(20,-7)]
    if level:arc=[arc[k] for k in [0,2,4,6,8,10,13,15,17]]
    arc.insert(next(i for i,p in enumerate(arc) if p[0]>0.),(0.,18.35))
    m.pipe([V(x,y,0.)*.001 for x,y in arc],r,'d29951',8 if not level else 4,ref=Z)
    if not level:
        pressing(m,[(6,-74,'93613b'),(6,-70,'bb813c'),(4,-68,'f2bc6e'),(4,-64,'d79347'),(0,-64,'ffc66c')],9,axis=Y)
    # The shoulder follows a shallow radius with a notch for a strap.
    edge=[(0.,-70.,-104.,9.1),(32.,-72.,-101.,9.7),(83.,-88.,-112.,11.3),
        (131.,-103.,-126.,12.2),(154.,-108.,-133.,12.8),(158.,-116.,-134.,13.1),
        (164.,-116.9,-136.,13.52),(168.,-110.,-138.,14.6),(195.,-117.,-152.,17.6),
        (206.,-122.,-166.,18.),(213.,-132.,-177.,15.6),(215.,-150.,-182.,12.9),
        (217.,-163.,-185.,9.46)]
    if level:edge=[edge[i]for i in ([0,1,4,5,7,9,10,11,12] if level==1 else [0,2,7,10,11])]
    values=[(-x,a,b,d) for x,a,b,d in edge[:0:-1]]+edge
    def slice(x,u,b,d):
        C=V(x,(u+b)*.5,0.)*.001
        cross=rect(u-b,2*d,2.41 if not level else 0)
        return C+np.column_stack([np.zeros(len(cross)),cross])*.001
    rows=[slice(*r)for r in values]
    start=len(m.faces)
    k=m.tile/.244
    for i,(p,q)in enumerate(zip(rows,rows[1:])):
        for j in range(len(p)):
            n=(j+1)%len(p)
            t=np.array([p[j],p[n],q[n],q[j]])
            midpoint=(p+q).mean(0)*.5
            side=t.mean(0)-midpoint
            v=1 if abs(side[2])>abs(side[1]) else 2
            col=(BEECH if v==1 else LIGHT if side[1]>0 else DARK)
            m.face(t,col,uv=(t[:,[0,v]]+V(.1,.17))*k,smooth=('v',j) if i not in (5,6,17,18) else None)
    for j,s in ((0,-1),(-1,1)):
        p=rows[j]
        m.face(p,DARK,s*X,uv=(p[:,1:]+V(.212,.139))*k)
    retile(m,start)
    # Leave two lengths of shoulder below the trouser rail.
    if level<2:
        start=len(m.faces)
        m.cylinder(V(-.213,-.164,0.),V(.213,-.164,0.),.00648,HONEY,9 if not level else 6,
                   caps=False,smooth=True,uv=(0.,1.746*m.tile))
        retile(m,start)
    return m
def row(l=0):
    s='room' if l else None
    return [part('beech-hanger',*(ROD+x*X),90.,state=s) for x in (-.266,-.214,.258)]
def make(add):
    add('beech-hanger','Notched coat hanger','Objects',
        'hanger clothing clothes rail wardrobe hook beech wood dress straps trousers coat',
        'A bowed wooden coat hanger with a brass hook, sloping shoulders, strap notches and a trouser bar. The local Z axis runs along the centre of a 32 mm rail.',
        hanger,(21,18),base=('near','Near'),states=[
        ('room','Room','Six-sided crossbar and simpler hook.',lambda:hanger(1)),
        ('distant','Distant','Shoulders and hook for dense rows of clothes.',lambda:hanger(2))])
    add('linen-bay', 'Spare hangers', 'Furniture',
        'wardrobe armoire hangers clothes rail linen low-poly hanger dress cupboard opening',
        'Three hangers in the tall bay with room for a dress. The pivot is on the floor against the wall.',
        [part('tulip-press', state='open'), *row(0)], (13, 13),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('open', 'Open', 'Three hangers in the tall bay with room for a dress. The pivot is on the floor against the wall.'),
            ('room', 'Open, room', 'Lighter parts at the same placements, for the far side of a room.', [part('tulip-press', state='room-open'), *row(1)]),
            ('swing', 'Swinging', 'Spare hangers in motion.', [part('tulip-press', state='turn'), *row(0)]),
            ('swing-room', 'Swinging, room', 'Lighter parts at the same placements, for the far side of a room.', [part('tulip-press', state='room-turn'), *row(1)]),
        ])
