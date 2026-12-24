"""The paintbox is dimensioned to contain the intact brushes, with a
baize-covered floor beneath both. Put the thicker heads at opposite ends.
"""
from penbox import REST
from build import part

def tools(packed=True):
    out=[part('sable-mop',.052,REST,-.031,0,state='table'),
         part('sable-mop',-.041,REST,-.0206,180,.89,state='table'),
         part('sable-point',.033,REST,-.0092,0,state='table'),
         part('sable-point',.053,REST,.0091,0,.89,state='table'),
         part('blacklead',-.055,REST,.0316,180,state='slate'),
         part('blacklead',.049,REST,.021,0)]
    return out if packed else out[1:]
def box(state='uncovered',packed=True):
    return [part('brush-box',state=state),*tools(packed)]
def make(add):
    add('six-in-box', 'Brushes and pencils', 'Tools',
        'brush pencil paintbox drawing paint storage supplies wood cedar sable round miniature pigment low-poly sliding movement lid',
        'Two washes and two points, plus a pair of pencils. The cover can be added over the full set for carrying.',
        box(), (26, 51),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('uncovered', 'Uncovered', 'Two washes and two points, plus a pair of pencils. The cover can be added over the full set for carrying.'),
            ('slide', 'Sliding lid', 'A lid sliding in its rebates over four brushes and two pencils. Fitted inside the rails.', box('slide')),
        ])
