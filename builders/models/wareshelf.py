"""A narrow row of fireclay samples. The two bowls at the bottom
are nested by their common pitch. Every other entry can be picked up."""
from slimpress import SHELVES
from jarful import pitch
from build import part
def arrangement(lev=0):
    store='distant' if lev else 'table'
    distant='distant'
    p=[part('sample-shelves',state='room'if lev else None)]
    p.extend(pitch(-5.,-.014,SHELVES[0],.136,1.24,2,distant))
    for name,i,x,z,turn,scale in [
        ('sienna-jar',1,.002,.143,-24.,1.264),
        ('trumpet-jar',2,-.004,.151,31.,1.068),
        ('buff-jar',3,-.012,.144,-58.,1.386),
        ('onion-bottle',4,-.053,.114,43.,.915),
        ('turned-crock',4,.069,.198,-19.,.882)]:
        p.append(part(name,x,SHELVES[i],z,turn,scale,state=distant if i==4 else store))
    return p
def make(add):
    add('jar-shelves', 'A column of pots', 'Furniture',
        'shelf rack shop wall storage pottery clay workshop pot stoneware pitcher bowl crock low-poly',
        'Two small pieces on the crown, three thrown jars for comparison and a pair of nested bowls below. Place the rear centre against the wall at floor height.',
        arrangement(0), (17.0, 10.5),
        summary='Seven pickable pieces on a 34 cm rack. Both arrangements share placement and scale.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Two small pieces on the crown, three thrown jars for comparison and a pair of nested bowls below. Place the rear centre against the wall at floor height.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', arrangement(1)),
        ])
