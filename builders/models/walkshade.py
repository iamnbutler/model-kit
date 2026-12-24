"""Garden arch and cane. +Z faces the street, either side accepts
an existing pair of hooks. All stem placements are from the wood."""
from walkarch import *
from ribbonvine import VINE
from espalier import trained,SHIFT,DEPTH
from layout import cluster
CANE=2.173
HINGE='vine-shade'
def green(l=0,air=True):
    top=part(NAME,state=(None,'room','distant')[l])
    lev=min(l,1)
    air=air if l!=2 else False
    rows=trained(lev,air)[1:]
    if l==2:
        rows[-1]['state']='light'
        for q,dy in zip(rows,[.0036627,.0017207]):
            x,y,z=q['translation']
            q['translation']=[x,round(y-dy,7),z]
    vine=[top,*cluster(rows,.0,CANE-SHIFT[1],DEPTH-BEAM,180.)]

    # Both side shoots begin on an actual node of the crosswise cane.
    state=(('breeze','rustle','light')if air else (None,'room','light'))[l]
    vine+=[part(VINE,-.518,CANE+.013,-.1995,180.,state=state),
           part(VINE,.646,CANE+.022,-.1525,scale=.574,angles=(192.,-5.,3.),state=state)]
    return vine
def make(add):
    add('vine-shade', 'Garden arch in leaf', 'Architecture',
        'timber trellis pergola steps entry gate garden wood oak climbing grapevine wall shade breeze low-poly rustle distant',
        'A grape cane rests in two iron hooks inside the lintel. Two unequal shoots hang down the posts. Place on a single tread. The leafy face looks towards −Z.',
        green(0), (153.0, 11.0),
        summary='Four different objects. The arch, two hook lengths, a cane and two instances of one trailing grape shoot. The foliage moves in the same breeze.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A grape cane rests in two iron hooks inside the lintel. Two unequal shoots hang down the posts. Place on a single tread. The leafy face looks towards −Z.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', green(1)),
            ('distant', 'Distant', 'Four different objects. The arch, two hook lengths, a cane and two instances of one trailing grape shoot. The finest wire and the leaf movement are omitted.', green(2)),
        ])
