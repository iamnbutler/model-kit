"""Street recipes. No brands or lettering, a shop can change its trade."""
from mesh import *
from colors import *
from build import part
from layout import placed
from fronts import lights_at,centre
from ridge import ridge,run
from trades import pin

def lower(side=True,front='shut',far=False):
    dist='distant' if far else None
    ps=[part('street-shell',state=dist if side else 'middle'),
        part('entry-bay',2,.24,-8.48,180,state=dist),
        part('scale-shopfront',centre,.24,0,state='distant' if far else None),
        part('foldback',2.18,.24,0,state='distant' if far else None if front=='shut' else front),part('high-step',2.117,0,0,state=dist)]
    if side:ps.extend([part('high-panes',-3.238,.24,-1.24,-90,state=dist),
                       part('entry-bay',-3.238,.24,-5.24,-90,state=dist)])
    return ps
def high(mood=('lamp','day','quiet'),style=None,far=False,sidewall=True):
    ps=[part('upper-storey',0,3.24,0,state='distant' if far else style)]
    for side in (-1,1):
        for j,x in enumerate([-1.931,0,1.931]):
            state=mood[j if side==1 else 2-j]
            if far:state='distant' if state=='lamp' else 'distant-day'
            ps.append(part('street-sash',x,3.836,0 if side==1 else -8.48,0 if side==1 else 180,state=None if state=='lamp' else state))
    if not sidewall:return ps
    for z,state in [(-1.44,'day'),(-4.12,'lamp'),(-6.1,'quiet')]:
        ps.append(part('street-sash',-3.238,3.836,z,-90,state=('distant' if state=='lamp' else 'distant-day') if far else (None if state=='lamp' else state)))
    return ps
def roofline(far=False):
    return [part('ridge-roof',0,6.24,0,state='distant' if far else None),
        part('paired-flue',2.575,6.24+ridge,-run,180,state='distant' if far else None)]
def mask(far=False,motion=False):
    return [part('piped-blind',centre,2.97,.091,state='distant' if far else None),
        part('curling-iron',-3.238,3.819,-.129,-90,state='distant' if far else None),
        part('jug-emblem',-3.238-pin[2],3.819+pin[1],-.129,-90,state='distant' if far else 'breeze' if motion else None)]
def wares():
    return [part('lit-stock',centre,1.097,-.759)]+[part('elder-ewer',x,1.097,-.252,yaw,[1.05,.98,1.15,1.09,1.01,.92,1.1,.97][i],state='distant')
             for i,(x,yaw) in enumerate(zip(lights_at(),[11,-18,13,4,-19,19,5,-14]))]
def make(add):
    add('corner-store', 'Corner shop on a passage', 'Buildings',
        'corner shop street pottery pitcher red awning door terrace potter shopfront store town animated low-poly distant lod',
        'A six by eight metre shop inside the walls. Two service doors, a folding street entrance and a side display looking up the passage. Use the front centre at street level.',
        lower(front='swing') + high() + roofline() + mask(motion=True) + wares(), (-27, 11),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A six by eight metre shop inside the walls. Two service doors, a folding street entrance and a side display looking up the passage. Use the front centre at street level.'),
            ('distant', 'Distant', 'Lightweight exterior at the same street pivot as the corner shop. The painted display and simple paper-thin trims use separate kit parts. Match either recipe by moving the front centre.', lower(far=True) + high(far=True) + roofline(True) + mask(far=True) + [part('lit-stock', centre, 1.097, -0.009, state='distant')]),
        ])
