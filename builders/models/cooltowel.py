"""The same block-printed bath sheet, hand-gathered over the near arm.
All positions are baked from a single rectangular cut. No chair geometry,
outside assets or lights live in this cloth."""
from frill import *
from poolside import takein
SHEET='gathered-sprigs'
DRESSED='flower-deck-set'
DESIGN=2
def bake(case=DESIGN):
    key='twist%02d'%case
    if entry(key).exists():return key
    if case==1:
        src='spray04'
        plan=Gather(x=-.103,half=.118,turn=.139,draw=.208,extra=.019,ahead=.009)
        args={}
    elif case==2:
        src='spray06'
        plan=Gather(x=-.171,half=.112,turn=.136,draw=.21,extra=.022,ahead=.0)
        args=dict(dx=-.063,dz=-.316,oblique=-.073,side=.084,hand=.234,lock=.351)
    else:raise ValueError(case)
    if not entry(src+'-3').exists():run(src,plan,release=False,pile=False)
    takein(key,src+'-3',**args)
    return key
def towel(l=0):return woven(l,bake())
def full(l=0):return [*deck(l),part(SHEET,state=LEVEL[l])]
def make(add):
    add(SHEET,'Gathered sprigged towel','Textiles',
          'towel bath blue sprig floral gathered chair steamer cloth cotton terry drape',
          'An indigo bath sheet gathered in one hand over a low cane arm. The full rectangular cut of flowered cotton pools on the floor. Shares the floor pivot of the steamer chair.',
          towel,(23.,19.),base=('near','Loop pile'),states=[
             ('room','Room','Lighter folds over the sprung rail.',lambda:towel(1)),
             ('distant','Distant','Same cloth in silhouette.',lambda:towel(2))],
          summary='One printed sheet, settled over the assembled chair. Two UV scales separate individual threads from the double hem and floral printing.')
    add('flower-deck-set', 'Steamer with a blue towel', 'Furniture',
        'deck chair steamer chaise wicker cane towel summer pillow cream recliner low seat low-poly',
        'A curved cane steamer chair dressed with a honey-coloured cushion, washed linen, a loose quilted pillow and an indigo bath sheet. All five pieces can be removed or replaced.',
        full(0), (34.0, 18.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A curved cane steamer chair dressed with a honey-coloured cushion, washed linen, a loose quilted pillow and an indigo bath sheet. All five pieces can be removed or replaced.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', full(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', full(2)),
        ])
