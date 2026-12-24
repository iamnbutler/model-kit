"""Oiled timber opening into a shop. When seen from the street, +Z is
toward the observer. Socket centred on the floor. A fanlight stays in
the frame when the door is open. The fixed sash can also be used alone.
"""
from casement import rail,bases
from brassing import slotted
from fittings import *
from build import part
from metalpress import pressing
from reveals import WELLS

WIDTH=1.216
HEIGHT=2.368
REVEAL=.526
SIDELIGHT=.836
SIDE_H=1.53
HEAD=2.011
OPENING=2.089
FOOT=.032
SWING=101.5
TIME=6.74
WING=.520
DEPTH=.03
JOINT=V(.523,0,-.058)
GRIP=V(-.439,1.014,0)
TOP=2.004
BOTTOM=.039
TAN='c1a591'
CORE='bba285'
SUN='ddb78e'
END='a88f7a'
THIN='a07e66'
EDGE='f6d39d'
RED='6d4530'
COPPER='ad7044'
BRASS='d69a54'
GOLD='f3bb6e'
BLACK='644438'

# All frame members are dimensioned by the faces that bound their fields.
def member(w,l,x0,y0,x1,y1,depth,z=0,col=TAN,b=.0024,skip='',seed=0):
    rail(w,l,((x0+x1)*.5,(y0+y1)*.5,z),(x1-x0,y1-y0,depth),col,b,skip,seed)

def lights(rows,lev,x,y,width,h,nx=1,ny=1,bar=.029,z=0):
    wood,brass,glass=rows.values()
    # Bars separate real sheets and keep the ripples registered between
    # the inner and outer glass surfaces.
    span=(width+bar)/nx;step=(h+bar)/ny
    for u in range(1,nx):
        a=x+span*u
        member(wood,lev,a-bar,y,a,y+h,.032,z,TAN,.00156,'xX',u*.249)
    for u in range(nx):
        a=x+span*u
        for v in range(1,ny):
            b=y+step*v
            member(wood,lev,a,b-bar,a+span-bar,b,.031,z,CORE,.00151,'xX',v*.47)
        for v in range(ny):
            b=y+step*v
            glass.sheet(V(a+(span-bar)*.5,b+(step-bar)*.5,z),span-bar,step-bar,(a+.36,b+.11),.471)
    if not lev:
        # Thin stop and a bright quirk on each side of the field.
        for side in [-1,1]:
            for a in [x,x+width-.012]:
                member(wood,lev,a,y,a+.012,y+h,.017,z+side*.0123,SUN,.0019,'xX')
            for b in [y,y+h-.012]:
                member(wood,lev,x+.012,b,x+width-.012,b+.012,.017,z+side*.0123,SUN,.0021,'xX')

def sidelight(lev=0):
    kit=Mechanism(bases(lev))
    wood,brass,glass=kit.fixed.values()
    w=SIDELIGHT*.5
    ins=w-.058
    top=SIDE_H-.061
    rail(wood,lev,(0,.033,0),(SIDELIGHT,.066,.371),SUN,.0035)
    member(wood,lev,-w,top,w,SIDE_H,.13,0,TAN)
    for a in [-w,ins]:member(wood,lev,a,.066,a+.058,top,.124,0,CORE,.0027,'xX')
    member(wood,lev,-ins,1.238,ins,1.287,.066,0,SUN,.0024,'xX')
    lights(kit.fixed,lev,-ins,.066,2.*ins,1.238-.066)
    lights(kit.fixed,lev,-ins,1.287,2.*ins,top-1.287,3 if lev<2 else 1,bar=.022)
    if not lev:
        for side in [-1,1]:
            member(wood,lev,-w+.006,.044,w-.006,.056,.014,side*.189,CORE,.0017)
            member(wood,lev,-w+.002,top+.012,w-.002,top+.023,.015,side*.067,CORE,.0023)
    return kit

