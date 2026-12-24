"""Set the ferrules at nine different heights in the bramble pot.
Each tail rests on the heel of the pot. Let the two bodies determine
where the shafts come to rest, independently for each simplification."""
from brambles import BRUSH
from build import part
from mesh import *
from support import geometry
from sables import grip,spec
from fit import intersections
from itertools import combinations

BUNCH='bramble-brushes'
BASE=.0094
CUT=['','-room','-distant']
# The long edge of the group is on the left. Each row holds the
# pattern number, scale, bearing, radius at the foot and rake.
SEEDS=(
    (1,1.063,  3.,14.21, 5.1),
    (0,1.167, 38.,11.58, 7.3),
    (0,1.223, 71.,16.73, 9.5),
    (1,1.249,127.,14.66,-5.6),
    (0,1.448,154.,11.83, 7.7),
    (0,1.329,193.,17.81, 6.1),
    (0,1.042,224.,12.08, 9.2),
    (1,1.358,274.,15.42,-6.2),
    (0,1.209,314.,17.78, 6.5))

def contacts(x,y,e=.000000081):
    return np.concatenate([intersections(x,y,e),intersections(y,x,e)])
@lru_cache
def dip(l=0,check=False):
    state=(None,'room','distant')[l]
    pot=part(BRUSH,state=state)
    obj=geometry(pot)
    rim=obj[obj[:,:,1].max(1)>.079]
    entries=[pot]
    for j,(size,factor,a,r,delta) in enumerate(SEEDS):
        k='sable-mop'if size else 'sable-point'
        state=('table'if j not in [3,5]else None)if l==0 else 'table'if l==1 else 'distant'
        p=rot(a)@X*(r*.001)
        base=grip(size)+X*spec(size)[1]*.001
        raw=geometry(part(k,state=state))
        def tilt(t):
            M=rot(a+delta)@rot(90.-t,Z)*factor
            off=p-M@base
            low=np.min((raw@M.T)[:,:,1])
            off[1]=BASE-low+.00000023
            return part(k,*off,scale=factor,angles=(a+delta,.0,90.-t),state=state)
        def hit(t):return len(contacts(rim,geometry(tilt(t)),.000000043))>0
        lo,hi=.0,31.
        assert not hit(lo)and hit(hi)
        for i in range(22):
            mid=(hi+lo)*.5
            if hit(mid):hi=mid
            else:lo=mid
        # One micrometre off the inside of the rim is enough headroom
        # for quaternion packing and repeated transforms on the shelf.
        row=tilt(lo-.00054);q=geometry(row)
        assert hit(hi+.00056)
        assert not len(contacts(obj,q))
        assert abs(q[:,:,1].min()-BASE)<.00000038
        assert len(contacts(obj,q-.000002*Y))
        if check:print(l,j,round(lo,3),'deg',round(q[:,:,1].max()*1000.,1),'mm')
        entries.append(row)
    for (i,a),(j,b)in combinations(list(enumerate(entries)),2):
        h=contacts(geometry(a),geometry(b))
        if len(h):raise RuntimeError((i,j,len(h)))
    return entries
def make(add):
    add('bramble-brushes', 'Sables in bramble ware', 'Tools',
        'artist studio pottery ceramics vase flower pot paint brush jar watercolour sable point wash nib tool pen low-poly',
        'A fan of six points and three round brushes in a salt-glazed pot. The long handles lean against the inner neck.',
        dip(0), (-27.0, 12.0),
        summary='Ten independent pieces. Place the centre of the foot ring on a work surface. The wet end faces up.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A fan of six points and three round brushes in a salt-glazed pot. The long handles lean against the inner neck.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', dip(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', dip(2)),
        ])
