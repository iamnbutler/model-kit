"""An oak arbour fits directly onto the middle stone of a standard
shop doorway. Both pots can move without touching the sockets."""
from walkshade import green
from entrysteps import landing,ENTRY
from flowerbox import geranium
from stepsquare import RISE
from layout import cluster
PORCH='pottery-porch'
def portico(l=0):
    wall=landing(l,'turn' if l==0 else 'open')
    plants=list(cluster(green(l),ENTRY,2*RISE,.73))
    for side,z,yaw,gauge,turn in [(-.672,1.167,167.,.87,17.5),(.722,1.152,-12.,1.,43.)]:
        flowers=geranium([0,1,2][l],l==0,turn)
        plants.extend(cluster(flowers,ENTRY+side,RISE,z,yaw,gauge))
    return wall+plants
def make(add):
    add('pottery-porch', 'The pottery porch', 'Architecture',
        'shop step arbour trellis summer porch opening door grape vine iron terracotta geranium oak timber street animated low-poly shade distant',
        'A shaded shop entrance with a scarlet geranium on either side of the steps. Centre on the pavement against the street wall, +Z towards the street. The latch turns, the door swings in and the grape leaves move.',
        portico(0), (-27.0, 10.0),
        summary='Fits the 2.928 m square shop fronts. The oak arch bolts to the middle step. Both pots sit on the first tread. Leave 237 mm free past the corner for the steps.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A shaded shop entrance with a scarlet geranium on either side of the steps. Centre on the pavement against the street wall, +Z towards the street. The latch turns, the door swings in and the grape leaves move.'),
            ('room', 'Room', 'A shaded shop entrance with a scarlet geranium on either side of the steps. Centre on the pavement against the street wall, +Z towards the street. The open door stays clear of the stirring leaves.', portico(1)),
            ('distant', 'Distant', 'A shaded shop entrance with a scarlet geranium on either side of the steps. Centre on the pavement against the street wall, +Z towards the street. A light version for a long row, with the door open.', portico(2)),
        ])