def frame(rows,lev):
    w,b,g=rows.values()
    edge=WIDTH*.5;above=HEIGHT-.081
    member(w,lev,-edge,above,edge,HEIGHT,.132,.016,TAN)
    member(w,lev,-edge,0,edge,FOOT,.242,.003,SUN,.0035)
    for a in (-edge,REVEAL):
        member(w,lev,a,FOOT,a+.082,above,.091,.005,TAN,.0032,'xX')
    member(w,lev,-REVEAL,HEAD,REVEAL,OPENING,.097,.006,TAN,.0029,'xX')
    lights(rows,lev,-REVEAL,OPENING,2.*REVEAL,above-OPENING,4 if lev<2 else 2,bar=.028,z=.014)
    if lev==2:return
    for a in [-REVEAL,REVEAL-.024]:
        member(w,lev,a,FOOT,a+.024,HEAD,.028,.046,END,.0021,'xX')
    member(w,lev,-REVEAL+.024,HEAD-.018,REVEAL-.024,HEAD,.027,.046,END,.002,'xX')
    if lev:return
    for a in [-edge+.011,edge-.031]:
        member(w,lev,a,FOOT,a+.020,above,.016,.054,SUN,.0038,'xX')
    member(w,lev,-edge+.001,HEAD+.011,edge-.001,HEAD+.031,.04,.072,EDGE,.0027)
    # Bronze nosing over the threshold. Flat where the heel falls.
    b.box(V(0,.03311,.061),(1.046,.00221,.046),COPPER,skip='y')
    for x in [-.478,-.158,.158,.478]:slotted(b,V(x,.034215,.062),Y,.0039)

def fields(w,lev,x0,x1,low,high):
    # A sunk oak field with a single bevel on both sides. The inside
    # face has a darker tone. The upper light shares its central line.
    if lev:
        member(w,lev,x0,low,x1,high,.029,0,THIN if lev==2 else CORE,.0,'xXyY')
        return
    for side in (-1,1):
        def ring(d,z):
            return [V(a,b,z*side) for a,b in [(x0+d,low+d),(x1-d,low+d),(x1-d,high-d),(x0+d,high-d)]]
        rings=[ring(0,.026),ring(.008,.0234),ring(.015,.011),ring(.031,.01095),ring(.0475,.0181),ring(.053,.0193)]
        colors=[END,SUN,THIN,CORE,TAN,SUN]
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            for k in range(4):
                i=(k+1)%4
                q=[a[k],a[i],b[i],b[k]]
                shadow=.894 if side<0 else 1.
                c=[tint(colors[j],shadow)]*2+[tint(colors[j+1],shadow)]*2
                uv=[V((p[0] if k%2==0 else p[1])+.07,(p[1] if k%2==0 else p[0])+p[2]*.31)*w.tile/.331 for p in q]
                w.face(q,c,Z*side,uv=uv)
        w.face(rings[-1],TAN if side>0 else CORE,Z*side,uv=[V(p[1],p[0])*w.tile/.29 for p in rings[-1]])

def door(rows,lev):
    w,b,g=rows.values()
    field=WING-.114
    for a in (-WING,field):member(w,lev,a,BOTTOM,a+.114,TOP,.06,0,TAN,.0032,seed=a*.47)
    for y,h,col in [(BOTTOM,.16,END),(.769,.126,CORE),(1.91,TOP-1.91,TAN)]:
        member(w,lev,-field,y,field,y+h,.06,0,col,.0026,'xX')
    member(w,lev,-.036,BOTTOM+.16,.036,.769,.054,0,CORE,.0028,'xX')
    for a in [-field,.036]:fields(w,lev,a,a+field-.036,BOTTOM+.16,.769)
    lights(rows,lev,-field,.895,2.*field,1.91-.895,3 if lev<2 else 1,2 if lev<2 else 1,.025)
    if lev==2:return
    member(w,lev,-WING+.031,.144,WING-.031,.177,.028,.043,SUN,.0035)
    member(w,lev,-WING+.024,.778,WING-.024,.797,.021,.039,EDGE,.0029)
    if not lev:
        # Narrow kick plate secured at each corner. A shallow return
        # inside the drip rail shelters the edge of the panel.
        b.box(V(0,.094,.0307),(.946,.078,.0017),COPPER,skip='z')
        for i in range(6):
            x=-.464+i*.1856
            for y in [.063,.125]:
                slotted(b,V(x,y,.03155),Z,.00328)

