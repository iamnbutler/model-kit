"""Two plates on the table with the next three stacked between them.
Keep each cup concentric with the foot underneath. No baked table."""
from build import part
from flaxforms import JUG,CUP,DISH,BASIN
from mesh import V
NAME='blue-flax-table'
SEAT=.01023
def setting(l=0):
    state=[None,'room','distant'][l]
    def add(k,x,z,a,y=0.):
        return part(k,x,y,z,a,state=state)
    out=[add(JUG,-.022,-.085,6.)]
    for s in (-1.,1.):
        x=s*.186
        out+=[add(BASIN,s*.162,-.086,17.5*s),
              add(DISH,x,.083,-17.*s),
              add(CUP,x,.083,-5.2+19.22*s,SEAT)]
    for j,angle in enumerate([-23.5,51.,11.8]):
        out.append(add(DISH,.0,.094,angle,round(SEAT*j,6)))
    return out
def make(add):
    add('blue-flax-table', 'Blue flax tableware', 'Kitchen',
        'ceramic pottery earthenware pitcher jug cups bowls plates stack dishes service blue white flowers cobalt glaze near low-poly room distant',
        'One pouring jug, two bowls, two cups set on dishes and three more dishes in a stack. Place the origin on a clear table or shelf.',
        setting(0), (19, 28),
        summary='Ten placements from four models. Plate spacing is 10.23 mm at every distance. The four pieces share one transfer.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'One pouring jug, two bowls, two cups set on dishes and three more dishes in a stack. Place the origin on a clear table or shelf.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', setting(1)),
            ('distant', 'Distant', 'Ten placements from four models. Plate spacing is 10.23 mm at every distance. The distant setting uses vertex colour alone.', setting(2)),
        ])
