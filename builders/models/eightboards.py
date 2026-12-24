"""A potter's shop stand. The clay bodies make a warm counterpoint
to the colder blue glaze. Coordinates sit on the upper bearing faces.
All vessels are independent. Most of the stock is the same four pots."""
from tallpins import STAND,LEVELS
from brambles import GINGER as J,BOTTLE as B,BRUSH as P,SHAPES
from build import part
LOADED='glaze-stand'
A='onion-bottle'
S='sienna-jar'
F='buff-jar'
E='turned-crock'
L='flax-jug'
U='flax-cup'
D='flax-bowl'
C='barley-bowl'
# k, x, distance forward from the back, turn and size
SLOTS=(
    [(F,-.095,.144, 26.,1.124),(S,.089,.163,-71.,.951)],
    [(C,-.121,.172,-11.,.929),(B,.024,.106,48.,.91),(P,.112,.203,64.,.911)],
    [(S,-.122,.115,-42.,.778),(A,-.003,.102,93.,.827),(J,.12,.189,16.,.921),(U,-.054,.224,-37.,.895)],
    [(J,-.108,.151,14.,1.004),(A,.031,.123,137.,.819),(P,.119,.206,-96.,.868)],
    [(S,-.136,.147,-36.,.746),(B,-.016,.096,-128.,.954),(J,.107,.193,-11.,1.048),(U,-.04,.224,-21.,.77)],
    [(P,-.129,.193,56.,.984),(L,-.031,.108,157.,.982),(J,.107,.145,129.,1.018),(A,-.007,.232,47.,.721)],
    [(F,-.119,.124,29.,.784),(B,-.017,.212,-90.,.981),(S,.112,.14,-42.,.878)],
    [(A,-.12,.136,-91.,.972),(J,.032,.163,-8.,.996),(U,.156,.221,24.,.94)])
def rack(l=0):
    state=(None,'room','distant')[l]
    clay=('table','distant','distant')[l]
    out=[part(STAND,state=state)]
    for j,rows in enumerate(SLOTS):
        for k,x,z,t,s in rows:
            out.append(part(k,x,LEVELS[j],z,t,s,state=state if k in SHAPES or k.startswith('flax-')else clay))
    return out
def make(add):
    add('glaze-stand', 'Eight shelves of glaze', 'Furniture',
        'pottery stoneware oak display kitchen shop market jar bottle cobalt flowers blackberry crock blue china herb collection low-poly',
        'Open shop stand with unfinished pots among the blue ware. Every vessel lifts off. Align the rear centre with the wall at floor height.',
        rack(0), (-17.0, 9.0),
        summary='Eight boards on a pair of carved uprights. The three arrangements agree on the shelf and jar placements.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Open shop stand with unfinished pots among the blue ware. Every vessel lifts off. Align the rear centre with the wall at floor height.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', rack(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', rack(2)),
        ])
