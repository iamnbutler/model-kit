"""Street kit on an eight-riser grid. The newly laid paving
comes right up to the retaining face and butts against an end
flag at each grade. Embankments are open on the buried side."""
from build import part
from crossfall import SPAN,RUN,FALL
from gardenstone import CROWN
from oolite import DEPTH
PIER=.366
RAIL=.244
HIGH=1.164
SET=(PIER-RAIL)/2
STATE=(None,'room','distant')
def stone(k,l,*p,**kw):
    return part(k,*p,state=STATE[l],**kw)
def pier(l,x,y,z):
    return stone('garden-pier',l,x,y,z,scale=(PIER/DEPTH,HIGH/CROWN,PIER/DEPTH))
def coping(l,x,y,z,yaw=0.,width=RUN):
    return stone('hill-guard',l,x,y,z,yaw,scale=(width/RUN,1.,1.))
def wall(l,x,y,z,yaw=0.,width=RUN,height=FALL):
    return stone('terrace-face',l,x,y,z,yaw,scale=(width/RUN,height/FALL,1.))
def lane(l=0,n=2):
    # Draw the inside of the cut down to the toe of each flight.
    # The slot itself is clear. No arbitrary proxy for the tread.
    assert n>=1
    p=[stone('rill-end',l),stone('rill-end',l,0.,-n*FALL,-n*RUN,180.)]
    for i in range(n):p.append(stone('lane-flight',l,.0,-i*FALL,-i*RUN))
    for sign in (-1.,1.):
        toe=SPAN*sign
        a=-sign*90.
        mid=toe+sign*PIER*.5
        for j in range(n):
            for i in range(j+1):
                p.append(wall(l,toe,-i*FALL,-(j+.5)*RUN,a))
        # Stop the high end exactly at the break of grade. No
        # exposed gap between the raised gutter and the first stone.
        extent=(RUN*n-PIER)/n
        for j in range(n):p.append(coping(l,toe,.0,-(j+.5)*extent,a,extent))
        p.extend([pier(l,mid,.0,PIER*.5),pier(l,mid,.0,-n*RUN+PIER*.5)])
    return p
def make(add):
    add('hill-walk', 'Sixteen steps down', 'Architecture',
        'hillside hill passage embankment stepped lane staircase street stairs stone limestone gully rain drain retaining wall paving low-poly',
        'From the high break of grade walk towards −Z for 5.856 m, dropping 2.528 m. End stones project 244 mm into each pavement. Fit between banks 1.952 m apart. Bring the high ground to the toes of the parapets.',
        lane(0), (155.0, 31.0),
        summary='Two interlocking runs of eight. Insert the open-backed retaining walls into the ground, with the capped piers at the corners of the cut.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'From the high break of grade walk towards −Z for 5.856 m, dropping 2.528 m. End stones project 244 mm into each pavement. Fit between banks 1.952 m apart. Bring the high ground to the toes of the parapets.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', lane(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', lane(2)),
        ])
