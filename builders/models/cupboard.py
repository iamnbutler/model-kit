"""Simple porcelain blanks, the painter's tools and shop shelving.
All heights in metres except the wheel profiles. The shelf backs are at Z zero.
"""
from mesh import *
from colors import *
from kiln import turn,ear
from joinery import grain,timber,strut
from build import part
from layout import placed
from fit import Model
import random

iv='fff5db'
biscuit='dfba89'
pitch_angle=73
back=.031+.062*cos(radians(pitch_angle))
offset=.126*sin(radians(pitch_angle))-.025*cos(radians(pitch_angle))
lip=back+.126*cos(radians(pitch_angle))+.028*sin(radians(pitch_angle))+.0055

def mug(far=False,painted=False):
    m=Mesh(ao=.012,rough=.624 if painted else .34)
    if far:
        turn(m,[(34,0,biscuit),(44,21,iv),(47,113,iv),(40,113,iv),(34,14,'eece9d')],8)
        ear(m,[(45,93),(74,90),(75,62),(43,31)],6.25,iv,4)
        return m
    if painted:
        # Cobalt and iron oxide feathered into a single horizontal band.
        p=Paint(128,64)
        rng=random.Random(131)
        p.grad((14,0,128,64),'d2daca','94a7a7')
        for i in [0,1]:
            y=(6,51)[i]
            p.line([(15,y),(128,y)],cobalt,1.3)
            for x in range(14,129):
                u=x-15
                p.line([(x,y+3),(x,y+8+sin(u/110*tau*3)*.68+rng.random())],blue,1.18)
        for i in range(76):
            x=rng.uniform(14,128);y=rng.uniform(4,61)
            d=rng.random()**3*2.2+.38
            col=rng.choice(['769799','a89777','546383','8c9e8b'])
            p.oval((x-d*.78,y-d,x+d*.78,y+d),col)
        m.paint=p
        turn(m,[(35,0,'995f45'),(37,5,walnut,63),(42,11,sand,60),(45,72,'56747e',20),
         (47,103,spruce,4),(49,116,brass,1),(44,116,iv),(39,39,'8aa9ab'),(37,11,'5d8494')],12)
        for ps,c,u,*_ in m.faces:
            if np.any(u[:,0]>15):u[:,0]=15+(u[:,0]-1)*.436
        ear(m,[(44,87),(57,99),(72,96),(78,84),(74,59),(64,50),(42,44)],6,cobalt,5)
        return m
    turn(m,[(33,0,biscuit),(33,4,cream),(40,9,iv),(45,24,iv),(47,107,iv),
        (48,113,'fff9e9'),(43,113,iv),(41,39,'ffefd0'),(35,15,'f0deb9'),(27,9,'f1dabc')],12)
    ear(m,[(45,91),(58,99),(75,94),(81,79),(77,59),(64,43),(43,27)],6.5,iv,5)
    return m

def rack(far=False):
    m=Mesh(ao=.148,paint=grain(),rough=.73)
    for s in [-1,1]:
        x=s*.676
        timber(m,(x,1.008,.171),(.046,2.016,.321 if far else .286),cedar,2,trim='Z',skip='Y')
        if not far:
            for z in [.014,.328]:
                timber(m,(x,1.011,z),(.055,2.022,.028),walnut,4,skip='Y')
            for y in [.089,1.935]:
                m.box((x,y,.332),(.061,.116,.032),bronze)
                m.cylinder((x,y,.344),(x,y,.351),.014,gold,6,caps=(False,True))
    # The grooved back keeps leaning plates clear of the wall.
    timber(m,(0,1.057,.016),(1.318,1.893,.03),'824e33',4)
    if not far:
        for x in [-.608,-.304,0,.304,.608]:
            m.box((x,1.08,.031),(.007,1.881,.005),bark,skip='yYz')
    for i in range(6):
        level=.196+i*.307
        timber(m,(0,level-.016,.182),(1.321,.032,.314),oak,i,skip='Xx')
        if not far:
            timber(m,(0,level-.024,.334),(1.311,.044,.021),walnut,1,skip='Xxz')
        if i==4:timber(m,(0,level+.007,lip),(1.312,.014,.011),brass,3,skip='Xxy')
    timber(m,(0,.116,.288),(1.324,.108,.045),dark,4,trim='Z',skip='Xx')
    timber(m,(0,2.024,.182),(1.48,.059,.36),dark,4,trim='Z')
    timber(m,(0,2.06,.198),(1.501,.024,.394),oak,3)
    return m

dark='673a32'

