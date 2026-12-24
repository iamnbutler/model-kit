"""Upstairs counterbalanced sash. The lower frame is kept in its own
channel. The wall catch is forward of the glass and above the moving
strike. Turn it clear before lifting. +Z towards the room.
"""
from oldpaint import painted,timber
from fittings import *
from brassing import Antique,slotted
from blown import Light
from reveals import core
from build import part
from pavers import ramp
from metalpress import pressing

WIDTH=1.336
HEIGHT=1.652
BASE=.762
SEAT=.061
GLASS=.122
LIFT=.624
TURN=-98.2
PERIOD=6.4
STOP=V(.621,.877,.090)
SEA='37625a';DARK='203e3a';LINING='6b8e7d';BROWN='a86f42'
CREAM='f2dbad';PUTTY='ddc28f';WHITE='fff4cc';SLATE='4d4d44'
GOLD='dc9744';PATINA='84512e'
def wall(level=0):
    return core(holes=[(-.668,BASE,.668,BASE+HEIGHT)],lev=level)
def box(kit,level=0):
    w,b,g=kit.values()
    timber(w,(0,30.5,0),(1336,61,428),BROWN,b=4.45)
    timber(w,(0,1620.,0),(1336,64,168),SEA,b=2.12)
    for s in (-1,1):
        timber(w,(s*622.5,824.5,0),(91,1527,128),SEA,skip='Yy',b=2.45)
        if level==2:continue
        # Three stops on each lining. The centre one separates the runs.
        for z,d,c in [(-55,14,SEA),(0.,6.6,DARK),(55.,14,LINING)]:
            timber(w,(s*573.,824.5,z),(8,1527,d),c,skip='Yy')
        timber(w,(s*622.,824.5,70),(81,1527,12),LINING,b=1.54)
        if level==0:
            timber(w,(s*648.,824.5,79),(11,1527,6),CREAM,b=1.34)
            timber(w,(s*595.,824.5,79),(9,1527,6),SEA,b=1.24)
            timber(w,(s*621.,824.5,-68),(82,1527,8),LINING,b=1.16)
    if level!=2:
        timber(w,(0,42.,218),(1334,12,8),PUTTY,b=1.8)
        timber(w,(0,12.,-219),(1334,11,10),DARK,b=1.85)
        timber(w,(0,1604.,91),(1334,18,14),LINING,b=2.61)
    if not level:
        # A plate fixed to the right lining. The projecting journal
        # stops just short of the pivoting thumb latch.
        b.box(V(.621,.877,.0785),(.038,.093,.005),PATINA,b=.00137)
        for s in [-1,1]:slotted(b,V(.621,.877+s*.034,.08101),Z,.00281)
        pressing(b,[(.0,0.,PATINA),(12.17,0.,PATINA),(12.7,2.,GOLD),(9.91,3.71,GOLD),
                (5.87,4.39,PATINA),(5.14,8.87,GOLD),(0.,8.87,GOLD)],10,
                at=V(.621,.877,.081),axis=Z)
def handle(kit):
    w,b,g=kit.values()
    # Wide end stamp and a roughly polished thumb on its back.
    b.box(STOP+V(-.034,0,.0057),(.068,.012,.0088),GOLD,b=.00198)
    b.cylinder(STOP,STOP+.0112*Z,(.01041,.00953),PATINA,10)
    b.cylinder(STOP+.0112*Z,STOP+.0132*Z,(.00928,.00611),GOLD,10,caps=(False,True))
    slotted(b,STOP+.01323*Z,Z,.00364)
    tip=STOP-.064*X
    b.cylinder(tip-.00114*Z,tip+.01261*Z,(.00968,.0101),GOLD,11)
    b.cylinder(tip+.01262*Z,tip+.01641*Z,(.0084,.0053),PATINA,10,caps=(False,True))
def lifts(b,y,z):
    # Curled finger pull, anchored at two brass pads.
    for side in [-1,1]:
        a=V(.347*side,y,z)
        for s in [-1,1]:
            p=a+s*X*.042
            b.box(p+.00161*Z,(.019,.041,.00322),PATINA,b=.00097)
            for q in [-1,1]:slotted(b,p+.003221*Z+q*.0143*Y,Z,.00226)
        b.pipe([a+u*.001*X+v*.001*Z for u,v in [(-42,3.22),(-42,20.),
            (-38.22,26.),(-32.7,28.),(32.7,28.),(38.22,26.),(42.,20.),(42.,3.22)]],
            .0042,GOLD,7,ref=Y,caps=False)
