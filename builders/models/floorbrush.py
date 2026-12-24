"""A loose set, and a pan with small pieces on its inner face.
All placements are checked against their actual Model Kit states."""
from support import *
from scipy.spatial import ConvexHull
from shapely.geometry import MultiPoint,Point
from layout import cluster

def state(l):return [None,'room','distant'][l]
def shape(key,l,x=0,y=0,z=0,a=0,scale=1.):return part(key,x,y,z,a,scale,state=state(l))
def contents(l=0):
    return [shape(k,l,x,.00218,z,a,s) for k,x,z,a,s in [
        ('foot-ribbon',.039,-.144,26,.68),('short-trims',.009,-.114,-81,.82),
        ('buff-curl',-.051,-.127,137,1.),('buff-curl',.056,-.094,32,.84),
        ('foot-ribbon',-.027,-.104,-74,.628)]]
def flecks(l=0):
    return [shape(k,l,x,0.,z,a,s) for k,x,z,a,s in [
        ('buff-curl',-.023,.019,62,.77),('foot-ribbon',.012,-.019,121,.913),
        ('short-trims',.041,.014,-21,.747),('buff-curl',.068,-.027,174,.681),
        ('foot-ribbon',-.077,.014,211,.94),('short-trims',-.04,-.026,42,.877)]]
def down(l,x,z,a):
    # Locate three points of support around the centre of a hand broom
    # lying broad side down. Weight is concentrated in the bound throat.
    key=shape('rush-whisk',l)
    p=geometry(key).reshape(-1,3)
    target=Y*.155
    options=[]
    for nx,ny,nz,d in ConvexHull(p).equations:
        n=unit(V(nx,ny,nz))
        if nz>-.92:continue
        B=unit(np.cross(X,-n))
        R=rot(a)@np.stack([np.cross(-n,B),-n,B])
        w=(p-target)@R.T
        y=w[:,1].min()
        land=w[w[:,1]<y+.0000013]
        f=MultiPoint(land[:,[0,2]]).convex_hull
        if f.contains(Point(0.,0.)):options.append((f.boundary.distance(Point(0,0)),R))
    margin,r=max(options,key=lambda opt:opt[0])
    print('Broom support margin',round(1000*margin,3),'mm')
    assert margin>.0003
    return dict(key,translation=[x,round(float(-(p@r.T)[:,1].min()),8),z],
          rotation=Rotation.from_matrix(r).as_quat().round(9).tolist())
def setdown(l=0):
    return [shape('broad-pan',l,-.107,0.,.15,9),down(l,.142,.109,-4.),
          *cluster(contents(l),-.107,0.,.15,9),
          *cluster(flecks(1 if l else 0),-.026,0.,.235,15.)]
def make(add):
    add('clay-spill', 'Parings under the wheel', 'Tools',
        'potter clay sweep trimmings curl shavings workshop scatter floor low-poly',
        'Loose ribbons of two clay bodies. Scatter around a wheel or a modelling bench.',
        flecks(), (-18, 42),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('swept-up', 'Trimmings in a dustpan', 'Tools',
        'potter clay dustpan green sweep enamel shavings workshop floor brush low-poly',
        'Loops and chips of different clays in a shallow metal pan.',
        [shape('broad-pan', 0), *contents()], (-37, 34),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('whisk-set', 'Broom and pan', 'Tools',
        'broom whisk dustpan cleaning set rush clay trimming enamel brush workshop floor low-poly',
        'A rush hand broom resting on its side beside a pan of clay shavings. Six loose pieces left on the floor.',
        setdown(0), (18, 42),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A rush hand broom resting on its side beside a pan of clay shavings. Six loose pieces left on the floor.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', setdown(1)),
        ])
