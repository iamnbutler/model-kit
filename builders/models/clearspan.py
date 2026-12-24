"""Outward-opening French lights. The two leaves meet under a planted
oak astragal. It moves with the passive (left) leaf. There is no post
through the daylight opening. The datum matches the stock lime surround.

Everything measured on the room side, +Z into the room. Local X increases
to the right. All panels, bars, latch furniture and bolts are original.
"""
from casement import (bases,rail,screw,knuckles,jamb,handle,turn,Mechanism,rot,X,Y,Z,V,np,
    WIDTH,HIGH,SILL,CASING,OUTER,BOTTOM,TOP,SIDE,HANDLE,HZ,HW,STATIONS,
    CROWN,BODY,BRASS,IRON,BLACK,GOLDEN,SLIP,MATERIALS)
from build import part
from math import pi,cos,sin
SEAT=HIGH-.062
CENTER=(SILL+SEAT)*.5
INNER=.0028
WIDE=.058
MID=.0396
LEVER=V(MID,HANDLE,HZ)
BOLT=-.028
BACK=.0502
RAISE=.0376
OPEN=89.
TURN=8.92
BAR=.018
DARK='61402e'
WARM='c49057'
TOPAZ='eab761'
def stops(w,l):
    rail(w,l,(0,SILL*.5,0),(WIDTH,SILL,.421),CROWN,.0041)
    rail(w,l,(0,HIGH-.031,0),(WIDTH,.062,.119),SLIP,.0024)
    for d in [-1,1]:
        x=d*(OUTER+.5*CASING)
        rail(w,l,(x,CENTER,.014),(CASING,SEAT-SILL,.089),'bcac97',.0034,'xX')
        if l<2:
            rail(w,l,(d*(OUTER-.0115),CENTER,.038),(.023,SEAT-SILL,.022),CROWN,.0014,'xX')
            for y in [SILL+.011,SEAT-.011]:
                a,c=.054,OUTER-.023
                rail(w,l,(d*(a+c)*.5,y,.038),(c-a,.022,.022),GOLDEN,.0014,'xX')
    if l==0:
        rail(w,l,(0,.052,.2145),(WIDTH-.004,.012,.008),'c19565',.0014)
        rail(w,l,(0,.009,-.2135),(WIDTH-.002,.013,.006),'795638',.001)
        rail(w,l,(0,SEAT+.012,.064),(WIDTH-.005,.016,.009),BODY,.002)
def foot(s,u):
    return V(BOLT,(SILL+u if s==1 else SEAT-u),BACK)
def keeper(b,s,u,depth,strike=False):
    # Hollow strap. The 8 mm bolt slides through a rectangular opening.
    q=foot(s,u)
    for d in (-1,1):
        b.box(q+X*(d*.0064),(.003,depth,.01),IRON,skip='zZ')
    b.box(q+Z*.0063,(.0158,depth,.0026),BRASS)
    b.box(q-Z*.0063,(.0158 if not strike else .026,depth,.0026),IRON,skip='z' if not strike else '')
def slider(b,s):
    q=foot(s,.003)
    b.box(q+s*.077*Y,(.0078,.154,.0078),BRASS,b=.00073)
    t=foot(s,.129)
    b.cylinder(t+.00387*Z,t+.014*Z,(.0053,.0038),IRON,7,caps=False,smooth=True)
    b.cylinder(t+.014*Z,t+.021*Z,(.0106,.0087),TOPAZ,8,smooth=True)
def framework(rows,l):
    w,b,g=rows.values()
    stops(w,l)
    if l:return
    for d in [-1,1]:
        for y in STATIONS:knuckles(b,d,y,True)
        keeper(b,d,.011,.0219,True)
