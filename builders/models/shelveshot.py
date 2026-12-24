"""Furniture is independent of the opening leaf and the flue."""
from build import part

def room(l):return ['near','room','distant'][l] if l else None
def stack(l=0,count=3,z=.121,x=0.,y=.564):
    p=[]
    for j in range(count):
        for a in (-1,1):
            for b in (-1,1):p.append(part('propping-tube',x+a*.284,y+.247*j,z+b*.321,11*a+32*b,state=room(l)))
        p.append(part('clay-batt',x,y+.247*j+.224,z,state=room(l)))
    return p
def flue(l=0,y=2.928):
    return [part('iron-collar',0.,2.112,-.374,state='distant' if l else None),
            part('height-pipe',0.,2.124,-.374,scale=[1.,(y-2.124)/1.033,1.],state=room(l))]
def hatch(l=0,mode='open'):
    return part('firemouth',state=(('room' if l else None) if mode=='shut' else ('room-' if l else '')+mode))
def boxes(l=0,x=0.,y=0.,z=0.,n=2,top=True):
    p=[part('saggar',x,y+j*.152,z,j*37,state=room(l)) for j in range(n)]
    if top:p+=[part('saggar-cover',x,y+n*.152,z,state=room(l))]
    return p
def fill(l=0):
    row=[]
    for j in range(4):
        y=.564+j*.247
        if j==0:
            for x in [-.149,.149]:
                for z in [-.025,.269]:row.extend(boxes(l,x,y,z,1))
        elif j in [1,2]:
            for k in range(3):
                for i in range(3):
                    key=(['onion-bottle','buff-jar','sienna-jar','turned-crock'])[(i*(j+1)+k+j)%4]
                    row.append(part(key,(i-1)*.196,y,.121+(k-1)*.222,k*57+i*24,state='distant' if l else 'table'))
        else:
            for k in range(2):
                for i in range(3):row.append(part('turned-crock',(i-1)*.221,y,.121+(k-.5)*.32,k*51+i*26,state='distant' if l else 'table'))
    return row
def load(l=0,mode='open',contents=True):
    return [hatch(l,mode),*stack(l),*(fill(l) if contents else [])]
def make(add):
    add('saggar-stack', 'Covered saggars', 'Containers',
        'kiln ceramics workshop saggars boxes lids stack low-poly',
        'Three round saggars in a column, with a loose cover.',
        boxes(n=3), (-33, 29),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('kiln-tiers', 'Three kiln shelves', 'Tools',
        'kiln workshop furniture shelf batt ceramic props rack pottery low-poly',
        'Three separate fireclay shelves and twelve hollow props. Sit them on the chamber floor.',
        stack(y=0, z=0), (33, 23),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('kiln-load', 'A full kiln', 'Architecture',
        'pottery firing ceramics saggars crock bottle chamber load shelving kiln low-poly workshop hinge latch opening swing ceramic unloading moving',
        'A cold kiln opened for unloading. Four covered boxes beneath rows of earthenware.',
        load(0), (16, 13),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('open', 'Open', 'A cold kiln opened for unloading. Four covered boxes beneath rows of earthenware.'),
            ('room', 'Open, room', 'Lighter parts at the same placements, for the far side of a room.', load(1)),
            ('turn', 'Unlatching', 'The thumb catch releases, then the door swings clear of the stacked shelves. One cycle every 5.375 seconds.', load(0, 'turn')),
            ('turn-room', 'Unlatching, room', 'The thumb catch releases, then the door swings clear of the stacked shelves. One cycle every 5.375 seconds.', load(1, 'turn')),
        ])
    add('stack-pipe', 'Kiln with ceiling pipe', 'Architecture',
        'kiln flue pipe low workshop ceiling chimney decorated studio porcelain low-poly',
        'A closed casting under a 2.928 m ceiling, with a separate seating collar and a length of flanged pipe.',
        [hatch(0, 'shut'), *flue(0)], (26, 14),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A closed casting under a 2.928 m ceiling, with a separate seating collar and a length of flanged pipe.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', [hatch(1, 'shut'), *flue(1)]),
        ])
