"""A one-room shop with independent entrance, high sash, floor
and pantiles. Pivots measure from the street under the room centre.
The three plinth courses carry real returns at all four corners."""
from build import part
from layout import cluster
from highcourse import corner
from stepsquare import SPAN,THICK,HEIGHT
from reveals import H
HALF=SPAN*.5
EDGE=HALF+THICK
SWING=.685
# Use the actual binary32 half-span of one panel, including the
# joints at centre. A double 366 mm would leave subpixel cracks.
PLANK=float.fromhex('0x1.76c8b40000000p-2')
def low(l=0):return corner(l,3)
def shell(l=0,window=-90.,opened=False,openair=False):
    if opened and window==90.:
        raise ValueError('Keep the right wall free for the door handle.')
    state=[None,'room','distant'][l]
    def bay(k,*args):return part(k,*args,state=state)
    out=[]
    for yaw in [0,90,180,-90]:
        kind='entrance'if yaw==0 else ('sash'if yaw==window else 'wall')
        pieces=[bay('limestone-base',0.,0.,EDGE),bay('lime-'+kind,0.,HEIGHT,HALF,180.)]
        if kind=='entrance':
            door=['open','room-open','distant-open'][l] if opened else state
            pieces.extend([part('shop-fanlight',SWING,HEIGHT,EDGE-.125,state=door),
               bay('clear-light',-.834,HEIGHT+.674,EDGE-.125),
               bay('limestone-steps',SWING,0.,EDGE)])
        if kind=='sash':
            glass=['raised','room-up','distant-up'][l] if openair else state
            pieces.append(part('box-sash',.0,HEIGHT+.762,EDGE-.122,180.,state=glass))
        out.extend(cluster(pieces,yaw=yaw))
    for a in (-1.,1.):
        for b in (-1.,1.):
            x=a*(HALF+.5*THICK)
            yaw=.0 if b>0 else 180.
            out.extend([bay('low-return',x,.0,b*EDGE,yaw),bay('lime-pier',x,HEIGHT,b*HALF,180.-yaw)])
    if not l:
        out.extend([dict(part('smoked-boards'),translation=[x*PLANK,HEIGHT,z*PLANK])for x in [-3,-1,1,3]for z in [-3,-1,1,3]])
    else:
        out.append(part('oak-course',0.,HEIGHT,0.,scale=HALF,state=None if l==1 else 'distant'))
    out.append(bay('four-hips',0.,HEIGHT+H,.0))
    return out
def make(add):
    add('low-return','Three-course limestone return','Architecture',
        'stone return building corner shop ashlar plinth steps pier wall limestone masonry',
        'A square end to the dressed limestone base. One face looks towards +Z. Align the middle of this face with either side of a wall on the pavement. Supports a 244 mm pier at 474 mm.',
        low,(37,17),states=[
           ('room','Street','Simple courses and a small sediment map.',lambda:low(1)),
           ('distant','Distant','The full footprint with flat mustard stone.',lambda:low(2))],
        summary='The three stone courses continue around the corners of a room. One opaque draw.')
    add('hip-cottage', 'The shop on the turn', 'Buildings',
        'shop cottage small market stall one room house terracotta hipped roof modular street limestone glazing pantile low-poly',
        'One square room and three street steps. Set the centre at grade. The door opens to a floor at 474 mm. Keep the right wall clear of trim for its handle. Leave 3.06 m clear from the centre towards +Z for the steps. The eaves reach 1.9 m to each side.',
        shell(0, -90.0, True, True), (-33, 28),
        summary='A raised sash, an open oak door and a freestanding tiled roof. Remove the roof for a top view. The close floor has sixteen individually replaceable panels.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'One square room and three street steps. Set the centre at grade. The door opens to a floor at 474 mm. Keep the right wall clear of trim for its handle. Leave 3.06 m clear from the centre towards +Z for the steps. The eaves reach 1.9 m to each side.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', shell(1, -90.0, True, True)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', shell(2, -90.0, True, True)),
        ])
