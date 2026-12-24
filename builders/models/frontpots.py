"""The shelf insert keeps the same foot positions and lip heights
as the full independent group, from its intended viewing angle.
"""
from cards import Cards
from raw_ware import *

def pots():
    card=Cards(2,2,cell=(64,76),pad=6)
    for form in FORMS:
        card.record(form.key,form.build(),(-form.r*.001,0.,form.r*.001,form.h*.001))
    m=card.mesh(.805)
    for i,j,f,p,yaw,size in poses():
        card.put(m,f.key,p-V(0,TIERS[0],.183),size)
    return m

def make(add):
    add('clay-cutouts','Earthenware shelf insert','Objects','pottery shop shelf card cutout impostor jars silhouette clay storage distant crock vase',
        'Distant front view of twenty-four clay bodies at five levels. Use within 25° of the front. Bottom shelf centred at zero, next tier 246 mm up.',pots,(6,2),
        summary='Four colour and normal samples projected from the original pots. One masked draw. The clay stock room arrangement supports side views.')
    add('clay-stock-window','Dry pots through a shop window','Furniture','pottery shop press shelves cabinet earthenware clay shop window distant display',
        'A distant cupboard for views along the aisle or across a street. Use at 192 pixels tall or smaller, within 25 degrees of the front. Same footprint as the full display.',list(stock_rows('front')),(11,9))
