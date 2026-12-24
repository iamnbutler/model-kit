"""Finished window assembly on the module used by the plain bays."""
from layout import placed
from reveals import *
def finished(lev=0):
    state=[None,'room','distant'][lev]
    parts=placed('trained-window',0,.328,-.11,state='breeze-room' if lev else None) if lev<2 else [part('oak-casement',0,.328,-.11,state='distant')]
    return [part('lime-casement',state=state),*parts]
def make(add):
    add('oak-window-bay', 'Oak window in lime', 'Architecture',
        'oak masonry lime casement vine window leaf wall workshop room modular low-poly',
        'A complete 2.928 m square bay, open on the left as seen from inside. A hooked cane hangs over the sill. Join to the solid lime wall at either jamb.',
        finished(0), (26, 10),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A complete 2.928 m square bay, open on the left as seen from inside. A hooked cane hangs over the sill. Join to the solid lime wall at either jamb.'),
            ('distant', 'Distant', 'A complete 2.928 m square bay, open on the left as seen from inside. The simplified oak frame and opening are retained. Join to the solid lime wall at either jamb.', finished(2)),
            ('breeze-room', 'Breeze, room', 'A complete 2.928 m square bay, open on the left as seen from inside. The leaves turn in a breeze. Join to the solid lime wall at either jamb.', finished(1)),
        ])
