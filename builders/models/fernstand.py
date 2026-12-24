"""A single fern set into a planted jardinière."""
from build import part
import fernfrond,reedpot
SLUGS=['parlour-fern','parlour-fern:room','parlour-fern:lane','parlour-fern:distant']
def layout(l):
    state=fernfrond.STATES[l]if l else None
    return [part(reedpot.NAME[3:],state=state),part(fernfrond.HERE,.0,reedpot.SOIL+.000004,.0,17.472,state=state)]
def make(add):
    add('parlour-fern', 'Parlour fern', 'Garden',
        'tropical fern plant jardiniere indoor pot glazed green leaf garden shade foliage living room hall low-poly',
        'An arching sword fern above a high green bowl. Pivot at the base of the pedestal. Turn each copy slightly to vary the fall of the leaves.',
        layout(0), (34.0, 19.0),
        summary='A single glazed pot and a plant on the same vertical axis. The rosette starts at the surface of the soil.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'An arching sword fern above a high green bowl. Pivot at the base of the pedestal. Turn each copy slightly to vary the fall of the leaves.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', layout(1)),
            ('lane', 'Lane', 'Parlour fern, lane.', layout(2)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', layout(3)),
        ])