def pane(kit,level,sliding):
    w,b,g=kit.values()
    z=25. if sliding else -25.
    bottom,top=(64.,859.) if sliding else (814.,1585.)
    sill,head=(69.,44.) if sliding else (46.,56.)
    # Full-height end bars. The pane is bedded on the centreline,
    # with putty tapered away from the sight line on the outer face.
    for side in (-1.,1.):
        timber(w,(side*549.5,(top+bottom)*.5,z),(49.,top-bottom,41.),CREAM,b=1.76)
    for y,h in [(bottom+.5*sill,sill),(top-.5*head,head)]:
        timber(w,(0,y,z),(1050.,h,41.),CREAM,skip='Xx',b=1.91)
    lo,hi=bottom+sill,top-head
    tall=hi-lo
    div=20.
    if level==2:
        for u in [-1,1]:
            timber(w,(u*178,(hi+lo)*.5,z),(div,tall,27),CREAM)
    else:
        for u in [-1,1]:
            timber(w,(u*178,(hi+lo)*.5,z),(div,tall,31),CREAM,b=1.81)
    panels=[(-525.,-188.),(-168.,168.),(188.,525.)]
    mid=(hi+lo)*.5
    for x1,x2 in panels:
        x=(x1+x2)*.5
        timber(w,(x,mid,z),(x2-x1,18,31 if level<2 else 27),CREAM,b=1.79,skip='xX')
        for y1,y2 in [(lo,mid-9.),(mid+9.,hi)]:
            h=y2-y1
            y=(y1+y2)*.5
            g.sheet(V(x,y,z)*.001,(x2-x1)*.001,h*.001,uv=(x*.001,y*.001))
            if level:continue
            # Bead along each of the four edges. A shared bevel runs to
            # the glass with space left for expansion against its rebate.
            for s in [-1,1]:
                timber(w,(x+s*(.5*(x2-x1)-2.),y,z-7),(4.,h,9.96),PUTTY,b=1.67,skip='Yy')
                timber(w,(x,y+s*(.5*h-2.),z-7),(x2-x1-8.,4.,9.96),WHITE,b=1.48,skip='xX')
    if sliding and not level:
        lifts(b,.099,.04550)
        # Forward-projecting strike under the latch tongue. The two
        # brass bearing faces have about 2 mm clearance when seated.
        b.box(V(.548,.847,.0471),(.039,.021,.0032),PATINA,b=.00088)
        b.box(V(.551,.851,.0724),(.028,.014,.0474),GOLD,b=.00104)
        b.box(V(.551,.860,.0927),(.032,.010,.0102),PATINA,b=.00094)
        slotted(b,V(.532,.842,.04873),Z,.00237)
def path(t):
    t=min(t,PERIOD-t)
    return LIFT*ramp(t,.858,2.136),TURN*ramp(t,.188,.726)
def sash(level=0,position='closed'):
    kit=Mechanism({'Old enamel':lambda:painted(level),'Brass lifts':Antique,'Six lights':lambda:Light(level!=0)})
    box(kit.fixed,level)
    pane(kit.fixed,level,False)
    if position=='slide':
        ts=np.linspace(0.,PERIOD,193)
        row=kit.body('Lower sash',Y*.064,translations=[(t,0.,path(t)[0],0.) for t in ts])
        thumb=kit.body('Thumb catch',STOP,rotations=[(t,0.,0.,path(t)[1]) for t in ts])
        pane(row,level,True)
        handle(thumb)
    else:
        row=kit.blank();pane(row,level,True)
        kit.mount(row,np.eye(3),Y*(LIFT if position=='open' else 0.))
        if not level:
            thumb=kit.blank();handle(thumb)
            q=rot(TURN if position=='open' else 0.,Z)
            kit.mount(thumb,q,STOP-q@STOP)
    return kit
def lightwell(level=0,opened=False):
    s=[None,'room','distant'][level]
    t=(['raised','room-up','distant-up'] if opened else [None,'room','distant'])[level]
    return [part('lime-sash',state=s),part('box-sash',0,BASE,-.122,state=t)]
def make(add):
    add('lime-sash','Lime wall for a sash','Architecture',
        'window plaster wall lime aperture two faces upper bay sitting room kitchen',
        'A high-sill window opening in a 2.928 m square bay. Opening 1.336 × 1.652 m at 762 mm from the floor. Inner face +Z, 244 mm deep.',
        wall,(24,13),base=('near','At hand'),states=[
           ('room','Room','Broad areas of plaster with the original returns.',lambda:wall(1)),
           ('distant','Distant','Side returns without bevels. Matching aperture.',lambda:wall(2))])
    add('box-sash','Six-over-six box sash','Architecture',
        'window brass glass clear work sash catch opening lower sliding wood timber house',
        'Faded cream rails, green lining and a pair of brass lifts. Set in a 1.336 × 1.652 m aperture. Centre the frame in a 244 mm reveal with +Z on the room side.',
        sash,(19,9),base=('closed','Closed'),states=[
          ('raised','Raised','Thumb turned and the lower sash lifted 624 mm.',lambda:sash(0,'open')),
          ('slide','Unlatch and lift','Release the catch, lift, wait and close again. A 6.4 second loop.',lambda:sash(0,'slide')),
          ('room','Room','Shut with the timber bars and clear panes.',lambda:sash(1)),
          ('room-up','Room, raised','For a kitchen open to the air.',lambda:sash(1,'open')),
          ('distant','Distant','Green casing, twelve clear lights and square edges.',lambda:sash(2)),
          ('distant-up','Distant, raised','The raised outline with clear panes.',lambda:sash(2,'open'))],
        summary='Sill at +61 mm. Glass responds to the scene lighting. No painted scenery. The lower sash and wall catch have separate pivots.')
    add('high-sash','Open sash in plaster','Architecture','window wall plaster green cream house room sill daylight open',
        'An upper floor bay open for air. From the room side, the 92 mm sill is 823 mm above the floor.',lightwell(0,True),(23,13))
