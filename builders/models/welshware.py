"""Lean the china, with full three-point contact against back, toe and
support. The angle comes from each set of actual vertices, including
the texture-free distant state, and works for oblong dishes too.
"""
from welsh import HIGH,BOARD,COOK
from support import *
from layout import placed,cluster
from scipy.optimize import brentq
from functools import lru_cache
@lru_cache(None)
def lean(slug,state=None,level=0):
    t=surface(slug+(':'+state if state else ''))
    a=t.reshape(-1,3)
    b=np.roll(t,1,axis=1).reshape(-1,3)
    # For a strip 11 mm wide and 8 mm high, the critical point is at
    # the front edge or at the end of its little chamfer. Include edge
    # crossings so no triangle can bridge over the upper corner.
    def fit(tilt):
        r=rot(tilt,X)
        p=a@r.T;q=b@r.T
        y=-p[:,1].min();z=.024-p[:,2].min()
        e=np.array([0.,y,z])
        p+=e;q+=e
        bevel=.00162 if not level else 0.
        hi=.008-bevel
        def distance(p):
            low=p[p[:,1]<=.008000001]
            return np.max(low[:,2]-np.maximum(low[:,1]-hi,0.))
        bound=distance(p)
        for h in [.008,hi]:
            keep=(p[:,1]<h)&(q[:,1]>=h)
            if not keep.any():continue
            u=p[keep];v=q[keep]
            ratio=(h-u[:,1])/(v[:,1]-u[:,1])
            bound=max(bound,distance(u+(v-u)*ratio[:,None]))
        return bound-.10749,y,z
    a0=brentq(lambda v:fit(v)[0],39.,89.75)
    err,y,z=fit(a0)
    return a0,y,z
def plate(slug,x,y,level=0):
    state='distant' if level==2 else 'table' if slug in ('inn-plate','eglantine-dish') else None
    angle,v,z=lean(slug,state,level)
    return part(slug,x,y+v+.000006,z+.000004,angles=(0,angle,0),state=state)
def above(level=0):
    far='distant' if level==2 else None
    body='distant' if level==2 else 'table'
    a,b,c=HIGH
    # Two blooms facing out against the green boards.
    pieces=[plate('eglantine-dish',x,b,level) for x in [-.481,.479]]
    pieces+=[plate('rim-plate',x,b,level) for x in [-.234,.015,.245]]
    pieces+=[plate('flower-saucer',x,a,level) for x in [-.578,-.403,.421,.597]]
    pieces+=[part('moss-milk-jug',-.033,a,.182,19,state=far)]
    for k,x in enumerate([-.601,-.429,.289,.452,.604]):
        pieces.append(part('plain-mug',x,a,.191,[-22,12,15,-17,31][k],state=far))
    pieces+=[part('sprig-cream',-.349,b,.194,-17,state=far),part('sprig-cream',.321,b,.194,22,state=far)]
    return pieces
def larder(level=0):
    state='distant' if level==2 else 'table'
    far='distant' if level==2 else None
    a=[part('onion-bottle',-.515,BOARD,.193,10,state=state),
       part('turned-crock',-.306,BOARD,.334,-20,state=state),
       part('honey-jug',-.118,BOARD,.186,-34,state=far),
       part('barley-bowl',.462,BOARD,.293,12,state=state)]
    return a
def full(level=0):
    far='distant' if level==2 else None
    row=[part('potboard',state=[None,'room','distant'][level]),*above(level),*larder(level)]
    if level!=2:
        row+=[*placed('inn-stack',-.434,COOK,.324),part('plain-mug',.309,COOK,.302,5),part('moss-milk-jug',.48,COOK,.32,-7)]
    return row
def make(add):
    add('china-on-green', 'China on green boards', 'Furniture',
        'china plates kitchen display shelf rack storage mugs dresser pantry furniture room low-poly distant',
        'The two rose dishes lean alongside three blue-rimmed plates. Stone jars below. A spare length of counter in the middle.',
        full(0), (11, 12),
        summary='Each plate placed from its actual rim, rear support and strip contacts. Repeated pottery shares meshes.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'The two rose dishes lean alongside three blue-rimmed plates. Stone jars below. A spare length of counter in the middle.'),
            ('distant', 'Distant', 'A lighter group for a kitchen seen from outside. The lower and upper shelves share the dimensions of the full dresser.', full(2)),
        ])
