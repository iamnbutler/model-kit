"""Single cut bloom. One recipe shares the top pivot, the other
rests on both the neck and the dark floor of a narrow blue vase."""
from support import first,geometry
from build import part
from mesh import rot,unit,X,Y,Z,O
from scipy.spatial.transform import Rotation
from fit import intersections
import numpy as np
from functools import lru_cache
STEMS=(None,'room','distant')
BUTTON=('crook','light','sweep')
def mount(slug,point,attitude,state=None):
    row=part(slug,*point,state=state)
    row['rotation']=Rotation.from_matrix(attitude).as_quat().round(9).tolist()
    return row
def bloom(l,mark=O,att=np.eye(3),angle=0.,twist=0.,short=False,axis=0.):
    stalk=mount('cut-stem',mark,att,(BUTTON if short else STEMS)[l])
    # The last green ring and the foot of the calyx have separate
    # faces. Seat the lowest point, including contact between edges.
    flower=mount('red-hibiscus',O,att@rot(axis)@rot(angle,X)@rot(twist),'distant' if l else None)
    v=(geometry(stalk)-mark)@att
    h=geometry(flower)@att
    gap=first(v,h)
    assert gap is not None
    flower['translation']=(mark+att@Y*(gap[0]+.000006)).round(7).tolist()
    return [stalk,flower]
def bouquet(l,tilt=8.2,yaw=-11.,spin=71.,open0=34.,twist=75.):
    urn=part('stem-vase')
    bowl=geometry(urn)
    att=rot(yaw)@rot(tilt,X)@rot(spin)
    pre=geometry(mount('cut-stem',O,att,STEMS[l]))
    floor=np.max(bowl[bowl[:,:,1].max(axis=1)<.145,:,1])
    assert abs(floor-.139)<.000001
    high=floor-pre[:,:,1].min()+.000006
    side=unit(rot(yaw)@Z)
    initial=att@np.array([-.0074,.132,.0029])
    initial[1]=high
    neck=bowl[(bowl[:,:,1].max(axis=1)>.171)]
    def clashes(p):return bool(len(intersections(neck,pre+p,.00000064)) or len(intersections(pre+p,neck,.00000064)))
    # Select the first inner contact as the stalk leans out over the lip.
    start,stop=-.006,.021
    while clashes(initial+start*side)and start<.012:start+=.00075
    assert not clashes(initial+start*side)
    assert clashes(initial+stop*side)
    for _ in range(20):
        b=.5*(start+stop)
        if clashes(initial+b*side):stop=b
        else:start=b
    at=initial+(start-.000018)*side
    return [urn,*bloom(l,at,att,open0,twist,axis=-spin)]
def make(add):
    add('flower-in-blue', 'One flower in blue', 'Containers',
        'still life pottery bud vase blue bottle stem glazed hibiscus red flower gift cut flowers low-poly',
        'A single red flower bows over a lip of blue glaze. The angled cut sits inside the foot of the neck. Place the foot of the vase on a level surface.',
        bouquet(0), (23.0, 16.0),
        summary='Three separate objects. Align both versions at the base of the vase.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A single red flower bows over a lip of blue glaze. The angled cut sits inside the foot of the neck. Place the foot of the vase on a level surface.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', bouquet(2)),
        ])
    add('flower-to-wear', 'A flower to wear', 'Nature',
        'buttonhole flower hibiscus red pin bloom stem bouquet cut flowers pocket lapel low-poly',
        'A hibiscus with a fresh cut and a short hook of green stem. Place at the base of the calyx, with the bloom tilted towards +Z.',
        bloom(0, angle=25.0, twist=28.0, short=True), (34.0, 9.0),
        summary='Attach at the calyx. The short cut curves down behind the bloom.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A hibiscus with a fresh cut and a short hook of green stem. Place at the base of the calyx, with the bloom tilted towards +Z.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', bloom(2, angle=25.0, twist=28.0, short=True)),
        ])
