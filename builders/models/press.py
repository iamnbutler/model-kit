"""Household press, or cupboard below a shallow rack. Feet meet the
back wall at z=0. Positive Z is toward the aisle. Doors swing out.
The counter and four shelves have their upper faces on the setting grid.
"""
from mesh import *
from joinery import grain,timber
from build import part
from metalpress import pressing

WALNUT='693e2e'
WARM='975832'
RAIL='734631'
EDGE='a36c43'
DARK='4d3229'
IRON='493734'
METAL='895c32'
LIGHT='cf9e52'
MID=.765
STEP=.246
TIERS=[MID+STEP*i for i in range(5)]
HALF=.541
HINGE=V(HALF,.441,.42)
TURN=102.
SPAN=3.42

def leaf(s):
    m=Mesh()
    # 2.5 mm of clearance at each side and 3.5 at either meeting stile.
    def wood(x1,x2,y1,y2,z1,z2,c,k,**kw):
        timber(m,V(s*(x1+x2)*.5,(y1+y2)*.5,(z1+z2)*.5),V(x2-x1,y2-y1,z2-z1),c,k,**kw)
    for x in [.0035,.4695]:
        wood(x,x+.069,.151,.714,.385,.414,RAIL,3*s if x>.1 else 2+s)
    for y in [.151,.642]:
        wood(.0725,.4695,y,y+.072,.385,.414,WALNUT,3,skip='Xx')
    wood(.0725,.4695,.223,.642,.387,.397,WARM,0,skip='xXyY')
    # Four mitred edges. The panel sits 17 mm behind the face of the rails.
    def bevel(x1,x2,y1,y2,z):
        return [V(x*s,y,z) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
    rings=[bevel(.0725,.4695,.223,.642,.397),bevel(.083,.459,.2335,.6315,.406),bevel(.086,.456,.2365,.6285,.4065)]
    # Raised field cut out of the centre of the panel.
    rings[0]=bevel(.077,.465,.2275,.6375,.3968)
    for a,b,k in zip(rings,rings[1:],[0,1]):
        for j in range(4):
            m.face([a[j-1],a[j],b[j],b[j-1]],EDGE if k else RAIL,Z,uv=uvbox(20,35+29*j,212,5))
    m.face(rings[-1],tint(WARM,1.063),Z,uv=[(23,38),(22,60),(245,60),(245,38)])
    # Octagonal brass backplates for a turned knob.
    center=V(.037*s,.575,.414)
    m.cylinder(center-.001*Z,center+.002*Z,.01921,METAL,8,caps=(False,True))
    pressing(m,[(9,1.92,DARK),(12.2,4.15,LIGHT),(7,8.14,METAL),(6.42,16.2,METAL),
        (13.75,20,LIGHT),(15.24,25,LIGHT),(13.73,31,LIGHT),(0,33,'dda754')],8,axis=Z,at=center,crease=.542)
    # Central knuckle runs between two leaves of the fixed hinge.
    for y in [.23,.652]:
        p=V(.541*s,y,.42)
        m.box(V(.521*s,y,.415),V(.034,.030,.0028),METAL,skip='z')
        m.box(V(.537*s,y,.41835),V(.008,.0299,.0041),METAL)
        m.cylinder(p-.0156*Y,p+.0156*Y,.0054,METAL,6)
        for dy in [-.0095,.0095]:
            pt=V(.513*s,y+dy,.416)
            m.cylinder(pt,pt+.00179*Z,.00282,LIGHT,5,caps=(False,True))
    return m

def dresser(state='closed'):
    far=state=='distant'
    open_doors=state=='open'
    animate=state=='hinged'
    m=Mesh(rough=.671,ao=.13 if far else .096,paint=None if far else grain())
    def wood(l,r,b,t,z,d,c,k=0,**kw):
        ctr=V((l+r)*.5,(b+t)*.5,(z+d)*.5)
        sizes=V(r-l,t-b,d-z)
        if not far:timber(m,ctr,sizes,c,k,**kw)
        else:m.box(ctr,sizes,tint(c,.971),skip=kw.get('skip',''))
    def board(x,b,t,z,d,c,k=0,**kw):wood(-x,x,b,t,z,d,c,k,**kw)
    top=MID+5*STEP
    # Coffer and plinth
    if far:
        board(.586,0,.729,0,.414,DARK,skip='Y')
        for sg in (-1,1):
            m.plane(V(sg*.271,.4325,.416),.528,.563,WARM)
            m.box(V(sg*.038,.575,.428),(.027,.029,.032),LIGHT,skip='z')
    else:
        for s in [-1,1]:
            l,r=sorted([.543*s,.583*s])
            wood(l,r,.101,.729,0,.412,RAIL,s+2,skip='yY')
            for z in [.032,.361]:
                timber(m,V(s*.53,.025,z+.014),(.067,.05,.067),WALNUT,s+4,skip='Y')
            for y in [.23,.652]:
                p=V(s*.541,y,.42)
                for sign in [-1,1]:
                    m.box(p+V(.012*s,sign*.0225,-.004),(.026,.0127,.0091),METAL,skip='z')
                    m.cylinder(p+sign*.01575*Y,p+sign*.0313*Y,(.0054,.00588),IRON,6)
        board(.586,.05,.101,0,.422,DARK,4)
        board(.543,.101,.146,.024,.411,WARM,2,skip='Xxy')
        board(.543,.101,.729,.004,.024,RAIL,1,skip='xXyY')
        board(.543,.408,.435,.024,.377,WARM,5,skip='xXz')
        board(.544,.716,.729,.024,.379,WALNUT,4,skip='xXzY')
    board(.602,.729,MID,0,.449,WARM,5)
    if not far:
        board(.586,.718,.729,.411,.438,EDGE,1,skip='Y')
        # Recessed backboards. Narrow joints interrupt the grain every 22 cm.
        board(.54,MID,top,.003,.021,'774736',2,skip='xXyY')
        for x in [-.426,-.219,0,.213,.418]:
            m.plane(V(x,(MID+top)*.5,.02173),.0043,top-MID,DARK)
    else:board(.54,MID,top,.003,.021,DARK,2,skip='xXyY')
    for s in [-1,1]:
        l,r=sorted([.54*s,.58*s])
        wood(l,r,MID,top,.003,.338,WALNUT,s+1,skip='yY')
        if far:continue
        l,r=sorted([.534*s,.586*s])
        wood(l,r,MID,top,.338,.353,RAIL,2+s,skip='zYy')
        # Stop chamfer and flush oak buttons on the side ends
        l,r=sorted([.544*s,.55*s])
        wood(l,r,MID+.039,top-.042,.353,.3564,EDGE,3,skip='z')
        for y in TIERS[1:]:
            for z in [.074,.276]:
                p=V(.579*s,y-.012,z)
                m.cylinder(p,p+s*.002*X,.0054,EDGE,6,caps=(False,True))
    for j,y in enumerate(TIERS[1:]):
        board(.54,y-.022,y,.023,.332,WARM,4-j,skip='Xx')
        if not far:
            board(.532,y-.031,y-.001,.332,.345,RAIL,j,skip='zXx')
            board(.532,y-.026,y-.021,.345,.348,EDGE,j,skip='zXx')
    board(.607 if far else .596,top,top+(.048 if far else .03),0,.389 if far else .372,DARK,1)
    if not far:
        board(.584,top-.026,top,.353,.368,RAIL,2,skip='Y')
        board(.607,top+.03,top+.048,0,.389,EDGE,2)
    if far:return m
    for s in (-1,1):
        pivot=HINGE*V(s,1,1)
        label='East door' if s==1 else 'West door'
        if animate:
            delay=.28 if s==-1 else 0
            keys=[[0,0,0,0]]
            for u in np.linspace(0,1,9):
                keys.append([.19+delay+.883*u,s*TURN*u*u*(3-2*u),0,0])
            for u in np.linspace(1,0,9):
                keys.append([SPAN-.19-delay-.883*u,s*TURN*u*u*(3-2*u),0,0])
            keys.append([SPAN,0,0,0])
            m.joint(len(m.faces),label,pivot,keys)
        R=rot(TURN*s if open_doors else 0)
        m.put(leaf(s),pivot-R@pivot,R)
    return m

def make(add):
    add('pot-press','Potter’s cupboard','Furniture','dresser cabinet shelves shelf display cupboard pottery shop kitchen dark wood fitted doors hinge press sideboard',
        'A working cupboard under five levels of open storage. Ground centre against the back wall. Counter at 765 mm. Shelf tops every 246 mm above it. Inner width 1.08 m.',
        dresser,(24,17),base=('closed','Closed'),states=[
            ('open','Open','Both doors open 102 degrees. Inner shelves at 146 and 435 mm.',lambda:dresser('open')),
            ('hinged','Swinging doors','Doors open and return in sequence, 3.42 s.',lambda:dresser('hinged')),
            ('distant','Distant','Open bays, solid plinth and flat wood colours.',lambda:dresser('distant'))],
        summary='One draw when still. Two moving doors share the same grain sheet. Stiles, peg ends, raised fields and brass pulls.')