def light(rows,s,l):
    w,b,g=rows.values()
    x0,x1=INNER+WIDE,SIDE-.048
    y0,y1=BOTTOM+.072,TOP-.055
    dx,dy=(x1-x0)/3,(y1-y0)/4
    h=TOP-BOTTOM
    for x,wid in [(INNER+WIDE*.5,WIDE),(SIDE-.024,.048)]:
        rail(w,l,(s*x,(TOP+BOTTOM)*.5,0),(wid,h,.046),GOLDEN,.00265)
    for a,c in [(BOTTOM+.00031,y0),(y1,TOP-.00031)]:
        rail(w,l,(s*(x0+x1)*.5,(a+c)*.5,0),(x1-x0,c-a,.046),BODY,.00257,'xX')
    for j in [1,2]:
        x=s*(x0+j*dx)
        if l==2:w.plane(V(x,(y1+y0)*.5,.012),BAR,y1-y0,'dbb385')
        else:
            rail(w,l,(x,(y1+y0)*.5,0),(BAR,y1-y0,.033),'ecd7b7',.00174,'xX',.051*j)
            if not l:rail(w,l,(x,(y1+y0)*.5,.01753),(.0067,y1-y0,.00206),CROWN,0.,'xXz',.13)
    for j in [1,2,3]:
        for i in range(3):
            a=x0+dx*i+(BAR*.5 if i else 0)
            c=x0+dx*(i+1)-(BAR*.5 if i<2 else 0)
            pt=V(s*(a+c)*.5,y0+j*dy,0)
            if l==2:w.plane(pt+.012*Z,c-a,BAR,'d2ab79')
            else:rail(w,l,pt,(c-a,BAR,.032),'dbb28c',.00154,'xX')
    if not l:
        for j in range(4):
            a=y0+dy*j+(BAR*.5 if j else 0)
            b0=y0+dy*(j+1)-(BAR*.5 if j<3 else 0)
            for i in range(3):
                c=x0+dx*i+(BAR*.5 if i else 0)
                d=x0+dx*(i+1)-(BAR*.5 if i<2 else 0)
                g.sheet(V(s*(c+d)*.5,(a+b0)*.5,0),d-c,b0-a,(.047*j+.091*i+.007*s,.11*j-.152*i))
        for y in STATIONS:knuckles(b,s,y,False)
    else:g.sheet(V(s*(x0+x1)*.5,(y0+y1)*.5,0),x1-x0,y1-y0)
def strip(rows,l):
    w,b,g=rows.values()
    # The applied bead stays with the left leaf. Its room face
    # carries the right-hand latch plate and the two barrel bolts.
    rail(w,l,(-.017,CENTER,.031875),(.071,SEAT-SILL-.052,.01665),CROWN,.00291)
    # A thin bedding strip bears on the passive leaf only. Leave the
    # closing stile a running allowance of just over half a millimetre.
    if not l:
        rail(w,l,(-.029,CENTER,.023275),(.040,SEAT-SILL-.058,.00055),BODY,0.,'zZ')
    if l:
        if l==1:rail(w,l,(.003,CENTER,.042),(.009,SEAT-SILL-.053,.0036),GOLDEN,skip='xXz')
        return
    rail(w,l,(.009,CENTER,.042),(.008,SEAT-SILL-.059,.0036),GOLDEN,.0011,'xXz')
    for d in [-1,1]:
        b.box(foot(d,.121)-Z*.0088,(.026,.173,.0024),IRON,skip='z')
        for u in [.057,.089]:keeper(b,d,u,.016)
        for u in [.041,.199]:
            screw(b,foot(d,u)-Z*.0076,Z,.0034)
    mid=V(-.008,HANDLE,.0402)
    b.box(mid+Z*.01036,(.029,.073,.02072),DARK,b=.003,skip='z')
    b.box(mid+Z*.02212,(.025,.07,.0028),IRON,skip='z')
    for d in [-1,1]:screw(b,mid+Z*.02352+Y*(d*.026),Z,.00299)
def socket(rows,l):
    w,b,g=rows.values()
    if l:
        if l==1:w.box(V(MID,HANDLE,.0447),(.013,.016,.0434),WARM,skip='z')
        return
    q=V(MID,HANDLE,.023)
    b.box(q+.0014*Z,(.027,.084,.0028),BRASS,skip='z')
    for d in [-1,1]:screw(b,q+.0326*d*Y+.00281*Z,Z,.00345)
    b.cylinder(q+.0028*Z,q+.0084*Z,(.0137,.0122),BRASS,8,smooth=True,caps=(False,True))
    b.cylinder(q+.0084*Z,LEVER-.00487*Z,.00674,BLACK,8,caps=False)
