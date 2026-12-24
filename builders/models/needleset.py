from mesh import *
from build import part

def pinned(count=4):
    a=[part('velvet-pincushion')]
    # Outer face of each lobe is between 34 and 36 mm above the base.
    # The points are at 12-19 mm. Pearl centres clear the cloth.
    for phi,r,y,k,side in [(94,13.4,11.85,20.8,17.),(33,15.3,18.,13.2,-4.),(-31,12.92,13.85,26.,-13.),(-154,11.17,17.33,25.,22.)][:count]:
        spot=.001*(rot(phi)@(Z*r)+Y*y)
        head=rot(phi+side)@rot(k,X)@Y
        q=Rotation.align_vectors([-head],[X])[0].as_quat()
        a.append(dict(part('pearl-pin',*spot,state='point'),rotation=q.round(9).tolist()))
    return a
def make(add):
    add('pin-cushion','Four pearl pins','Tools',
        'pearls sewing pins needle tomato velvet pincushion pin tailoring mending embroidery stuffed',
        'Four separate dress pins share one steel and pearl mesh. Pull each one straight out along its local −X axis.',
        pinned(),(33,34))
