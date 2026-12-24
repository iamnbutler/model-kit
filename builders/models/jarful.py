"""Leaning brushes in a jar. Solve for the maximum outward inclination
at which the shaft can bear on the lip and the tail is flat on the base.
Heights in metres, +X along a brush from grip to point.
"""
from build import part
from mesh import *
from support import surface,geometry,first
from fit import collide
from sables import grip,spec
RIM=.0085
SEAT=.0236729
BUNCH=[
   # mop, scale, azimuth of end, radius mm, turn away from the radius
   (1,1.008,  4,17.17,-13.),
   (0,1.082, 39,10.98,16.),
   (0,1.239, 78,15.2,2.4),
   (1,.929,122,13.17,-8.3),
   (0,1.15,163,16.41,13.95),
   (0,1.042,211,10.6,-18.),
   (0,.991,247,17.42,-3.9),
   (1,1.051,291,15.23,11.),
   (0,1.012,328,12.32,-15.2)]
def pitch(yaw=0,x=0,y=0,z=0,scale=1,n=3,state=None):
    return [part('barley-bowl',x,y+scale*i*SEAT,z,yaw+90*(i%3),scale,state=state) for i in range(n)]
@lru_cache
def spread(far=False,diagnose=False):
    from fit import intersections
    state='table' if far else None
    pot=part('ash-brush-pot',state=state)
    a=geometry(pot)
    rim=a[a[:,:,1].max(1)>.055]
    out=[pot]
    for j,(mop,scale,phi,r,bias) in enumerate(BUNCH):
        slug='sable-mop' if mop else 'sable-point'
        brush='distant' if far else ('table' if j not in (1,5) else None)
        point=rot(phi)@X*(.001*r)
        base=grip(mop)+X*spec(mop)[1]*.001
        bb=geometry(part(slug,state=brush))
        def stand(deg):
            euler=(phi+bias,0,90.-deg)
            m=rot(euler[0])@rot(euler[2],Z)*scale
            offset=point-m@base
            v=bb@m.T+offset
            offset[1]+=RIM-v[:,:,1].min()+.00000024
            return part(slug,*offset,scale=scale,angles=euler,state=brush)
        def contact(deg):
            b=geometry(stand(deg))
            return (len(intersections(b,rim,1e-8))+len(intersections(rim,b,1e-8)))>0
        left,right=0.,29.8
        assert not contact(left) and contact(right)
        for _ in range(22):
            c=(left+right)*.5
            if contact(c):right=c
            else:left=c
        row=stand(left-.000463)
        if diagnose:print(j,round(left,5))
        v=geometry(row)
        assert contact(left+.000382)
        assert abs(v[:,:,1].min()-RIM)<5e-7
        for i,other in enumerate(out):
            hits=collide(v,geometry(other))
            assert not len(hits),(j,i,len(hits),hits[:3])
        out.append(row)
    return out
def make(add):
    add('brush-cluster', 'Jar of sables', 'Tools',
        'round point studio artist paintings brushes paintbrush watercolour storage pottery jar ceramic bunch low-poly',
        'Nine brushes leaning out over a pale ash-glaze pot. Each brush is removable. The origin is the centre of the foot.',
        spread(bool(0)), (21, 23),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Nine brushes leaning out over a pale ash-glaze pot. Each brush is removable. The origin is the centre of the foot.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', spread(bool(1))),
        ])
    add('nesting-bowls', 'Stack of barley bowls', 'Kitchen',
        'clay pot bowls cereal serve dinner pottery stack round low-poly',
        'A set of four with the facets aligned and the rims seated against the next bowl.',
        pitch(yaw=12, n=4, state='table'), (21, 26),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
