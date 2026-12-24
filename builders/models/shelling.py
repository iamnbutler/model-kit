"""Place the loose seeds in the actual exported trough. Keep the
seam visible and the broad face of the pea towards the stem end."""
from gardenpea import *
from support import *
from layout import cluster,placed
def open_pod(level=0,count=7):
    state='split' if not level else 'empty'
    qs=[part('pea-pod',state=state)]
    base=geometry(qs[0])
    turn,shift=table(level,True,True)
    for i,(pos,size) in enumerate(SEEDS[:count]):
        site=turn@(centre(pos)*.001)+shift
        extra=[.33,-.51,-.04,.12,.211,-.28,.45][i]
        x=site[0];z=site[2]+.001*extra
        tilt=[-31.,8.,11.,-7.,4.,33.,-11.][i]
        qs.append(seat(base,'garden-pea',x,z,scale=size,
           angles=([41.,13.,-78.,56.,-11.,0.,-43.][i],tilt,[11.,4.,16.,21.,3.,-11.,-6.][i]),
           state=('late' if not i%5 else 'bulk') if level else None))
    return qs
def make(add):
    add('seven-peas','Seven peas in a pod','Food',
        'vegetables fresh green pod spring harvest kitchen summer shell pea',
        'Seven removable peas in one split pod. Each seed rests on the curved inner surface. All seven use one mesh.',
        open_pod(),(23,48))
    add('half-shelled','Half-shelled pods','Food',
        'vegetables fresh spring peas half open pod loose green harvest garden',
        'Three on the string and four loose, with two unopened pods.',
        [*open_pod(1,3),part('pea-pod',-.004,0.,-.029,-6.,state='table'),
         part('pea-pod',.007,0.,-.052,2.,.916,state='table'),
         *[part('garden-pea',x,0.,z,yaw,s,state='bulk') for x,z,yaw,s in [
            (.039,.033,41,.81),(.028,.04,90,.93),(.014,.039,62,1.),(.026,.051,67,.89)]]],
        (23,44))
