"""Loose footwear, worn in a pair or strewn on the boards."""
from build import part
def pair(slug='walking-pump',space=.079,turn=6.,step=-.022,level=0):
    return [part(slug,space,0,-step,turn,state=[None,'left-room','left-far'][level]),
            part(slug,-space,0,step,-turn*1.31,state=['right','right-room','right-far'][level])]
def make(add):
    add('oxblood-pair','Pair of oxblood pumps','Objects',
        'left right leather footwear shoes pumps oxblood brown sewing stitched cap toe low heel dressing',
        'A right and a left walking shoe, side by side with one a little ahead of the other. Origin on the floor between the ankles.',
        pair(),(26,24))
