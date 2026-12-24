"""One 2.928 m street module. Floor at Y = 0.474 m, street on +Z."""
from workshopdoor import *
from stepsquare import HEIGHT as STREET
ENTRY=-.685
LIGHT=.834
FRONT=-.125
def landing(lev=0,door='turn'):
    state=[None,'room','distant'][lev]
    return [part('limestone-steps',ENTRY),part('limestone-base'),part('lime-entrance',0,STREET,0,state=state),
            part('clear-light',LIGHT,STREET+.674,FRONT,state=state),
            part('shop-fanlight',ENTRY,STREET,FRONT,state=door)] if not lev else [
            part('limestone-steps',ENTRY,state=state),part('limestone-base',state=state),
            part('lime-entrance',0,STREET,0,state=state),part('clear-light',LIGHT,STREET+.674,FRONT,state=state),
            part('shop-fanlight',ENTRY,STREET,FRONT,state=state+('-open' if door=='open' else ''))]
def make(add):
    add('step-inside', 'Shop entrance with three steps', 'Architecture',
        'step sun street shop entrance opening door limestone wall lime pottery crafts doorway square oak window low-poly animation distant',
        'Street face of a limewashed shop with a clear sign window. The inside floor is 474 mm above pavement. Centre in the wall plane at pavement level. Keep 237 mm free beyond the left corner for the steps.',
        landing(0, 'open'), (-24, 17),
        summary='An inward-opening oak door over a limestone landing. The clear light and entrance fit the two openings in the same bay.',
        creatorModel='6.3 Astra',
        states=[
            ('open', 'Door open', 'Street face of a limewashed shop with a clear sign window. The inside floor is 474 mm above pavement. Centre in the wall plane at pavement level. Keep 237 mm free beyond the left corner for the steps.'),
            ('turn', 'Opening', 'Opening the shop.', landing(0, 'turn')),
            ('room', 'Door shut', 'Lighter parts at the same placements, for the far side of a room.', landing(1, 'shut')),
            ('distant', 'Door shut, distant', 'Distant parts at the same placements, for views across a street.', landing(2, 'shut')),
        ])
