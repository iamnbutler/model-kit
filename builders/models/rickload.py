"""An editable rick with interchangeable wedge sections. Only
three GLB references carry the load, regardless of the number of
splits. The clear span is common to every version of the stand.
"""
from build import part
from billet import state,NAME as LOG
from loghouse import NAME as STAND,STATES,BED
SLUGS=['ash-under-cover','ash-under-cover:room','ash-under-cover:distant']
OUTLINE='banked-ash'
def fixed():
    from loadsplits import SEATS
    return SEATS
def splits(level=0,bed=BED,rows=None):
    q=fixed()if rows is None else rows
    return [part(LOG[3:],x*.001,(y+bed)*.001,z*.001,angles=(0,0,a),state=(state(i,level) if i or level else None))
            for i,x,y,z,a in q]
def load(level=0,rows=None):
    items=[part(STAND[3:],state=(STATES[level]if level else None))]
    if level<2:items+=splits(level,rows=rows)
    else:items.append(part(OUTLINE,.0,.001*BED,.0))
    return items
def make(add):
    add('ash-under-cover', 'Ash under cover', 'Garden',
        'winter logs rack stacked firewood woodpile cabin fuel stack garden zinc wood low-poly',
        '41 split logs under a raked zinc cap. The three cuts are independently placed. The origin sits under the centre of the rack, with the open side facing +Z.',
        load(0), (31.0, 17.0),
        summary='An open front and sides for seasoned wood. Individual pieces can be lifted out from the top. Stand and three cuts share four meshes.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', '41 split logs under a raked zinc cap. The three cuts are independently placed. The origin sits under the centre of the rack, with the open side facing +Z.'),
            ('room', 'Room', 'A lighter version with every piece kept in place. Each cut has its own bark and end grain.', load(1)),
            ('distant', 'Distant', 'The loaded wood rack at street distance. A single low relief takes the place of individual logs. The open side faces +Z.', load(2)),
        ])
