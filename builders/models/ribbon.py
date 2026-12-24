"""Keep the two skins of a thin apple paring on matching diagonals."""
from mesh import *
from pippin import peel as raw_paring

def peel():
    old=raw_paring()
    m=Mesh(ao=old.ao,rough=old.rough)
    for i,(pts,c,uv,norm,n,group) in enumerate(old.faces):
        if i>=len(old.faces)-2:
            m.face(pts,c)
            continue
        # The inner and outer sections wind in opposite directions. On a
        # twisted ribbon identical triangle order cuts through the far side.
        a=1 if i%4 in [2,3] else 0
        for tri in ([0,1,2],[2,3,0]):
            f=(np.array(tri)+a)%4
            m.face(pts[f],c[f],smooth=group)
    return m

def make(add):
    add('apple-curl','Long apple paring','Food','peel apple fruit spiral paring curl skin kitchen scraps',
        'One continuous strip with a green outside and a pale cut side. Put the pivot on the table under a 15 cm saucer.',
        peel,(71,24))
