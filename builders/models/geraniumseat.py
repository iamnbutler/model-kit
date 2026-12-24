"""A long stone seat and two matching pots. Level the footing, then
lay the end stones at a 2 mm expansion joint from the bench."""
from build import part
from layout import placed
from gardenstone import WALL,PIER,CROWN,LEVEL,LENGTH,DEPTH
REST='geranium-seat'
CUT=['','-room','-distant']
OFFSET=LENGTH+DEPTH*.5+.002
def register(l):
    state=[None,'room','distant'][l]
    out=[part(WALL,state=state)]
    for sign,angle,slant in [(-1.,26.,.936),(1.,-108.,1.023)]:
        x=sign*OFFSET
        out.append(part(PIER,x,state=state))
        out.extend(placed('potted-geranium',x,CROWN,0.,angle,slant,state=state))
    return out
def make(add):
    add('geranium-seat', 'Geranium seat', 'Architecture',
        'garden limestone bench seat outdoor square geranium flowers pot stone street terrace planter red plant low-poly room distant',
        'Two planters stand on the capstones of a garden seat. The coping leaves room for three people. Align the centre of the seat with the ground and keep 3.91 m clear along the wall.',
        register(0), (24.0, 16.0),
        summary='Seven placements from four models. Both piers and each pair of pots and flowers share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Two planters stand on the capstones of a garden seat. The coping leaves room for three people. Align the centre of the seat with the ground and keep 3.91 m clear along the wall.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', register(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', register(2)),
        ])
