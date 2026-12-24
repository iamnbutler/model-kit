"""Fitted arcade. Three wall bays across. Repeat as many roof lights
as needed. Positive Z from the first rib. The last fanlight turns
inwards. Use for long corridors or a single bay against a wall.
"""
from lanternarc import *
import palmrib,rooflight,lunette
SLUGS=['winter-arcade','winter-arcade:room','winter-arcade:distant']
RIB=palmrib.NAME
ROOF=rooflight.NAME
END=lunette.NAME
def unit(module,l,z,rotation=.0):
    return part(module[3:],.0,.0,cm(z),rotation,state=TRACES[l])
def line(l,qty=4,open_ends=False,ties=True):
    result=[unit(RIB,l,k*BAY)for k in range(qty+1)]
    result+=[unit(ROOF,l,(j+.5)*BAY)for j in range(qty)]
    if not open_ends:
        result+=[unit(END,l,-HALF),unit(END,l,BAY*qty+HALF,180.)]
    if ties:
        import rodtie
        result+=[unit(rodtie.NAME,l,k*BAY)for k in range(1,qty)]
    return result
def make(add):
    add('winter-arcade', 'Winter arcade', 'Architecture',
        'architecture glass roof winter garden atrium iron glasshouse light vaulted arcade gallery hall rib low-poly',
        'Glass and iron over a clear span of 8.784 m by 5.856 m. Seat on walls 244 mm thick. Align the origin with the inner face of the first end wall and run the ridge along positive Z.',
        line(0), (21.0, 18.0),
        summary='A four-bay glass roof with two fanlights, five ribs and three ties. Remove an end and add more bays in steps of 1.464 m.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Glass and iron over a clear span of 8.784 m by 5.856 m. Seat on walls 244 mm thick. Align the origin with the inner face of the first end wall and run the ridge along positive Z.'),
            ('room', 'Room', 'The same glazing bars and structural grid with simpler profiles and scrolls.', line(1)),
            ('distant', 'Distant', 'Opaque panels and the fan pattern for views over the roof or from across the street.', line(2)),
        ])
