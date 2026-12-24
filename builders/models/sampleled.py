"""A shallow rail for test pieces and small bottles. The brackets
terminate outside the samples so that the tiles can be taken off."""
from oldpaint import *
from build import part
from colors import *
BOARD='634333';PALE='b37645';MID='874e31';DARK='4b312a'
def rail(l=0):
    m=painted(l)
    timber(m,(0,-13.,106.),(1269,26.,212.),'a57449',b=3.26)
    timber(m,(0,-123.,14.),(1224.,194.,28.),'76492e',b=2.68,skip='Y')
    timber(m,(0.,-209.,33.),(1214.,18.,10.),'a76940',b=1.97,skip='z')
    for s in [-1,1]:
        timber(m,(s*565.,-45.5,116.),(42.,39.,176.),'865532',skip='zY',b=3.45)
        timber(m,(s*565.,-124.,42.),(36.,118.,28.),'9e633d',skip='zY',b=1.84)
        # Closed wedge braces inset at the sides, with a small cove at
        # the bottom. The inner face sits against the back stile.
        curve=[(56.,-65.),(184.,-65.),(181.,-72.),(171.,-77.),(136.,-81.),(109.,-89.),
               (92.,-102.),(81.,-118.),(74.,-143.),(70.,-162.),(61.,-168.),(56.,-168.)]
        if l:curve=[curve[i]for i in [0,1,4,6,8,11]]
        b=Mesh()
        p=[V(s*.565,y*.001,z*.001)for z,y in curve]
        for j in range(1,len(p)-1):
            for side in [-1,1]:b.face([v+X*side*.013 for v in [p[0],p[j],p[j+1]]],BOARD,side*X)
        for j in range(1,len(p)-1):
            a,d=p[j],p[j+1]
            h=unit(np.cross(X,d-a))
            b.face([a-.013*X,d-.013*X,d+.013*X,a+.013*X],PALE,h if h@Z>.0 else -h)
        for a,c,uv,*_ in b.faces:uv[:]=(a[:,[2,1]]*V(1.,-1.))*(m.tile*2.238)
        m.put(b)
        if not l:
            for y in [-89.,-155.]:
                m.cylinder(V(.565*s,y*.001,.056),V(.565*s,y*.001,.061),.006,brass,8,caps=(False,True))
            for y in [-49.,-185.]:
                m.cylinder(V(.504*s,y*.001,.028),V(.504*s,y*.001,.033),.0074,gold,9,caps=(False,True))
    return m
def tests(l=0):
    return [part('sample-rail',state='room' if l else None),part('dip-line',0,-.069,.028,state='room' if l else None)]
def row(l=0):
    mode='distant' if l else 'table'
    return [*tests(l),*[part(id,x,0,z,a,n,state=mode)for id,x,z,a,n in [
        ('onion-bottle',-.52,.103,111,.906),('sienna-jar',-.336,.105,262,1.13),
        ('buff-jar',-.153,.119,93,.89),('turned-crock',.119,.123,28,.871),
        ('onion-bottle',.264,.079,86,.88),('onion-bottle',.394,.095,54,.776),
        ('turned-crock',.525,.108,9,.918)]]]
def make(add):
    add('sample-rail','Scroll bracket ledge','Furniture','wall rack shelf scroll wood bracket test rail shelf pottery studio shop small',
        'A shallow ledge with coved wooden brackets and a rail for hooks or glaze samples. Pivot at the back edge of the top. Work 28 mm out to mount pins on the rail.',rail,(21,7),
        states=[('room','Room','Simpler timber without nail heads.',lambda:rail(1))])
    add('test-line', 'Glazes on a bracket shelf', 'Furniture',
        'test pottery wall tile glaze shelf sample swatch cobalt studio low-poly',
        'Eight hanging samples. The top of the bracket shelf is clear.',
        tests(), (12, 3),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra')
    add('oxide-ledge', 'A shelf of glaze tests', 'Furniture',
        'workshop shelves pottery ceramic stoneware clay iron oxide test glaze wall sample tile storage low-poly',
        'Four types of unglazed ware above a line of dips. The shelf is placed by its top at the wall.',
        row(0), (13, 11),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Four types of unglazed ware above a line of dips. The shelf is placed by its top at the wall.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', row(1)),
        ])