JOINTS=[.264,1.116,1.822]
def pivot(br,y,on_frame):
    h=JOINT+y*Y
    # The steel pin belongs to the frame. There are 0.31 mm clear
    # above and below the rotating knuckle.
    if on_frame:
        for s in [-1,1]:
            lo,hi=sorted([s*.02431,s*.056])
            br.cylinder(h+lo*Y,h+hi*Y,.01014,BLACK,8)
            p=h+V(.0302,s*.040,.0149)
            br.box(p,(.051,.028,.0069),COPPER,skip='Z')
            br.box(h+V(.0077,s*.04,.009),(.0086,.023,.0184),COPPER)
            slotted(br,p+X*.0134-Z*.00345,-Z,.0041)
            br.cylinder(h+.056*s*Y,h+.061*s*Y,(.0101,.0064),GOLD,8,caps=(False,True))
    else:
        br.cylinder(h-.024*Y,h+.024*Y,.00997,BRASS,8)
        br.box(h+V(-.00765,0,.01144),V(.007,.041,.027),COPPER)
        q=h+V(-.041,0,.0254)
        br.box(q,(.064,.044,.00522),COPPER,skip='Z')
        for s in (-1,1):
            slotted(br,q+V(-.015,.013*s,-.00261),-Z,.0041)

def hardware(rows,lev,moving=None):
    w,b,g=rows.values()
    m=moving if moving is not None else b
    for side in [-1,1]:
        if lev==2:
            w.box(GRIP+side*Z*.053,(.034,.034,.046),'d49446')
            w.box(GRIP+V(.057,0,side*.081),(.137,.024,.017),'e8bd67')
            continue
        z=Z*side
        if not lev:
            q=GRIP+z*.0328-Y*.042
            # An arched back plate, with dark recess behind the key.
            def point(x,y,d=.003):return q+V(x,y,d*side)
            outline=[(-.026,-.063),(-.024,-.079),(-.018,-.086),(0.,-.093),(.018,-.086),(.024,-.079),
                (.026,-.063),(.026,.063),(.024,.078),(.018,.087),(0,.093),(-.018,.087),(-.024,.078),(-.026,.063)]
            front=[point(x,y) for x,y in outline]
            back=[point(x,y,-.003) for x,y in outline]
            b.face(front,COPPER,z)
            for j in range(len(front)):
                a,c=front[j-1],front[j]
                b.face([a,c,back[j],back[j-1]],BRASS,a+c-2*q-.006*z)
            for v in [.073,-.075]:
                slotted(b,point(0,v),z,.00384)
            b.cylinder(point(0,-.031),point(0,-.031,.006),.01783,BRASS,10,caps=(False,True))
            b.cylinder(point(0,-.0263,.0059),point(0,-.0263,.0061),.00631,'31201f',8,caps=(False,True))
            b.face([point(x,y,.00621) for x,y in [(-.0027,-.029),(.0027,-.029),(.0041,-.041),(-.0041,-.041)]],'31201f',z)
        b.cylinder(GRIP+z*.03,GRIP+z*.042,.0225,COPPER,8,caps=(False,True),smooth=True)
        # Both levers are keyed to the same spindle.
        if lev:
            m.cylinder(GRIP+z*.042,GRIP+z*.089,.012,BRASS,6,caps=(False,True))
            m.beam(GRIP+z*.083,GRIP+z*.083+.126*X,.019,.019,BRASS,ref=Y)
        else:
            pressing(m,[(15.8,42.0,COPPER),(18.7,44.27,GOLD),(15.94,48.38,BRASS),
                     (9.37,52.2,COPPER),(8.7,65.5,COPPER),(11.9,72.83,BRASS),
                     (14.7,79.7,BRASS),(13.38,87.3,GOLD),(9.,92.,BRASS),(0,94.3,GOLD)],
                     9,axis=z,at=GRIP)
            curve=[(0,0,82),(17,0,82),(33,1,87),(57,3,91),(86,3,90),(107,1.6,87),
                    (118,2,82),(125,4,73),(126,5,69)]
            m.pipe([GRIP+.001*(x*X+y*Y+d*z) for x,y,d in curve],
                [.0092,.0081,.00873,.01054,.01193,.0117,.01086,.0079,.00614],
                [COPPER,BRASS,BRASS,GOLD,BRASS,GOLD,BRASS,COPPER,BRASS],8,
                ref=Y,caps=(False,True))
    if not lev:
        for h in JOINTS:pivot(b,h,False)
