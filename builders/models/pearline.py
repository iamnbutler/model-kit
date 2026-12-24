"""Bare four-tier tree with a wire frame and a bed of loam.

A section of the bed can sit flush against the outside of a
garden wall. Keep the mounting points and placement frame fixed
from the closest scene to the street. Use simple local heights for
snapping the parts back together after a change of winter planting.
"""
from build import part
from pearframe import WIRE
from brickbed import SOIL
FRAME=-.085
ROOT=.017
SLUGS=['an-espalier','an-espalier:room','an-espalier:distant']
def layout(l=0):
    e=[None,'room','distant'][l]
    return [part('brick-raised-bed',state=e),
        part('orchard-wires',.0,SOIL,FRAME,state=e),
        part('trained-pear',.0,SOIL,ROOT,state=e)]
def make(add):
    add('an-espalier', 'Winter espalier', 'Garden',
        'garden winter orchard brick loam raised trellis wire tree pear bare espalier wall bed low-poly',
        'A leafless pear in a narrow brick bed with oak posts and four courses of wire. Place the origin on the ground. The tree faces +Z, on the far side of the wires from the wall.',
        layout(0), (19.0, 14.0),
        summary='The plant and support stand on the surface of the bed. Set the origin at least 208 mm away from the wall.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A leafless pear in a narrow brick bed with oak posts and four courses of wire. Place the origin on the ground. The tree faces +Z, on the far side of the wires from the wall.'),
            ('room', 'Room', 'Every arm is still attached to the tree and the support lines keep their height.', layout(1)),
            ('distant', 'Distant', 'A winter silhouette with no textures. Use for the next garden over, across the street or behind a railing.', layout(2)),
        ])
