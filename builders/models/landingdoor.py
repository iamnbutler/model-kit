"""Painted four-panel door and passage bay. Finish the back too. The same
frame takes the linen-cupboard leaf and the plain cased opening. The room
is along +Z. The lock spindle turns within the moving leaf's local space.
"""
from oldpaint import *
from fittings import Mechanism
from metalpress import pressing
from brassing import slotted
from reveals import core
from build import part
from pavers import ramp
GAP=.544
TOP=2.226
PIN=V(-.494,0,.157)
HUB=V(.425,.978,.116)
SEA='3f6c66';OLIVE='516f60';BLUE='729a88';SAGE='88a38b';DARK='32514b';WELL='2c4742'
PRIMARY='e0ceaa';EDGE='fff0ce';SHADE='aa875f';DEEP='976646';PINE='dba36c'
METAL='ab6d37';BRASS='f1b760';PATINA='7e4c2c';GOLD='ffd898';BLACK='463333'
ROTATE=-96.
PERIOD=5.2
def wall(level=0):
    return core(holes=[(-GAP,0.,GAP,TOP)],lev=level)
def casing(m,stop=True):
    l=m.lod
    # Jamb and head share the 244 mm plaster depth. The sleeve starts
    # and ends at the two finished wall faces, with separate architraves.
    for s in [-1,1]:
        timber(m,(524*s,1089,0),(40,2178,244),PRIMARY)
        if stop:timber(m,(495*s,1080,74.5),(18,2160,33),SHADE,b=1.51)
    timber(m,(0,2202,0),(1088,48,244),PRIMARY)
    if stop:timber(m,(0,2169,74.5),(1008,18,33),SHADE,b=1.48)
    for z in [1,-1]:
        for s in [-1,1]:
            timber(m,(557*s,1091,134*z),(94,2182,24),PRIMARY,b=2.37)
            if l!=2:
                timber(m,(598*s,1091,148*z),(12,2182,4),SHADE,b=1.38)
                timber(m,(534*s,1091,148*z),(18,2182,4),EDGE,b=1.11)
        timber(m,(0,2228,134*z),(1208,92,24),PRIMARY,b=1.8)
        if l!=2:
            timber(m,(0,2259,151*z),(1242,30,10),SHADE,b=2.03)
            timber(m,(0,2283,139*z),(1254,18,34),EDGE,b=2.23)
            timber(m,(0,2209,148*z),(1190,14,4),EDGE,b=1.27)
def hinges(m,turning=False):
    for y in [283.,1101.,1892.]:
        p=PIN+Y*y*.001
        if turning:
            # The barrel turns between the eyes, with a little end play.
            m.cylinder(p-Y*.0397,p+Y*.0397,.0092,METAL,8,smooth=True)
            m.box(V(-484,y,151)*.001,(.015,.070,.009),PATINA)
            m.box(V(-479,y,141)*.001,(.011,.068,.017),BRASS)
            continue
        for j in (-1,1):
            a=p+Y*j*.0401
            q=p+Y*j*.061
            m.cylinder(a,q,.0094,METAL,8,smooth=True)
            m.box(V(-509,y+j*50.,151.)*.001,(.029,.019,.007),PATINA)
            m.cylinder(q,q+Y*j*.006,(.011,.009),GOLD,8)
        m.box(V(-519,y,146.5)*.001,(.019,.099,.003),BRASS)
def panel(m):
    l=m.lod
    # Side stiles, three rails, muntins and thin floating central panels.
    # Keep the bottom edge 11 mm above worn or tiled thresholds.
    if l==2:
        timber(m,(0.,1091.,116.),(982,2160,40),SEA)
    else:
        for s in [-1,1]:timber(m,(433*s,1091.,116.),(116,2160,40),SEA,b=2.93)
        for y,h in [(99.,176),(955.,136),(2106.,130)]:
            timber(m,(0,y,116.),(750,h,40),SEA,b=2.18)
        for y,h in [(537.,700),(1532.,1018)]:
            timber(m,(0.,y,116.),(93,h,40),SEA,b=2.17)
            for s in (-1,1):
                x=210.75*s
                timber(m,(x,y,116.),(328.5,h,18),DARK)
                for f in (-1,1):
                    timber(m,(x,y,116.+f*11.5),(286.5,h-42.,5),OLIVE,b=2.181)
                    if l:continue
                    # Glazing beads. A deliberately fine dark line between
                    # board and bead gives a little depth at long grazing angles.
                    for a in [-1,1]:
                        timber(m,(x+156.25*a,y,116.+14*f),(16,h,10),BLUE,b=2.28)
                        timber(m,(x,y+a*(h/2-8),116.+14*f),(296.5,16,10),BLUE,b=2.21)
    if l:return
    hinges(m,True)
    # Both backplates are part of the leaf. Neither rotates with the levers.
    for s in (-1,1):
        outward=Z*s
        a=HUB+.020*outward
        m.box(a-.012*Y+.002*outward,(.049,.118,.004),METAL,b=.00173)
        pressing(m,[(7.96,4,PATINA),(19,4,BRASS),(19,6,BRASS),(14,7,GOLD),
                    (10,8,METAL),(10,10,PATINA),(7.96,10,PATINA),(7.96,4,PATINA)],12,axis=outward,at=a)
        for dy in [-.059,.036]:
            slotted(m,a+outward*.00401+Y*dy,outward,.00361)
