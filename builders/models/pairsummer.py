from sandals import *
from layout import cluster
def buckle_for(left=True,level=0):
    a,r=clasp(left)
    return dict(part('roller-buckle',*a,state=[None,'room','distant'][level]),
        rotation=Rotation.from_matrix(r).as_quat().round(9).tolist())
def summer(left=True,level=0,hardware=True):
    state=([None,'left-room','left-far'] if left else ['right','right-room','right-far'])[level]
    result=[part('sun-sandal',state=state)]
    if hardware:result.append(buckle_for(left,level))
    return result
def ready(level=0):
    return [*cluster(summer(True,level),.085,0,.013,11),*cluster(summer(False,level),-.085,0,-.013,-9)]
def make(add):
    add('pair-of-sandals','Sundays in sandals','Objects',
        'pair shoes beach brass sandal buckle fastening wardrobe leather clothing summer T-bar walking'.lower(),
        'Two low leather sandals with brass fittings. Both buckles can be lifted away. Centre on the floor between the ankles.',
        ready(),(26,24))
