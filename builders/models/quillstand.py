"""A brush stand, two covered pantry pieces and the settings of a
supper stack. Brush tips and the lid can be picked up individually."""
from shino import *
from sables import grip,spec
from build import part
from support import geometry,first
from layout import cluster
from fit import intersections
SUFFIX=('','-room','-far')
HEIGHT=(' at hand',' on a shelf',' at a distance')
STATES=(None,'table','distant')
# Brush kind, scale, azimuth, talon radius from centre, twist.
BUNDLE=[
    (1,1.188, -8,27.64,-12.8),
    (0,1.216, 20,25.93,12.6),
    (0,1.347, 47,20.20,-17.8),
    (1,1.234, 77,28.84,8.67),
    (0,1.112,113,19.52,6.94),
    (0,1.372,140,26.74,-7.32),
    (1,1.161,171,17.25,9.71),
    (0,1.181,191,31.91,1.97),
    (0,1.269,221,21.29,-16.88),
    (0,1.419,249,27.24,3.81),
    (1,1.135,287,25.19,-9.76),
    (0,1.318,319,19.82,-7.21)]
def hit(a,b,tol=1.6e-7):
    ab=np.stack([a.min((0,1)),a.max((0,1))])
    bb=np.stack([b.min((0,1)),b.max((0,1))])
    if np.any((ab[1]<bb[0])|(bb[1]<ab[0])):return False
    def limit(f,q):
        return f[((f.min(1)<=q[1]+tol)&(f.max(1)>=q[0]-tol)).all(1)]
    p,q=limit(a,bb),limit(b,ab)
    if not(len(p)and len(q)):return False
    return len(intersections(p,q,tol))+len(intersections(q,p,tol))>0
@lru_cache
def fan(l=0):
    # Find bearing contacts against exported polygons. Each handle
    # reaches the flat floor. Each shaft leans against the rolled lip.
    vessel=part(QUILL.key,state=STATES[l])
    t=geometry(vessel)
    mouth=t[t[:,:,1].max(1)>.093]
    out=[vessel]
    placed=[t]
    for j,(mop,w,phi,r,twist) in enumerate(BUNDLE):
        brush='sable-'+('mop' if mop else 'point')
        tail=grip(mop)+spec(mop)[1]*X*.001
        toe=rot(phi)@X*(.001*r)
        state=STATES[min(l+int(j not in [0,3,8]),2)]
        v=geometry(part(brush,state=state))
        def stand(angle):
            angles=(phi+twist,0,90.-angle)
            m=rot(phi+twist)@rot(90.-angle,Z)*w
            start=toe-m@tail
            g=v@m.T+start
            start[1]+=FLOOR*.001-g[:,:,1].min()+.0000007
            return part(brush,*start,scale=w,angles=angles,state=state)
        def inside(angle):
            return not hit(geometry(stand(angle)),mouth,5.e-8)
        lo,hi=0.,20.4
        assert inside(lo)and not inside(hi),(l,j)
        for i in range(19):
            mid=(lo+hi)*.5
            if inside(mid):lo=mid
            else:hi=mid
        p=stand(lo-.00059)
        a=geometry(p)
        assert not inside(lo+.00073)
        assert 0<a[:,:,1].min()-FLOOR*.001<.00000104
        for m,g in enumerate(placed):
            assert not hit(a,g,1.1e-7),(l,j,m)
        placed.append(a);out.append(p)
    return out
def seal(l=0):
    return [part(POT.key,state=STATES[l]),part(COVER.key,y=(LIP-STEP+.0007)*.001,state=STATES[l])]
def lay(l=0,count=4):
    return [part(STACK.key,y=i*(RISE+.001)*.001,yaw=(i%4)*90,state=STATES[l]) for i in range(count)]
ORDER=('sable-stand','closed-pickle-caddy','supper-stack')
def make(add):
    add('sable-stand', 'Twelve brushes', 'Tools',
        'quill mop sables holder pot artist brushes stand paint studio pottery glazed ceramic grey set low-poly',
        'Four mops and eight fine brushes. Each one leans against the rim and reaches the flat base in the pot. Place at the centre of the lowest foot.',
        fan(0), (21, 24),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Four mops and eight fine brushes. Each one leans against the rim and reaches the flat base in the pot. Place at the centre of the lowest foot.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', fan(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', fan(2)),
        ])
    add('closed-pickle-caddy', 'Covered pickle caddy', 'Containers',
        'jar covered storage grey pantry dish lid iron pottery glazed ceramic set low-poly',
        'The return beneath the lift-off lid fits the 98 mm opening of the caddy. Place at the centre of the lowest foot.',
        seal(0), (21, 24),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'The return beneath the lift-off lid fits the 98 mm opening of the caddy. Place at the centre of the lowest foot.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', seal(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', seal(2)),
        ])
    add('supper-stack', 'Bowls for four', 'Kitchen',
        'bowls soup supper stack nest serving home pottery glazed ceramic grey set low-poly',
        'Rubbed black edges show between the rims of these four stacked bowls. The feet sit 21.3 mm apart. Place at the centre of the lowest foot.',
        lay(0), (21, 24),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Rubbed black edges show between the rims of these four stacked bowls. The feet sit 21.3 mm apart. Place at the centre of the lowest foot.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', lay(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', lay(2)),
        ])
