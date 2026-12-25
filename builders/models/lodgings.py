"""An end house facing a lane, and brick and stone neighbours. Clear party
walls. Every piece shares the 6.48 m street pitch and the 240 mm floor.
"""
from functools import partial
import stores
from build import part
from garret import high
from square import roofline as slate
from ridge import ridge,run

def sash(x,y,z,style='lamp',yaw=0,far=False):
    state=('distant' if style=='lamp' else 'distant-day') if far else (style if style!='lamp' else None)
    return part('street-sash',x,y,z,yaw,state=state)
def downstairs(style='lime',far=False,red=False,side=False,ring=True):
    d='distant' if far else None
    wall=('distant-brick' if far else 'brick') if style=='brick' else d
    shell='right' if side else 'brick' if style=='brick' else None if far else 'middle'
    door=('red-far' if far else 'red') if red else d
    ps=[part('far-parlour' if far else 'street-shell',state=shell),
        part('entry-bay',2,.24,-8.48,180,state=d),
        part('paired-walls',0,.24,0,state=wall),part('arched-door',0,.24,0,state=door),
        part('high-step',0,0,0,state=d)]
    if not far and ring:ps.append(part('door-ring',0,.24+1.406,-.038))
    if side:ps+=[part('high-panes',3.238,.24,-1.24,90,state=d if far else 'closed'),
                 part('entry-bay',3.238,.24,-5.24,90,state=d)]
    for j,s in enumerate([-1,1]):
        a,b=('day','lamp') if red else ('lamp','quiet')
        ps.append(sash(1.931*s,.72,0,[a,b][j],far=far))
    return ps

def flight(far=False):
    return downstairs('lime',far,False,True,False)+high(3.24,1,far,True,lights=(2,1,1,0,1,0))

def row(brick=False,far=False):
    def d(key=None):return 'distant' if far else key
    ps=downstairs('brick' if brick else 'lime',far,brick)
    ps.append(part('upper-storey',0,3.24,0,state='brick' if brick else d()))
    for j,x in enumerate([-1.931,0,1.931]):
        lights=['quiet','day','lamp'] if brick else ['day','lamp','lamp']
        ps.append(sash(x,3.837,0,lights[j],far=far))
        ps.append(sash(x,3.837,-8.48,lights[2-j],180,far))
    if not brick:
        for x in [-1.931,1.931]:
            ps.append(part('folding-shutters',x,.72,0,state=d()))
        ps.extend(slate(far))
    else:
        ps.append(part('folding-shutters',0,3.837,0,state='distant-blue' if far else 'blue'))
        ps.extend([part('ridge-roof',0,6.24,0,state='clay-far' if far else 'red'),
                    part('paired-flue',-2.419,6.24+ridge,-run,state=d())])
    return ps

def make(add):
    add('call-at-door', 'Calling at the blue door', 'Architecture',
        'fan knocker entry door hardware late brass bell animated lamp residence panels letter plate low-poly',
        'The brass drop taps the centre of its plate twice. Fit the foot between a pair of front room walls.',
        [part('arched-door'), part('door-ring', 0, 1.406, -0.038, state='rap')], (24, 11),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('morning-shutters', 'Opening the shutters', 'Architecture',
        'morning folding sash window home room town light geranium animated shutter low-poly',
        'Four articulated leaves close over the lit sash. Mount the back of the frame on the wall, using the base of the sill at window height.',
        [part('street-sash'), part('folding-shutters', state='fold')], (26, 13),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('passage-house', 'Red gable beside the lane', 'Buildings',
        'gable house tiled roof stone arch slate side lane half timber terrace cottage residential front door corner passage low-poly clay red long plot lod end street distance',
        'An end house on the right-hand return. A pair of workroom panes and a side door face the lane. The opposite side can touch a neighbour.',
        partial(stores.build, 'lb-passage-house', 'near'), (32, 11),
        summary='A projecting timber loft with leaded panes, a clay roof and two chimney pots. The service door and workroom face the lane.',
        creatorModel='6.3 Astra',
        base=('near', 'Near'),
        states=[
            ('distant', 'Distant', 'The red gabled house with side windows at a lighter weight. The pavement and roof pitch meet at the same marks.',
             partial(stores.build, 'lb-passage-house', 'distant')),
        ])
    add('green-shutters', 'Limewash and green shutters', 'Buildings',
        'town house terraced building limewash stone sash classical arch parlour street shutters dwelling home mid terrace low-poly blue residential facade lod distant',
        'A mid-terrace house with a blue door, lamp glow behind the sashes and green folding shutters. The 6.48 m street pitch keeps both party walls clear.',
        partial(stores.build, 'lb-green-shutters', 'near'), (-19, 14),
        summary='Green shutters and planted window boxes front a limewashed house. A lantern marks the yard entrance under the slate roof.',
        creatorModel='6.3 Astra',
        base=('near', 'Near'),
        states=[
            ('distant', 'Distant', 'Simplified exterior of the blue-doored terrace with green shutters. Drop onto the same plot.',
             partial(stores.build, 'lb-green-shutters', 'distant')),
        ])
    add('brick-lodging', 'Lodgings in red brick', 'Buildings',
        'terrace home house brick red door tiled roof residence building sash blue shutter street arch low-poly residential terraced exterior distant lod',
        'A narrow terrace in red brick and a blue folding shade. Its two neighbours can each meet it on the party wall.',
        partial(stores.build, 'lb-brick-lodging', 'near'), (20, 14),
        summary='A fanlight and red door under a cut stone arch. Running bond wraps both gable walls, with a log rack beside the yard door.',
        creatorModel='6.3 Astra',
        base=('near', 'Near'),
        states=[
            ('distant', 'Distant', 'The brick lodging at street distance. Keep the running bond on the long upper storey and the arch in the doorway.',
             partial(stores.build, 'lb-brick-lodging', 'distant')),
        ])