def grip(m):
    l=m.lod
    # Bent brass return leaving knuckle space on each side.
    for s in [-1,1]:
        a=HUB+.02*Z*s
        if l:
            m.cylinder(a,a+.058*Z*s,.013,METAL,6)
            m.cylinder(a+.055*Z*s,a+.054*Z*s-.112*X,(.014,.011),BRASS,6)
            continue
        v=Z*s
        pressing(m,[(0,4.14,PATINA),(6.76,4.14,PATINA),(6.76,10.27,PATINA),(8.8,10.27,BRASS),(10.7,13,WIRE),(9.4,18,METAL),
            (8.2,35,METAL),(12,45,BRASS),(13.6,52,BRASS),(12.1,60,GOLD),
            (7.5,64,BRASS),(0.,65,METAL)],10,axis=v,at=a)
        pressing(m,[(0.,4,METAL),(9,4,BRASS),(9,17,METAL),(12,19,BRASS),
               (11,23,GOLD),(8.8,29,METAL),(10.7,86,BRASS),(12.6,99,GOLD),
               (10,107,BRASS),(6.,112,METAL),(0.,113,METAL)],9,axis=-X,at=a+.052*v)
WIRE='eeac54'
def turn(t):
    a=min(t,PERIOD-t)
    return ROTATE*ramp(a,.473,1.931),27.*ramp(a,.092,.422)*(1.-ramp(a,.728,1.09))
def joinery(level=0,pose='closed'):
    kit=Mechanism({'Milk paint':lambda:painted(level)})
    m=kit.fixed['Milk paint']
    casing(m,pose!='clear')
    if pose=='clear':return kit
    if not level:hinges(m)
    if pose=='swing':
        keys=np.linspace(0.,PERIOD,171)
        leaf=kit.body('Four panels',PIN,rotations=[(t,turn(t)[0],0.,0.) for t in keys])
        panel(leaf['Milk paint'])
        lever=kit.body('Turn spindle',HUB,rotations=[(t,0.,0.,turn(t)[1]) for t in keys],parent=1)
        grip(lever['Milk paint'])
    else:
        close=kit.blank()
        panel(close['Milk paint']);grip(close['Milk paint'])
        r=rot(ROTATE if pose=='open' else 0.)
        kit.mount(close,r,PIN-r@PIN)
    return kit
def opening(level=0,pose='open'):
    size=[None,'room','distant'][level]
    step=['open','room-open','distant-open'][level] if pose=='open' else size if pose=='closed' else pose
    return [part('lime-passage',state=size),part('green-panels',0,0,-.122,state=step)]
def make(add):
    add('lime-passage','Lime wall with passage','Architecture',
        'inside partition lime plaster opening doorway cottage passage wall',
        'A plaster partition with a 1,088 × 2,226 mm opening. A 2.928 m square bay, 244 mm deep. Origin at floor level, centred on the +Z face.',
        wall,(26,9),base=('near','Close'),states=[
        ('room','Room','Natural edge without fine plaster relief.',lambda:wall(1)),
        ('distant','Distant','A plain opening.',lambda:wall(2))])
    add('green-panels','Green four-panel door','Architecture',
        'door kitchen interior cottage four panel opening brass lever moving hinge animated passage casing',
        'A 244 mm lining, cream cornice and rebated green door. The hinge is on the left. Both brass levers turn and the door opens towards +Z. Origin in the middle of the opening.',
        joinery,(35,12),base=('closed','Closed'),states=[
        ('open','Open','Leaf opened through 96 degrees.',lambda:joinery(0,'open')),
        ('swing','Turn and open','A 5.2 second loop. Press the latch, push and let the latch return.',lambda:joinery(0,'swing')),
        ('clear','Cased opening','Just the sleeve, jambs and caps. No leaf or stops.',lambda:joinery(0,'clear')),
        ('room','Room','Painted panels without beads.',lambda:joinery(1)),
        ('room-open','Room open','Plain panels open.',lambda:joinery(1,'open')),
        ('distant','Distant','Simple leaf.',lambda:joinery(2)),
        ('distant-open','Distant open','Simple leaf open.',lambda:joinery(2,'open'))],
        summary='Fits a 1,088 × 2,226 mm opening. In local metres the hinge is (−0.494, 0, 0.157). The closed leaf has 11 mm floor clearance.')
    add('bedroom-passage', 'Panelled doorway', 'Architecture',
        'door wall doorway passage bedroom interior opening frame partition plaster low-poly',
        'A clear 972 mm passage at the stops.',
        opening(0, 'swing'), (-24, 16),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('door', 'With door', 'A clear 972 mm passage at the stops.'),
            ('clear', 'Open passage', 'Cream architraves frame an open passage between rooms.', opening(0, 'clear')),
        ])
