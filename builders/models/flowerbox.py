"""Individual placable objects. Each planting has two model references.
Use the same root height for pots in a border, a street or a close view.
"""
from doorclay import EARTH
from build import part
def geranium(level=0,move=False,yaw=0.):
    plant=['breeze' if move else None,'room','light','distant'][level]
    pot=[None,'room','room','distant'][level]
    return [part('doorstep-urn',state=pot),part('scarlet-geranium',0,EARTH,0,yaw,state=plant)]
def make(add):
    add('potted-geranium', 'Geranium in terracotta', 'Nature',
        'geranium red flower scarlet pot clay front outdoor summer garden patio doorway porch pelargonium low-poly distant animation breeze',
        'A flowering geranium with eight heads in a round clay planter. Place the centre of the foot on the ground.',
        geranium(0, False), (18, 11),
        summary='The same 257 mm soil seat and bottom pivot at every distance. Change the angle for a different arrangement of the flowers.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A flowering geranium with eight heads in a round clay planter. Place the centre of the foot on the ground.'),
            ('room', 'Room', 'A lighter plant and pot for the other end of a room or a row of matching pots.', geranium(2, False)),
            ('distant', 'Distant', 'A whole flowering pot in two small draws. For borders and distant windows.', geranium(3, False)),
            ('breeze', 'Breeze', 'Leaves and petals tremble independently, with the base of the plant fixed to the soil.', geranium(0, True)),
        ])
