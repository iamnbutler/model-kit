"""Complete arrangement using separately placeable unbranded furniture."""
from seatpad import ready,STATES
from build import part

def laid(level=0):
    return [*ready(level),part('bath-drape',state=STATES[level])]
def make(add):
    add('reading-chaise', 'Rest in the sun', 'Furniture',
        'chaise cane rattan reading daybed seat pillow cloth towel summer veranda low-poly',
        'Sloping cane daybed on six turned feet with a striped pad, washed cover and a quilted pillow. A blue bath sheet trails off the near arm. All five pieces can be removed or replaced.',
        laid(0), (34, 18),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Sloping cane daybed on six turned feet with a striped pad, washed cover and a quilted pillow. A blue bath sheet trails off the near arm. All five pieces can be removed or replaced.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', laid(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', laid(2)),
        ])