def action(handle):
    if handle:
        return [(t,0,0,a) for t,a in [
            (0,0),(.31,0),(.381,-2.413),(.52,-20.7),(.584,-23.7),(.86,-23.7),
            (1.08,-3.93),(1.179,0),(5.53,0),(5.758,-22),(5.91,-23.7),
            (6.227,-23.7),(6.341,-12),(6.462,0),(TIME,0)]]
    key=[(0,0),(.597,0),(.728,1.92),(.938,12.378),(1.268,43.926),(1.603,82.447),
         (1.82,98.089),(1.991,101.5),(2.209,100.671),(2.402,SWING)]
    return [(t,-a,0,0) for t,a in key+[(TIME-t,a) for t,a in reversed(key)]]

def front(lev=0,pose='shut'):
    kit=Mechanism(bases(lev))
    frame(kit.fixed,lev)
    hinge=kit.fixed
    brass=None
    if pose=='turn':
        hinge=kit.body('Inward',JOINT,rotations=action(False))
        brass=kit.body('Spindle',GRIP,rotations=action(True),parent=1)['Burnished brass']
    elif pose=='open':
        hinge=kit.body('Inward',JOINT,angle=(-SWING,0,0))
    if not lev:
        for h in JOINTS:pivot(kit.fixed['Burnished brass'],h,True)
    door(hinge,lev)
    hardware(hinge,lev,brass)
    return kit
def make(add):
    add('shop-fanlight','Oak shop door with fanlight','Architecture',
        'street door fanlight shop entry entrance timber wood oak opening brass hinge glazed glass animation',
        'A framed oak door with six upper panes, two sunk panels and a transom. Looks out along +Z, hinges on the right, swings inward. Opening 1216 by 2368 mm. Seat at the middle of the threshold.',
        front,(28,12),base=('shut','Shut'),states=[
            ('open','Open','The door folded 101.5 degrees into the shop.',lambda:front(pose='open')),
            ('turn','Open and close','The handle turns before the door opens. The same spindle drives both levers. A 6.74 second loop.',lambda:front(pose='turn')),
            ('room','Room','Simpler metalwork with single panes. Closed.',lambda:front(1)),
            ('room-open','Room open','The same reduced door held open.',lambda:front(1,'open')),
            ('distant','Distant','One light in the leaf and two above it.',lambda:front(2)),
            ('distant-open','Distant open','Reduced street view with a clear passage.',lambda:front(2,'open'))],
        summary='The frame stays fixed. The pivot of the door is at the lower hinge axis and each lever follows the shaft. One set of wood, glass and metal finishes.')
    add('clear-light','Tall shop window','Architecture',
        'shop window single pane light sidelight oak fanlight reveal display glass street',
        'A broad clear pane for a sign or a shop display. Three small lights above it. Bottom centred at zero. Fits an opening 836 by 1530 mm.',
        sidelight,(31,14),states=[
            ('room','Room','The same sight lines with lighter joinery.',lambda:sidelight(1)),
            ('distant','Distant','One upper light and simple unbroken glass.',lambda:sidelight(2))],
        summary='For the smaller opening in the lime entrance. The main sheet is empty, so the objects behind it can change.')
