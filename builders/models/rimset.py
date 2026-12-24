"""Removable bench setting. Rest the wheel at the origin. The next
pieces wait on the left, and a row of sables leans in an ash-glaze
pot. Leave enough space to turn the full wheel by hand."""
from bander import TITLE,CROWN
from mesh import V,O,X,Y,Z,Rotation,rot,np
from build import part
from jarful import spread
def bring(rows,where,yaw):
    m=rot(yaw)
    for r in rows:
        at=m@r.get('translation',O)+where
        turn=Rotation.from_matrix(m)*Rotation.from_quat(r.get('rotation',[0,0,0,1]))
        yield r|dict(translation=at.round(8).tolist(),rotation=turn.as_quat().round(9).tolist())
def booth(l=0):
    out=[part(TITLE,state=['','room','distant'][l]),
        part('scroll-cup',.0,CROWN,.0,-21.,state=[None,'table','distant'][l]),
        part('cobalt-pot',.191,.0,.002,-18.,state='distant'if l else None),
        part('wash-dish',.198,.0,.118,18.,state='distant'if l else None)]
    if l<2:
        out.extend(bring(spread(bool(l)),V(.172,.0,-.154),47.))
        out.append(part('sable-point',-.042,.0,.181,169.,state='distant'if l else 'loaded'))
        out.append(part('sable-mop',-.057,.0,.202,173.,state='distant'if l else 'table'))
    else:
        # Press three of the familiar handles up against the rim instead
        # of putting nine detailed brushes in a distant opening.
        batch=spread(True)
        out.extend(bring([batch[i]for i in [0,3,4,8]],V(.172,.0,-.154),47.))
    out.extend([part('scroll-cup',-.205,.0,.061,157.,state=['bisque','distant','distant'][l]),
        part('scroll-cup',-.236,.0,-.079,-103.,state='table'if l==0 else 'distant')])
    return out
def make(add):
    add('decorators-tools', 'Decorating china at the bench', 'Tools',
        'decorating hand turntable porcelain wheel shop brush bench ceramic clay mug pottery tools studio painted pot close low-poly room distant',
        'A cup on the banding wheel, with two more to paint. The sables lie in front of the wheel or rest on the inner floor of the green brush pot. Place the pivot on a table at the centre of the wheel.',
        booth(0), (19, 31),
        summary='All the wares and tools can be moved separately. The central cup rests on the plate at 83 mm. The three versions share a pivot.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A cup on the banding wheel, with two more to paint. The sables lie in front of the wheel or rest on the inner floor of the green brush pot. Place the pivot on a table at the centre of the wheel.'),
            ('room', 'Room', 'Three cups, pigment jar, wash dish and brushes. Lighter detail on the casting and the work waiting at the edge. Place the pivot on a table at the centre of the wheel.', booth(1)),
            ('distant', 'Distant', 'A small group of pots and brushes. Three sables stand in the ash-glaze pot. Place the pivot on a table at the centre of the wheel.', booth(2)),
        ])
