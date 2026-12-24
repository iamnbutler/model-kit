"""A two-metre workroom bay. Place from inside. Add either another bay or a return."""
from plaster import *
from build import part
skirt='3e544b'
aged='424235'

def wall():
    m=Mesh(paint=workshop(),ao=.22,rough=.86)
    structure(m)
    return m

def sash(raised=False):
    m=Mesh(paint=workshop(),ao=.137,rough=.72)
    w=1.379
    structure(m,(w,.908,2.53))
    # A deep inside sill projects beyond the apron of a work table.
    mould(m,(0,.919,.025),(1.591,.064,.474),'wood')
    mould(m,(0,.886,.075),(1.509,.039,.097),'green')
    mould(m,(0,2.527,-.091),(1.456,.084,.206),'wood')
    for s in (-1,1):
        x=s*.672
        mould(m,(x,1.71,-.09),(.062,1.565,.191),'green',skip='Yy')
        mould(m,(s*.718,1.736,.035),(.082,1.58,.089),'wood',skip='y')
        mould(m,(s*.687,1.736,.081),(.039,1.565,.028),'green',skip='y')
        mould(m,(s*.707,1.713,-.19),(.065,1.577,.046),'green')
    mould(m,(0,2.55,.043),(1.603,.105,.099),'wood')
    mould(m,(0,2.607,.049),(1.66,.036,.123),'green')
    # Two six-light sashes, in distinct tracks. Thin bars meet the rails.
    for k,y in enumerate([.95+.625*raised,1.697]):
        z=-.059-.075*k
        for s in (-1,1):
            mould(m,(s*.614,y+.393,z),(.049,.786,.048),'green')
            mould(m,(s*.196,y+.393,z),(.019,.691,.028),'green',skip='yY')
        for yy,h in [(.028,.056),(.764,.044)]:
            mould(m,(0,y+yy,z),(1.179,h,.046),'green',skip='Xx')
        mould(m,(0,y+.395,z+.003),(1.192,.022,.035),'green',skip='Xx')
        if k==0:
            for x in [-.417,.417]:
                m.box((x,y+.03,z+.025),(.122,.028,.009),bronze,skip='z')
                m.pipe([(x+dx,y+.034+dy,z+dz) for dx,dy,dz in
                    [(-.046,0,.024),(-.046,.008,.058),(-.032,.014,.065),(.032,.014,.065),(.046,.008,.058),(.046,0,.024)]],
                    .0055,'c69043',5,ref=X,caps=False)
            m.cylinder((0,y+.781,z),(0,y+.801,z),.022,bronze,7,caps=(False,True))
            m.box((0,y+.8,z-.016),(.02,.013,.044),gold,R=rot(63 if raised else 7))
    return m

def brass_lever(m,x,y,z,s):
    m.box((x,y-.043,z),(.06,.157,.016),bronze)
    m.cylinder((x,y,z),(x,y,z+.031*s),.022,brass,8,caps=(False,True))
    m.pipe([(x+dx,y+dy,z+dz*s) for dx,dy,dz in [(0,0,.019),(0,0,.063),(-.016,0,.073),
        (-.073,.003,.075),(-.099,.011,.071),(-.111,.018,.065)]],[.012,.014,.013,.01,.012,.007],gold,6,
        ref=Y,caps=True)
    m.cylinder((x,y-.076,z),(x,y-.076,z+.009*s),.009,ink,6,caps=(False,True))

def door(opened=0,move=False):
    m=Mesh(paint=workshop(),ao=.145,rough=.689)
    structure(m,(1.116,0,2.241))
    for s in (-1,1):
        x=s*.536
        mould(m,(x,1.102,-.078),(.063,2.204,.208),'wood',skip='Yy')
        mould(m,(s*.563,1.095,.039),(.085,2.19,.061),'green',skip='Yy')
        mould(m,(s*.531,1.086,-.064),(.092,2.172,.031),'wood',skip='Yy')
        mould(m,(s*.564,1.105,-.184),(.101,2.21,.028),'green',skip='y')
    mould(m,(0,2.214,-.079),(1.148,.074,.221),'wood')
    mould(m,(0,2.22,.051),(1.281,.095,.076),'green')
    mould(m,(0,2.276,.064),(1.328,.039,.107),'wood')
    mould(m,(0,2.219,-.181),(1.266,.075,.061),'green')
    m.box((0,.012,-.065),(1.015,.024,.252),walnut,skip='y')
    m.box((0,.023,.04),(1.009,.008,.032),brass)
    pt=V(-.498,0,.034)
    for y in [.264,1.076,1.931]:
        m.cylinder(pt+Y*(y-.062),pt+Y*(y+.062),.014,bronze,8)
        m.box((-.531,y,.033),(.063,.11,.009),brass)
    leaf=Mesh()
    for x in [-.449,.449]:mould(leaf,(x,1.101,-.002),(.094,2.132,.062),'green')
    for y,h in [(.129,.185),(.974,.13),(2.106,.12)]:
        mould(leaf,(0,y,-.002),(.806,h,.059),'green',skip='Xx')
    mould(leaf,(0,1.11,-.002),(.064,1.873,.055),'green',skip='Yy')
    for x in [-.219,.219]:
        for y,h in [(.565,.701),(1.542,1.04)]:
            pts=uvbox(261,334,245,171);pts=pts[1:]+pts[:1]
            leaf.box((x,y,-.002),(.391,h,.039),spruce,uvs={'z':pts,'Z':pts},tones={'Z':white,'z':white},skip='yYxX')
    leaf.box((0,.106,.03),(.941,.107,.012),bronze,skip='z')
    for s in [-1,1]:brass_lever(leaf,.449,1.027,s*.031-.002,s)
    if move:
        m.joint(len(m.faces),'Door',pt,[(0,0,0,0),(.34,0,0,0),(.48,-6,0,0),(.76,-39,0,0),
            (1.09,-82,0,0),(1.33,-94,0,0),(1.67,-91,0,0),(3.13,-91,0,0),(3.4,-84,0,0),
            (3.87,-32,0,0),(4.14,-4,0,0),(4.26,0,0,0),(5,0,0,0)])
    R=rot(-opened)
    m.put(leaf,pt-R@pt,R)
    return m

def make(add):
    add('plaster-bay','Limewashed panel bay','Architecture','warm plaster inside wainscot panelling dado room wall 2m module',
        'A two-metre wall with beaded panelling and a wooden cornice. The inside face sits on Z zero. The outside lies 18 cm behind it.',
        wall,(33,12))
    add('workroom-sash','Six-over-six sash wall','Architecture','sash interior workshop window wall plaster brass pane 2m timber',
        'Daylight passes through the clear openings. Two sash tracks and a deep sill at 95.1 cm. The interior faces +Z.',
        sash,(-27,12),base=('down','Closed'),states=[('up','Raised','The lower frame slides up by 62.5 cm.',lambda:sash(True))])
    add('yard-door','Panelled door wall','Architecture','door wood green brass handle hinge wall interior room 2m doorframe open animation',
        'Four recessed panels and a pair of brass levers. The left hinge swings towards the room on +Z.',
        door,(25,13),base=('shut','Closed'),states=[('open','Open','A full 91 degrees of inward swing.',lambda:door(91)),
            ('swing','Swing','A short loop with a pause at each end of the swing.',lambda:door(move=True))])
