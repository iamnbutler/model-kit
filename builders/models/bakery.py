"""A corner bakehouse on the same plot as a stone shop."""
from functools import partial
import stores
from garret import high
from build import part

def front(far=False,day=False,move=True):
    dist='distant' if far else None
    return [part('bun-window',1.82*s,0,0,state=('distant-day' if far else 'day') if day else dist) for s in (-1,1)]+[
            part('sunburst-door',state='swing' if move and not far else dist)]

def shop(far=False):
    d='distant' if far else None
    return [part('street-shell',state=d),part('entry-bay',2,.24,-8.48,180,state=d),
        part('bread-hatch',-3.238,.24,-1.24,-90,state=d),
        part('entry-bay',-3.238,.24,-5.24,-90,state=d),
        part('high-step',0,0,0,state=d)]+[
        dict(p,translation=[p.get('translation',[0])[0],.24,0]) for p in front(far)]+high(3.24,-1,far,False,lights=(1,1,2,0,1,1))

def make(add):
    add('pastry-front', 'Pastry shop frontage', 'Architecture',
        'shop bakery shopfront windows projecting entrance bay cream gateau bun display trade bread shopkeeper service low-poly',
        'Twin bay windows and an inward-opening door. Set on the threshold in a 5.84 m aperture.',
        front(), (22, 12),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('bakery', 'Bakery with a side hatch', 'Buildings',
        'shop bakery bread street square service alley hatch building shopfront buns baker timber framing roof terrace town food animated door low-poly gable windows corner facade distance lod',
        'A narrow corner plot. Loaves in the front windows, a shutter serving the lane, and two rooms under the roof. Pivot at the foot of the street wall, clear party wall on the right.',
        partial(stores.build, 'lb-bakery', 'near'), (-29, 12),
        summary='The street door opens inward. Two canted bays display the loaves and a striped shutter shades the serving counter on the lane.',
        creatorModel='6.3 Astra',
        base=('near', 'Near'),
        states=[
            ('distant', 'Distant', 'Keep the canted windows, open counter and warm rooms in a lighter street exterior. Match to the full bakery at the street centre of the plot.',
             partial(stores.build, 'lb-bakery', 'distant')),
        ])
