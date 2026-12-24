"""Five usable treads under an open shop door. The outer bearings of
the two return stones close the wall to the width of a single room.
The first landing starts at Z zero and rises towards negative Z."""
from build import part
from highcourse import LENGTH,FULL,THICK,SPAN

def opening(l=0):
    state=[None,'room','distant'][l]
    # The clear opening is 685 mm to the right of the bay centre
    # when looking in from the pavement.
    x=-.685
    blocks=[part('limestone-steps',state=state),
            part('upper-landing',0,0,-LENGTH,state=state),
            part('high-plinth',x,0,-LENGTH,state=state),
            part('lime-entrance',x,FULL,-LENGTH-THICK,180.,state=state),
            part('shop-fanlight',0,FULL,-LENGTH-.125,state=['open','room-open','distant-open'][l]),
            part('clear-light',x-.834,FULL+.674,-LENGTH-.125,state=state)]
    for sign in [-1,1]:
        side=x+sign*(SPAN+THICK)*.5
        blocks.extend([part('high-return',side,0,-LENGTH,state=state),
           part('lime-pier',side,FULL,-LENGTH-THICK,180.,state=state)])
    return blocks
def make(add):
    add('five-rises', 'Five rises to the shop', 'Architecture',
        'stoop terrace clear shop window shopfront open door entrance steps stair high street stone limestone modular low-poly',
        'One entrance with a clear sidelight and two stone returns. Ten parts. Extend a wall behind each pier. The pivot is on the ground at the joint between the two stair modules. Floor at 790 mm.',
        opening(0), (-31, 19),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'One entrance with a clear sidelight and two stone returns. Ten parts. Extend a wall behind each pier. The pivot is on the ground at the joint between the two stair modules. Floor at 790 mm.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', opening(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', opening(2)),
        ])
