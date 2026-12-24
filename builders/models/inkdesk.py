"""An inkstand in use. Keep the bottle slots and pen groove true
as the geometry becomes simpler. Reuse both instances of the stopper
and bottle. Move one stopper onto the space between the wells.
"""
import inkledge,steelpoint,waveink
from build import part
from mesh import *
SLUGS=['ready-to-write','ready-to-write:room','ready-to-write:distant']
def layout(l,close=False):
    state=[None,'room','distant'][l]
    def at(k,x=.0,y=.0,z=.0,angle=.0):return part(k[3:],x*.001,y*.001,z*.001,angle,state=state)
    base=inkledge.DEPTH
    first=inkledge.NAME
    q=[at(first),at(steelpoint.NAME,.0,inkledge.RACE+.007,inkledge.FOCUS)]
    for j,(x,z)in enumerate(inkledge.WELLS):
        q.append(at(waveink.NAME,x,base+.007,z,-3.028+4.718*j))
        if close or j==1:
            q.append(at(waveink.TOP,x,base+.007+waveink.SEAT,z,13.75))
        else:q.append(at(waveink.TOP,.0,inkledge.TOP+.007,z+2.,-26.314))
    return q
def make(add):
    add('ready-to-write', 'Ready to write', 'Stationery',
        'desk pen inkstand ink nib glass bottle well letter stationery tool writing low-poly',
        'Two bottles in the walnut stand. The left stopper is resting between the wells. A green pen lies in front, pointing towards positive X. Origin on the desk at the centre of the block.',
        layout(0), (19.0, 27.0),
        summary='Four designs in six placements. Reuse the same two bottles and two glass stoppers.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Two bottles in the walnut stand. The left stopper is resting between the wells. A green pen lies in front, pointing towards positive X. Origin on the desk at the centre of the block.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', layout(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', layout(2)),
        ])