def latch(kit,rows,l):
    catch=kit.blank()
    turn(catch,1,l)
    kit.mount(catch,np.eye(3),LEVER-handle(1),rows)
def keys(start,duration,axis,displacement,full=False):
    path=[(0.,0.)]
    # Ease the opening and linger at the stops, then reverse the motion.
    for u in ([0,.062,.134,.275,.567,.752,.842,.936,1.] if full else [0,.145,.427,.775,.913,1.]):
        path.append((start+duration*u,displacement*u*u*(3.-2.*u)))
    path+=[(TURN-t,a) for t,a in reversed(path)]
    return [(t,*(axis*x))for t,x in path]
def leafblock(kit,rows,l,s):
    light(rows,s,l)
    if s<0:strip(rows,l)
    else:socket(rows,l)
def model(l=0,state='open'):
    kit=Mechanism(bases(l))
    framework(kit.fixed,l)
    for s in (1,-1):
        name='Right leaf' if s>0 else 'Left leaf'
        if state=='swing':
            link=len(kit.bodies)
            rotation=keys(.527 if s==1 else 2.808,1.219 if s==1 else 1.287,X,-s*OPEN,True)
            leafblock(kit,kit.body(name,jamb(s),rotation),l,s)
            if s==1:
                hand=kit.body('Lift the catch',LEVER,keys(.144,.302,Z,90.),parent=link)
                latch(kit,hand,l)
            elif not l:
                for shift,t in [(1,1.921),(-1,2.374)]:
                    plate=kit.body('Sill bolt'if shift>0 else 'Head bolt',foot(shift,.129),
                                  translations=keys(t,.303,Y,shift*RAISE),parent=link)
                    slider(plate[MATERIALS[1]],shift)
        else:
            opened=(state=='open' or (s>0 and state=='right'))
            r=rot(-s*OPEN if opened else .0)
            leaf=kit.blank()
            leafblock(kit,leaf,l,s)
            if s>0 and l<2:
                g=kit.blank()
                latch(kit,g,l)
                a=rot(90. if opened else .0,Z)
                kit.mount(g,a,LEVER-a@LEVER,leaf)
            if s<0 and not l:
                for d in [1,-1]:
                    g=kit.blank();slider(g[MATERIALS[1]],d)
                    kit.mount(g,np.eye(3),d*Y*(RAISE if opened else .0),leaf)
            kit.mount(leaf,r,jamb(s)-r@jamb(s))
    if l==2:kit.fixed[MATERIALS[0]].both=True
    return kit
SLUG='french-lights'
def make(add):
    add(SLUG,'French casement with sliding bolts','Architecture',
        'window casement french opening glazing lights frame oak glass brass hinge catch astragal daylight animated joinery',
        'A pair of outward-opening timber leaves without a fixed centre post. The closing strip travels with the left leaf. Use a 1.824 m by 1.896 m opening. Pivot under the sill, handles to +Z.',
        model,(27.,12.),base=('open','Both leaves open'),states=[
          ('right','Right leaf open','Open the active leaf. Both bolts still hold the left leaf in place.',lambda:model(0,'right')),
          ('shut','Latched','The hook bears against the iron plate. Brass bolts hold the opposite leaf.',lambda:model(0,'shut')),
          ('swing','Turn, unbolt and open','Release the hook, open the right leaf, draw both bolts and turn the left leaf. A short hold and the reverse in 8.92 seconds.',lambda:model(0,'swing')),
          ('room','Room open','Light glazing, solid bars and a gold handle. The pivot matches the open pair.',lambda:model(1)),
          ('room-shut','Room shut','The closed pair for an interior seen from the room.',lambda:model(1,'shut')),
          ('room-swing','Room in motion','Two moving leaves and the hinged handle at room distance. The timing matches the full action.',lambda:model(1,'swing')),
          ('distant','Distant open','Thin double-sided glazing bars and one sheet of glass per leaf.',lambda:model(2)),
          ('distant-shut','Distant shut','Closed for positions beyond the lawn or across a street.',lambda:model(2,'shut'))],
        summary='The opening is unbroken when both leaves are out. Each pane has fine draw lines in the close model. The hand latch and two sliding bolts have separate pivots.')