def peg_shelf():
    m=Mesh(ao=.095,rough=.694,paint=grain())
    timber(m,(0,-.02,.129),(1.377,.04,.258),oak,0)
    timber(m,(0,-.037,.254),(1.394,.047,.019),walnut,2,trim='Z',skip='z')
    for s in [-1,1]:
        x=s*.537
        timber(m,(x,-.2055,.027),(.067,.331,.054),walnut,2,skip='Y')
        strut(m,(x,-.315,.04),(x,-.046,.211),.044,.05,oak,4,ref=X,skip='z')
        m.cylinder((x,-.342,.032),(x,-.342,.057),.009,gold,7,caps=(False,True))
    for x in [-.307,0,.307]:
        m.pipe([(x,-.025,.193),(x,-.146,.193),(x,-.166,.207),(x,-.163,.234),(x,-.139,.24)],.0064,brass,5,ref=X,caps=(False,True))
    return m

def brushes():
    p=[part('bands-pot',0,0,0,4)]
    for i,yaw in enumerate([8,93,165,256]):
        name='liner-brush' if i!=3 else 'wash-brush'
        roll=[78,82,78,86][i]
        scale=[1.12,1,1.19,1.02][i]
        R=rot(yaw)@rot(roll,Z)
        # The bottom point of the handle sits on the floor of the pot.
        obj=Model(name)
        pts=next(obj.geometry())[1]@R.T*scale
        p0=pts[pts[:,1].argmin()]
        t=rot(yaw)@V(.011 if i!=3 else .017,.011,0)-p0
        p.append(part(name,*t,angles=(yaw,0,roll),scale=scale))
    return p

def stock():
    a=[part('china-rack')]
    rng=random.Random(27)
    for i in range(6):
        y=.196+.307*i
        if i==4:
            for j in range(4):
                # Tangency on the rear edge of the rim. Rim rests behind a brass lip.
                a.append(part('bridge-plate',(j-1.5)*.304,y+offset,back,angles=(0,pitch_angle,0),state='distant'))
            continue
        for j in range(7):
            if i==3 and j in [2,3]:continue
            x=(j-3)*.178-.011
            if i==0:
                a.append(part('moss-milk-jug',x,y,.211,rng.uniform(-21,1),state='distant'))
            elif i==5 and j in (2,4):
                a.append(part('honey-jug',x,y,.201,-45,state='distant'))
            else:
                a.append(part('plain-mug',x,y,.237+rng.uniform(-.013,.009),rng.uniform(-23,14),state='distant'))
    return a

def make(add):
    add('plain-mug','Creamware mug','Kitchen','blank white glazed pottery coffee tea mug ceramic bisque handle plain',
        'A warm ivory glaze and plain rim. The finger hole stays open even on a high shelf.',mug,(-23,21),
         states=[('distant','Distant','Octagonal shop and pantry version.',lambda:mug(True))])
    add('bands-pot','Blue band brush pot','Containers','studio painting paint pot mug wash water cup holder stripes crock workshop',
        'Two uneven cobalt bands over pale, freckled slip. The well is 10.5 cm deep.',lambda:mug(painted=True),(-28,24))
    add('china-rack','Six-shelf dresser','Furniture','ceramic display shelves cupboard china pottery dish shop rack plate timber cabinet',
        'Six shelves with 30.7 cm between courses, starting at 19.6 cm. A raised strip holds up plates on the fifth. The back meets the wall at Z zero.',rack,(25,14),
        states=[('distant','Distant','Open shelves and plate strip, with reduced trim.',lambda:rack(True))])
    add('hook-ledge','Wooden shelf and hooks','Furniture','peg hook hanging brackets wall shelf ledge kitchen brass towel',
        'Three curled brass hooks and two angle braces. The pivot marks the top of the board on the wall.',peg_shelf,(32,17))
    add('brushes','Glaze brushes','Tools','pottery paint brush cup tools studio liner glaze ceramic brushes',
        'Three liners and a flat brush in a banded mug. Their handles reach the bottom of the pot.',brushes(),(-31,17))
    add('shop-stock','China for sale','Furniture','stock cupboard shop display shelving inventory mugs white jugs mass plates dresser',
        'Plain mugs, pitchers and four transfer plates, with two spaces left after a sale. Five unique parts stock the dresser.',stock(),(19,12))
    add('work-bay','Window work bay','Architecture','craft atelier pottery daylight interior bay module bench room sash clay table ledge',
        'An open drawer under a raised sash, on a two-metre patch of worn boards. Line up more bays at two-metre intervals.',
        [part('oak-course',0,0,1),part('workroom-sash',state='up'),*placed('wedging-bench',0,0,.508),
         *placed('brushes',-.473,.951,.146,-22),part('moss-milk-jug',.433,.951,.136,22)],(-32,22))
