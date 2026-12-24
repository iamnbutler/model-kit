"""Pottery shop display built up in removable groups. A stock step
on one side and a narrow tray on the other. All heights from the shop
floor. Coordinates within the rack from the middle of the back."""
import pinrack
from quillstand import *
from unglazed import FORMS
from saltglaze import KILN
CLARET,PALE,PEAR,TUB=FORMS
ASH,FLARE,BIG,HONEY=KILN
KEY='pantry-display'
def groups(l=0):
    shelf=0
    bed=0.
    def piece(item,x,z,w=1.,yaw=0.,h=0,n=1,full=False):
        # Reserve the hero meshes for the counter, the lip of the stock
        # step and the foreground brushes. Use room stock below eye level.
        d=0 if (l==0 and full)else 1 if l==0 and shelf<4 else 2
        if shelf>2 and not full:d=2
        if l==1 and (full or shelf<=1 and item in (MIX,POT,COWL,BALM,PANTRY)):d=1
        if item=='brushes':g=fan(1 if not l else 2)
        elif item=='closed':g=seal(d)
        elif item==STACK and n>1:g=lay(d,n)
        elif item=='step':g=[part('ware-step',state=pinrack.STATES[l])]
        else:g=[part(item.key,state=STATES[d])]
        return list(cluster(g,x*.001,pinrack.LEVELS[shelf]+(bed+h)*.001+.000001,z*.001,yaw,w))
    def ledge(x,z,span,depth,thick):
        return [part('rubbed-ledge',x*.001,pinrack.LEVELS[shelf]+.000001,z*.001,
                scale=[span/840.,thick/32.,depth/349.],state='distant'if l else None)]
    yield -1,[part('pin-rack',state=pinrack.STATES[l])]
    # Bottom. Wide steps let the smaller pans behind the lip show.
    yield shelf,piece('step',-441,78)
    bed=96.001
    yield shelf,piece(MIX,-609,227,1.242,41)
    yield shelf,piece(STACK,-303,372,1.347,-4,full=True)
    yield shelf,piece(POT,-148,191,.949,157)
    yield shelf,piece(WARM,-672,423,.942,37)
    yield shelf,piece(TUB,-414,181,.969,-93)
    yield shelf,ledge(431,98,799,429,29.1)
    bed=29.101
    yield shelf,piece(PANTRY,224,311,1.087,-33,full=True)
    yield shelf,piece(WATER,465,432,1.124,24)
    yield shelf,piece(BALM,661,306,.951,-9)
    yield shelf,piece(PEAR,469,192,.777,-12)
    # Main display. The lip moulding clears hands reaching for the brushes.
    shelf=1
    bed=0
    yield shelf,piece(COWL,-739,326,1.03,-23,full=True)
    yield shelf,piece(WARM,-782,534,1.058,57,full=True)
    yield shelf,piece(BALM,-17,191,.988,7,full=True)
    yield shelf,ledge(-194,308,742,165,21.)
    bed=21.001
    yield shelf,piece(MIX,-457,367,.994,78)
    yield shelf,piece('brushes',-159,413,1.042,-41)
    yield shelf,piece(WATER,55,428,1.069,52,full=True)
    bed=0
    yield shelf,piece(STACK,-420,551,1.059,-61,full=True)
    yield shelf,piece('closed',293,423,.948,19,full=True)
    yield shelf,piece(STACK,593,547,.938,-3,full=True)
    yield shelf,piece('closed',583,306,.888,108)
    yield shelf,piece(TUB,781,408,1.039,25)
    yield shelf,piece(PANTRY,307,170,.797,11)
    yield shelf,piece(PEAR,746,154,1.18,-82)
    yield shelf,piece(PALE,-382,156,1.196,-31)
    # Above eye height. Leave room around the necks of the large pots.
    shelf=2
    yield shelf,piece(POT,-745,338,1.311,7)
    yield shelf,piece(QUILL,-473,399,.887,-33)
    yield shelf,piece(BALM,-368,177,.845,72)
    yield shelf,piece(STACK,-204,408,.973,18)
    yield shelf,piece(PANTRY,2,192,.974,39)
    yield shelf,piece(WARM,26,412,.977,-46)
    yield shelf,piece(WATER,178,361,.949,14)
    yield shelf,piece(POT,383,348,1.008,59)
    yield shelf,piece(BIG,669,206,.906,-4)
    yield shelf,piece(STACK,678,425,.871,31,n=3)
    # Quiet silhouettes against the darker head boards.
    shelf=3
    yield shelf,piece(PANTRY,-682,198,1.127,39)
    yield shelf,piece(WATER,-519,381,1.313,76)
    yield shelf,piece('closed',-304,255,1.098,-78)
    yield shelf,piece(TUB,-47,218,1.34,-18)
    yield shelf,piece(PEAR,179,175,1.317,-33)
    yield shelf,piece(COWL,471,198,1.116,10)
    yield shelf,piece(MIX,758,279,1.056,38)
    yield shelf,piece(STACK,61,392,.961,0,n=3)
    shelf=4
    yield shelf,piece(PEAR,-745,156,1.211,7)
    yield shelf,piece(PALE,-536,194,.953,41)
    yield shelf,piece(BALM,-231,226,1.011,-26)
    yield shelf,piece(WARM,-464,358,1.112,68)
    yield shelf,piece('closed',184,209,1.119,-52)
    yield shelf,piece(ASH,16,367,1.313,62)
    yield shelf,piece(PANTRY,666,286,.898,-96)
    shelf=5
    yield shelf,piece(BALM,-606,241,1.131,23)
    yield shelf,piece(COWL,-174,234,1.082,-33)
    yield shelf,piece(MIX,272,192,1.417,6)
    yield shelf,piece(PEAR,691,245,1.25,-11)
def everything(l=0):return [q for s,g in groups(l)for q in g]
def make(add):
    add('pantry-display', 'A shop full of stoneware', 'Furniture',
        'shelves workshop shop storage containers craft dresser iron pantry pottery ceramic brush caddy kitchen low-poly',
        'Six tiers with brewing pots, a narrow brush tray, covered caddies and several stacks of bowls. Pick up any of the lids or tools. The origin is at floor height at the centre of the back.',
        everything(0), (14, 12),
        summary='A working dresser. Repeated pieces share the same resources. The jars, step, tray and tools remain separate objects.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'Six tiers with brewing pots, a narrow brush tray, covered caddies and several stacks of bowls. Pick up any of the lids or tools. The origin is at floor height at the centre of the back.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', everything(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', everything(2)),
        ])
