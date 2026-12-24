"""A split at the ready. Individual positive placements throughout."""
from build import part
import billet,woodround,billhead,hearthgrain
from mesh import V,Rotation,X,Y,Z
import numpy as np
SLUGS=['under-the-hatchet','under-the-hatchet:room','under-the-hatchet:distant']
BIT=V(woodround.U,woodround.H-woodround.DEPTH+.007,.0)*.001
def chip(i,l,tip,yaw,stand=False):
    q=billet.wedge(i)*.001
    w=hearthgrain.SECTIONS[i][2]*.0005
    angles=(yaw,-90. if stand else .0,.0)
    rot=Rotation.from_euler('YXZ',angles,degrees=True)
    pin=V(*q,-w)if stand else V(q[0],0.,.0)
    pos=tip-rot.apply(pin)
    return part('split-ash',*pos.round(8),angles=angles,state=billet.state(i,l)if i or l else None)
def layout(l=0):
    state=[None,'room','distant'][l]
    return [part('ash-chopping-round',state=state),part('ash-hand-axe',*BIT,state=state),
          chip(1,l,V(-.037,.57001,.018),-34.,True),
          chip(0,l,V(-.034,.0,.441),65.),
          chip(2,l,V(-.374,.0,.216),-14.8)]
def make(add):
    add('under-the-hatchet', 'Under the hatchet', 'Equipment',
        'outdoor kindling yard firewood stove ash tool cut wood timber block axe split low-poly',
        'The ash block stands at the centre. Two splits lie beside it. A third stands on its cut end. The axe rests in a notch to the right, with the handle out along positive X.',
        layout(0), (27.0, 27.0),
        summary='Four working faces of ash and one old hand axe. Each is a separate placement.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'The ash block stands at the centre. Two splits lie beside it. A third stands on its cut end. The axe rests in a notch to the right, with the handle out along positive X.'),
            ('room', 'Room', 'A smaller set for the far side of the garden. Keep the same origin.', layout(1)),
            ('distant', 'Distant', 'Five placements in vertex colour for a view from the street.', layout(2)),
        ])
