"""Two reusable bays on the 2.928 m lime-wall grid."""
from build import part
from clearspan import SLUG
from reveals import WELLS
SILL=WELLS['light'][1]
ALIGN=(0,SILL,-.110)
def bay(wall,leaf):
    return [part('lime-casement',state=wall),part(SLUG,*ALIGN,state=leaf)]
def make(add):
    tags='window room oak opening casement lime bay daylight plaster wall french'
    add('french-window-bay', 'Opening French casement in lime', 'Architecture',
        'window room oak opening casement lime bay daylight plaster wall french animated catch brass bolt low-poly distant street',
        'An outward-opening pair with the working catch and sliding bolts in a 2.928 m square bay. Align the floor with the pivot, handles to +Z. Keep a metre clear on the outside.',
        bay(None, 'swing'), (26.0, 10.0),
        summary='A complete open and close cycle lasting 8.92 seconds. Select room-swing on the window and room on the wall for a lighter version with the same timing.',
        creatorModel='6.3 Astra',
        states=[
            ('swing', 'Opening', 'An outward-opening pair with the working catch and sliding bolts in a 2.928 m square bay. Align the floor with the pivot, handles to +Z. Keep a metre clear on the outside.'),
            ('distant-open', 'Open, distant', 'Both leaves open. No post, with room for passing long objects through the window. Matches the width and sill height of the working French casement bay.', bay('distant', 'distant')),
        ])
