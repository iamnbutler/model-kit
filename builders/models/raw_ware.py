"""Indexed sets for the stoneware shelves. Use independent meshes in the
working room, a registered row of cutouts behind shop glass at distance.
"""
from unglazed import *
from press import TIERS
from build import part
import random
ROWS=[
    [(0,.991),(1,.946),(2,.893),(2,.951),(3,1.14)],
    [(1,.987),(1,.919),(3,1.09),(0,1.06),(1,.874)],
    [(0,1.062),(0,1.02),(1,1.053),(3,1.19)],
    [(2,.932),(2,.923),(0,.847),(3,1.04),(3,.944)],
    [(1,.931),(0,1.098),(0,.907),(2,.948),(1,1.029)]]
def poses():
    q=random.Random(620)
    for i,row in enumerate(ROWS):
        y=TIERS[i]
        for j,(k,size) in enumerate(row):
            x=(j-(len(row)-1)*.5)*(.213 if len(row)==5 else .251)+q.uniform(-.0082,.0082)
            if j==0:x=-.413 if i!=2 else -.404
            z=q.uniform(.145,.227)+(0 if i else .044)
            yield i,j,FORMS[k],V(x,y,z),q.uniform(-86,86),size

def stock_rows(mode='table'):
    yield part('pot-press',state='distant' if mode in ['distant','front'] else None)
    if mode=='front':
        yield part('clay-cutouts',0,TIERS[0],.183)
        return
    for i,j,form,p,yaw,size in poses():
        state=mode if mode!='mixed' else ('table' if i in (0,1,2) else 'distant')
        yield part(form.key,*p,yaw,size,state=state)
def make(add):
    tags='earthenware vase pottery workshop jar storage cupboard press interior display shelves shop studio ceramic'
    add('clay-stock', 'Dry pots on shelves', 'Furniture',
        'earthenware vase pottery workshop jar storage cupboard press interior display shelves shop studio ceramic low-poly distant',
        'Twenty-four unglazed vessels on the counter and four upper levels. All are individually removable. Centre of the back at floor level.',
        list(stock_rows('mixed')), (21, 13),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Twenty-four unglazed vessels on the counter and four upper levels. All are individually removable. Centre of the back at floor level.'),
            ('room', 'Room', 'Lightweight cupboard and eight-sided bodies. All vessels retain their shelf positions.', list(stock_rows('distant'))),
        ])
