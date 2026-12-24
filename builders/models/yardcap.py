"""Gable connections, all bays face +Z. Keep gutters on the same axes."""
from build import part
from redcourse import *
from pantiles import G

def longroof(l=0,sound=True,plain=False):
    s=[None,'room','distant'][l]
    return [part('red-bay' if plain else 'chimney-bay',-BAY,state=s),
          part('red-bay',state=s),part('red-bay' if sound else 'slipped-bay',BAY,state=s),
          part('red-verge',BAY*1.5,state=s),part('red-verge',-BAY*1.5,yaw=180,state=s),
          *([] if plain else [part('spark-cowl',*(G-BAY*X),state=s)])]
def make(add):
    add('kiln-roof', 'Pantile workshop roof', 'Architecture',
        'roof clay pottery tile kiln stack bell chimney long workshop gutter shed terracotta low-poly',
        'Three bays over an 8.784 m by 2.928 m interior. Set the pivot on the wall head. Separate two-way verge with open gutters.',
        longroof(0), (17, 23),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Three bays over an 8.784 m by 2.928 m interior. Set the pivot on the wall head. Separate two-way verge with open gutters.'),
            ('room', 'Street', 'Lighter parts at the same placements, for the far side of a room.', longroof(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', longroof(2)),
        ])
    add('long-shed', 'Three-bay tiled roof', 'Architecture',
        'roof shed pantiles ridge modular stable market low-poly',
        'Use above a long shed or workshop. The three spans share a single mesh and repeat at 2.928 m intervals.',
        longroof(1, plain=True), (-26, 26),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
