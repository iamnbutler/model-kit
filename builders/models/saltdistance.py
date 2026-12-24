"""Two draws for a busy shop window. Each load has a depth of its own.
Tangent normals allow the bowls to catch light in the same room.
No background and no lighting in the card images.
"""
from benchstock import *
from cards import Cards
from jarful import SEAT
from sables import sable
from PIL import ImageDraw

def holder():
    m=Mesh(ao=.022)
    m.put(ASH.build(1),shade=.849)
    for p in spread(True)[1:]:
        # Project the actual tips to their position in the rack.
        R=Rotation.from_quat(p['rotation']).as_matrix()
        m.put(sable(mop=p['id']=='lb-sable-mop',far=True),at=p['translation'],R=R,scale=p['scale'])
    return m

def cards():
    cards=Cards(4,3,cell=(64,80),pad=6)
    for f in [*FORMS,*KILN]:
        cards.record(f.key,f.build(),(-f.r*.001,0,f.r*.001,f.h*.001),ss=3)
    for number in (2,3,4):
        m=DISH.build()
        single=DISH.build()
        for i in range(1,number):m.put(single,at=Y*i*SEAT)
        cards.record('nest'+str(number),m,(-.088,0,.088,.064+(number-1)*SEAT),ss=3)
    cards.record('tools',holder(),(-.063,0,.063,.23),ss=4)
    def margin(im,c):
        a=Image.new(im.mode,(im.width+16,im.height),c)
        a.paste(im,(16,0))
        return a
    cards.base=margin(cards.base,(252,250,248,255))
    cards.N=margin(cards.N,(127,127,255))
    cards.slots={k:((rect[0]*1.021,rect[1],rect[2]*1.021,rect[3]),[(u+16,v) for u,v in pts]) for k,(rect,pts) in cards.slots.items()}
    m=cards.mesh(.657)
    for obj in layout():
        if obj.model=='board':
            size=obj.size*V(.84,.032,.349)
            m.box(np.array(obj.xyz)+.5*V(0,size[1],size[2]),size,'865936',tones={'Y':'a5825e'},skip='y')
        else:
            key=obj.model if obj.model=='tools' else obj.model.key
            if obj.count>1:key='nest'+str(obj.count)
            cards.put(m,key,point=np.array(obj.xyz),scale=obj.size)
    return m
def make(add):
    add('shelf-turnings','Six rows of clay pots','Objects','display pottery jars shelves drying shop brush tray window card impostor normal silhouette',
        'An insert for a distant drying rack. Each pot, group of bowls and jar of brushes is a separate projection with relief normals. The pivot is the rack footprint.',
        cards,(8,3),summary='One masked draw, including two solid boards. Best for a display seen from the front at 180 pixels or less.')
    add('pottery-display-window','A potter’s shelves through glass','Furniture','pottery shop window display shelves rack workshop crafts distant bowls vase',
        'A distant rack of salt-glazed pots, bowls and brushes seen through a window. Use within 25 degrees of the front. Each row retains its dressing and all six bearing heights.',
        place(2),(8,7),summary='The same setup as the full drying rack in two draws. Use the room version when looking along the shelves.')
