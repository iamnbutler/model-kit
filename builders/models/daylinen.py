"""Oatmeal linen, washed down to a soft ivory. Its stitched hem is free.
The throw and its supporting cane daybed use the same floor origin.
"""
from facing import *
from hem import drape
from settlebed import parts,BED
from build import part
from throw import cache
def throw(level=0):
    if not cache('fourth-2').exists():
        from throw import bake as relax
        relax('fourth')
    a,faces,bad=drape(level)
    assert all(len(b)==0 for b in bad)
    # Let the low points of the rolled hem lie on the actual boards.
    y=a.p[:,1]
    y[:]=np.maximum(y-.00354*(1.-ramp(y,.004,.041)),0.)
    n=len(a.p)
    uv=a.ref[:,[0,2]]
    tone='ead9bd'
    if level==2:
        return finish(Mesh(both=True,rough=.861),a,faces,uv,np.tile(rgb(tone),(n,1)),.331)
    sheet=Layout(uv,pitch=.00278)
    wash=rumple(sheet.x,sheet.y,.732)
    pigment=rgb(tone)*(wash*sheet.seam(a.border,.0192))[:,:,None]
    image,scale=bake(level,sheet,pigment,22)
    m=Fabric(image,sheet.pitch,level,rough=.85,ao=.055)
    c=np.tile(rgb('ffffff'),(n,1))
    return finish(m,a,faces,sheet.uv*scale,c,.545 if not level else .487)
def linenparts(level=0):
    return [*parts(level),part('linen-slip',state=[None,'room','distant'][level])]
def make(add):
    add('linen-slip','Linen cover for a chaise','Textiles','chaise throw cloth sheet washable linen seat draped daybed hem curtain',
        'A throw gathered over the side of the padded chaise. Lower the pivot to the same floor origin. Notches leave both elbow rests exposed.',
        throw,(46,23),states=[
            ('room','Room','The same notches, stitching and outer creases on a smaller mesh.',lambda:throw(1)),
            ('distant','Distant','Unprinted cover reduced to the folds that shape the outline.',lambda:throw(2))],
        summary='A flat cut settled with offline stretch, shear, bending and contact constraints. The hem, yarn and folds share a single draw.')
    add('linen-chaise', 'Chaise in linen', 'Furniture',
        'wicker cane chaise daybed seat sheet throw linen covers sun room recliner low-poly',
        'Rolled-armed cane daybed, striped pad and washed linen cover. All three pieces are independently removable and share a floor pivot.',
        linenparts(0), (39, 21),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Rolled-armed cane daybed, striped pad and washed linen cover. All three pieces are independently removable and share a floor pivot.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', linenparts(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', linenparts(2)),
        ])
