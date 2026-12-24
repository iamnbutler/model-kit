"""An enamel bedroom clock, usable from either side of a nightstand.

The dial, winding keys and brass alarm are a single primitive on a
shelf. The clockwork options keep real spindle centres for the hands
and the hammer. There is no glass plane or print on top of the hands.
"""
from wakecase import *
from fittings import Mechanism
from scipy.spatial.transform import Rotation
from math import sin,cos,pi,radians,tau
STATES=[('still',0,''),('running',0,'time'),('ringing',0,'ring'),('room',1,''),('room-ringing',1,'ring'),('distant',2,'')]
OFFSETS=(HOUR*Z,MINUTE*Z,SECS+SMALL*Z)
HAND_NAMES=('Hour','Minute','Seconds')
# Peak of the swing. The bells tilt out and touch the upper edge
# of the striker. Verify the two extremes on the serialized mesh.
ANGLE=(30.224599,31.214869)
def stroke(l):
    swing=ANGLE[l]
    # Ten full cycles per second. Slow the final quarter of each
    # impact, and linger just briefly for the release at the lip.
    keys=[]
    for k in range(20):
        side=1. if k%2==0 else -1.
        for dt,x in [(0.,.0),(.012,.634),(.019,.918),(.023,1.),(.027,.997),(.031,.932),(.037,.718)]:
            keys.append((.05*k+dt,.0,-6.8,-side*swing*x))
    keys.append((1.,.0,-6.8,.0))
    return keys
def ticks():
    marks=[(.0,.0,-6.8,-ANGLES[2])]
    for i in range(60):
        a=ANGLES[2]+6.*i
        for dt,x in [(.893,.0),(.903,.77),(.914,4.44),(.924,6.327),(.951,5.919),(.978,6.)]:
            marks.append((i+dt,.0,-6.8,-a-x))
    return [*marks,(60.,.0,-6.8,-360.-ANGLES[2])]
@lru_cache(None)
def alarm(level):
    m=Form(level)
    mallet(m)
    return m
LAYER='Brass and sea glass enamel'
def rig(l,action=''):
    assert (l,action)in [(level,mode) for _,level,mode in STATES]
    mech=Mechanism({LAYER:surface(l)})
    g=mech.fixed[LAYER]
    g.put(fixed(l),CENTER*.001,TILT,scale=.001)
    if l==2:return mech
    # Static instances keep their feet at the world pivot. For a
    # moving piece use an actual node at the hinge. The local axis
    # points towards the player (+Z), so clockwise turns are negative.
    def pivot(q,part,head,angle=.0,keys=None,child=False):
        pin=world(q)*.001
        if not child:
            g.put(part,pin,TILT@rot(-angle,Z),scale=.001)
            return
        m=mech.body(head,pin,rotations=keys,angle=(.0,-6.8,-angle))[LAYER]
        m.put(part,pin,scale=.001)
    if action=='ring':
        a=Form(l)
        a.put(alarm(l),-STRIKE)
        pivot(STRIKE,a,'Striker',keys=stroke(l),child=True)
    else:g.put(alarm(l),CENTER*.001,TILT,scale=.001)
    for i,p in enumerate(OFFSETS):
        if i==2 and l:continue
        pivot(p,hand(l,i),HAND_NAMES[i],ANGLES[i],ticks()if i==2 and action=='time'else None,action=='time')
    return mech
def enamel():return rig(0)
def make(add):
    add('enamel-alarm','Seven thirteen','Objects',
        'alarm clock wind up mechanical brass bell key bedside bedroom enamel time seconds hand dial clockwork',
        'A sea-green alarm clock with two brass bells, a small seconds dial and two open winding keys. The case leans back on three feet. Place the origin on a shelf facing +Z.',
        enamel,(19,12),
        summary='One opaque draw at rest. The seconds hand ticks for one minute. The ringing versions use a one-second loop at either distance. Each moving part turns on its spindle.',
        base=('still','On the nightstand'),
        states=[
          ('running','Small seconds','Sixty ticks. Hour, Minute and Seconds have individual pivots. The two long hands stay at 7.13. Post-rotate either about local Z to change the time.',lambda:rig(0,'time')),
          ('ringing','Time to get up','The hammer strikes the two bells in turn. One second, twenty strikes, one moving child.',lambda:rig(0,'ring')),
          ('room','Across the room','Smaller dial print with the red seconds hand included and folded keys. Use on a shelf in a larger room.',lambda:rig(1)),
          ('room-ringing','From the landing','Same bell motion, fewer cuts in the metalwork and a smaller face.',lambda:rig(1,'ring')),
          ('distant','Through the door','Printed hands and a simple painted outline on the stepped case. Keep the same placement.',lambda:rig(2))])
