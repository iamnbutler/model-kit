"""A pair of light hooks level a cane fixed across an oak window."""
from viticulture import *
from casement import HIGH
from brassing import slotted

TIP=.061
POT=.094
DEPTH=.0595015
def hook_iron(long=False,lev=0):
    length=POT if long else TIP
    m=Mesh(rough=.456,metal=.581,ao=.007)
    c='634534'

    p=V(0,-.018,0)
    if lev:
        m.box(.006*Z,(.012,.018,.012),c)
        m.beam(.011*Z,p+.025*Z,.005,.006,c,ref=X)
        m.beam(p+.024*Z,p+(length-.004)*Z,.006,.006,c,ref=X)
        m.beam(p+(length-.005)*Z,p+.021*Y+length*Z,.005,.005,c,ref=X)
        return m
    m.box(.0024*Z,(.014,.019,.0048),'845f42',b=.0015)
    slotted(m,.00481*Z+.00553*Y,Z,.00228)
    coords=[(0,.00447),(0,.012),(-.002,.015),(-.015,.021),(-.018,.025),
        (-.018,length-.012),(-.016,length-.006),(-.011,length-.002),(.003,length),(.008,length-.003)]
    m.pipe([y*Y+z*Z for y,z in coords],
         [.0041,.00361,.00354,.00338,.00316,.00314,.0033,.00324,.00362,.0025],
         [c,c,'735140',c,'947353',c,c,'8b694c','b3844d','7b512e'],5,ref=X,caps=(False,True))
    return m
SHIFT=V(-.789,1.857,.071)
def make(add):
    add('vine-eye','Training hook','Nature','gardener iron hook vine bracket training wall orchard cane wire hanger screw',
        'A small wrought hook with its mounting plate against the wall. Rest a cane across the saddle about 15 mm below the origin. Clear reach 61 mm along +Z.',
        hook_iron,(62,18),base=('short','Short'),states=[
            ('long','Long','A deeper hook, with 94 mm of reach.',lambda:hook_iron(True)),
            ('small','Room','Short hook with a simplified bend and foot.',lambda:hook_iron(False,1)),
            ('small-long','Long in a room','Long hook with the same simplified profile.',lambda:hook_iron(True,1))])
    arrangements(add)

def trained(lev=0,air=False,openable=False):
    bar,wicket=['breeze' if air else None,'rustle' if air else 'room'][lev],['swing' if openable else None,'room'][lev]
    return [
        part('oak-casement',state=wicket),
        part('vine-eye',-.726,[1.8691326,1.8694843][lev],DEPTH,state='small' if lev else None),
        part('vine-eye',.29,[1.8826509,1.8825387][lev],DEPTH,state='small-long' if lev else 'long'),
        part('grape-arbour',*SHIFT,state=bar)]
def arrangements(add):
    add('trained-window', 'Trained over a window', 'Architecture',
        'window vine house oak leaves garden arbor training casement shade brass low-poly',
        'A cane on two hooks above an oak window. The left side stands open.',
        trained(0, False), (19, 9),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('still', 'Still', 'A cane on two hooks above an oak window. The left side stands open.'),
            ('breeze', 'Breeze', 'A cane on two hooks above an oak window. The left side stands open. A short breeze stirs the leaves on the room side.', trained(0, True)),
            ('breeze-room', 'Breeze, room', 'A cane on two hooks above an oak window. The left side stands open. A short breeze stirs the leaves on the room side.', trained(1, True)),
        ])
