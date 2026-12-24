"""An octagonal drop dial for a workshop wall. The clock is measured
from its mounting plate on the wall, at the centre line of the spindle.
The hands are regular kit parts so a recipe can set any time of day.
"""
from romanpress import *
from metalpress import pressing
from build import part
from fittings import Mechanism
from blown import Light
from smallpress import Alloy

# Distances from the wall, in metres.
DIAL=.105
HOUR=.108
MINUTE=.1126
GLAZING=.122
SWING=.043
# 1.2 s for a full swing (a beat every .6 seconds). Correct for
# the first finite-amplitude term in the simple pendulum period.
PERIOD=1.2
AMP=5.17
DROP=9.80665*(PERIOD/tau/(1.+radians(AMP)**2/16.))**2

CHERRY='8e4e33';BROWN='653122';DARKWOOD='48272a';LIGHTWOOD='b9744b'
LIP='ac7c4c';BRIGHT='f6cc70';SHINE='ffe2a4';METAL='c39347';OXIDE='865225'
def plume(m,mark=BRASS,start=0):
    for p,c,uv,*_ in m.faces[start:]:uv[:]=mark
def rail(m,x0,x1,y0,y1,z0,z1,c,t=1,skip=''):
    size=np.array([x1-x0,y1-y0,z1-z0])
    assert (size>0).all()
    uv={}
    for k,i,j in [('x',2,1),('y',0,2),('z',0,1)]:
        u,v=max(size[i],size[j]),min(size[i],size[j])
        dx=min(237.,max(25.,u*52./v))
        for l,label in enumerate((k,k.upper())):
            q=uvbox(523.+(235.-dx)*.41,trimrow(t+l)+4.2,dx,61.)
            if size[j]>size[i]:q=q[1:]+q[:1]
            uv[label]=q
    m.box(V(x1+x0,y1+y0,z1+z0)*.0005,size*.001,c,uvs=uv,skip=skip)
def cornice(m,y,x0,x1,d0,d1,h,c,strip):
    q=[V(x,y,z)*.001 for z in (0.,d0) for x in (-x0,x0)]
    s=[V(x,y+h,z)*.001 for z in (0.,d1) for x in (-x1,x1)]
    for a,b in [(0,2),(2,3),(3,1),(1,0)]:
        mid=V(0,y+h*.5,d1*.52)*.001
        pts=[q[a],q[b],s[b],s[a]]
        m.face(pts,c,np.mean(pts,0)-mid,uv=uvbox(519.,trimrow(strip)+3,244,28.6))
    for row,side in [(q,-Y),(s,Y)]:
        m.face([row[0],row[1],row[3],row[2]],c,side,uv=uvbox(516.,trimrow(strip)+3,249,65))
def casework(m,level):
    # Hollow behind the pendulum. The dark back panel ends at the
    # exact height of the rebate at the underside of the dial.
    rail(m,-129.,129.,-449.,-128.,.334,14.,'472427',5)
    for side in [-1,1]:
        def vertical(x0,x1,*args,**kw):
            rail(m,*sorted([x0*side,x1*side]),*args,**kw)
        vertical(111.,129.,-449.,-133.,14.,90.,BROWN,1,skip='z')
        vertical(93.,131.,-443.,-169.,90.,102.4,CHERRY,5,skip='z')
        # A flush stile and a darker bead in the inner arris.
        if level<2:
            vertical(87.,95.,-428.,-197.,81.,102.1,'a8693c',1)
            vertical(122.,132.,-445.,-173.,102.4,107.,BROWN,3,skip='z')
            vertical(103.,105.7,-430.,-201.,102.4,103.7,'d79950',1,skip='z')
        if not level:
            vertical(91.,94.,-424.,-203.,102.,104.,LIP,4,skip='z')
            if side==-1:
                for y in (-389.,-249.):
                    a=len(m.faces)
                    pressing(m,[(0,0,OXIDE),(4.22,1.1,LIP),(4.227,5.21,SHINE),(3.615,7.227,METAL),
                       (3.615,19.813,METAL),(4.353,21.,BRIGHT),(4.114,24.,METAL),(0.,25.1,OXIDE)],
                      6,at=V(-.132,y*.001,.1032))
                    plume(m,BRASS,a)
    rail(m,-111.,111.,-449.,-427.,14.,90.,BROWN,3)
    rail(m,-93.,93.,-443.,-424.,90.,102.4,CHERRY,0)
    if level<2:
        rail(m,-87.,87.,-427.,-421.,83.,103.,'ad6e3d',3)
        rail(m,-117.,117.,-437.,-433.8,102.4,103.7,'d19c61',1)
        cornice(m,-465.,118.,140.,89.,111.,13.6,BROWN,1)
        rail(m,-141.,141.,-451.4,-443.,0.,112.,LIGHTWOOD,0)
        rail(m,-121.,121.,-471.,-465.,0.,91.,CHERRY,4)
    else:rail(m,-135.,135.,-468.,-442.92,0.,106.,BROWN,4)
    if not level:
        a=len(m.faces)
        pressing(m,[(0.,0.,OXIDE),(3.16,0.,LIP),(4.195,.43,BRIGHT),(4.861,1.414,METAL),(3.275,3.,SHINE),(0.,3.1,LIP)],10,at=V(.115,-.318,.10205),axis=Z)
        plume(m,BRASS,a)
    # A stepped octagonal surround. A true mitre at each corner
    # instead of eight bars that cross through each other.
    rows=[(0.,0.,BROWN),(206.,0.,BROWN),(214.,4.7,CHERRY),(216.,9.6,LIGHTWOOD),
          (216.,14.4,BROWN),(205.8,17.8,DARKWOOD),(205.,24.,CHERRY),(205.,85.,BROWN),
          (212.,89.,CHERRY),(215.,94.,LIGHTWOOD),(215.,98.,CHERRY),(211.8,102.,BROWN),
          (205.,103.,BROWN),(203.4,108.6,LIGHTWOOD),(199.1,111.7,CHERRY),(194.4,111.7,LIGHTWOOD),
          (191.86,108.,DARKWOOD),(190.4,107.41,OXIDE),(187.4,107.41,BRIGHT),
          (184.6,107.41,CHERRY),(176.,107.41,CHERRY),(174.,105.6,DARKWOOD),(163.6,103.,BROWN),(163.6,99.,DARKWOOD)]
    if level==1:rows=[rows[i] for i in (0,1,3,6,7,9,11,14,16,19,21,23)]
    if level==2:rows=[rows[i] for i in (0,1,6,7,14,23)]
    # Around this radius the bore is octagonal as well. A complete
    # round bezel covers it in front.
    ring=circle(8,pi/8)@basis(Z,X)[:,:2].T
    last=None
    for rad,z,col in rows:
        v=(rad*ring+z*Z)*.001
        if last is not None:
            ps,c,ra,za=last
            for i in range(8):
                j=(i+1)%8
                a=[ps[i],ps[j],v[j],v[i]];co=[c,c,col,col]
                strip=trimrow((i+2*int(z>93))%6)
                uv=uvbox(521.,strip+6.,239.,min(59.,max(9.,math.hypot(ra-rad,z-za)*1.23)))
                if not ra:
                    a.pop(1);co.pop(1);uv.pop(1)
                if rad==187.4:
                    uv=[BRASS]*len(a)
                if ra and i==5 and z==85.:
                    # Rod at this level runs from -19 to +19 mm.
                    x=.02841
                    for u,w in [(a[0][0],-x),(x,a[1][0])]:
                        m.face([(u,a[0][1],za*.001),(w,a[1][1],za*.001),(w,a[2][1],z*.001),(u,a[3][1],z*.001)],co,uv=uv)
                else:m.face(a,co,uv=uv)
        last=v,col,rad,z
    # Bushing behind the rod. It terminates on the back of its pivot.
    if level<2:
        m.cylinder(Z*.001,Z*(SWING-.00308),.00831,DARKWOOD,7)
    # A spindle and a cap, separated from the dial by the pinion.
    # The two detachable hands register on this shaft.
    j=len(m.faces)
    shaft=[(0.,105.,OXIDE),(1.91,105.,OXIDE),(1.91,115.6,BRIGHT),
           (3.41,115.6,LIP),(3.938,116.351,BRIGHT),(2.664,117.742,SHINE),(0,118.116,METAL)]
    if level:shaft=[shaft[i] for i in [0,1,2,4,6]]
    pressing(m,shaft,9 if not level else 6,axis=Z,ref=X)
    plume(m,BRASS,j)
    return m

def faceplate(m,level):
    n=[36,24,16][level]
    # Circular, turned brass bezel and the flat enamel ledge.
    bezel=[(144.8,98.,OXIDE),(161.53,98.,OXIDE),(165.17,101.34,LIP),(168.19,105.81,BRIGHT),
          (167.81,110.91,METAL),(163.92,112.36,OXIDE),(161.31,113.82,METAL),
          (158.14,121.6,BRIGHT),(156.527,124.38,SHINE),(153.18,126.69,BRIGHT),
          (149.18,126.49,BRIGHT),(146.79,124.2,METAL),(146.19,121.49,LIP),
          (146.87,116.54,OXIDE),(146.27,108.86,LIP),(144.25,106.07,BRIGHT),
          (143.2,105.,METAL),(144.8,98.,OXIDE)]
    if level==1:bezel=[bezel[i] for i in [0,1,3,4,6,9,11,15,16,17]]
    if level==2:bezel=[bezel[i] for i in [0,1,3,9,11,16,17]]
    i=len(m.faces)
    pressing(m,bezel,n,axis=Z,ref=X,crease=.62)
    plume(m,BRASS,i)
    # The artwork covers the whole face, including the centre behind
    # the spindle. Tangent of 12 o'clock is +X.
    points=circle(n)@basis(Z)[:,:2].T*.14409+Z*DIAL
    m.face(points,'fffefa',Z,uv=ORIGIN+points[:,[0,1]]*V(1674.41,-1674.41))
    if level<2:
        # Blued collet behind the hour hand.
        start=len(m.faces)
        pressing(m,[(8.834,104.92,OXIDE),(7.937,106.98,METAL),(7.63,107.4,SHINE),(2.06,107.4,LIP)],10,axis=Z)
        plume(m,BRASS,start)
    return m

def bob(m,level):
    pos=V(0,-DROP,SWING)
    start=len(m.faces)
    m.box(V(0,-.157,SWING-.001),(.0079,.316,.0041),BRIGHT,tones={'Z':METAL})
    if not level:
        for s in (-1.,1.):
            m.box(V(s*.00387,-.156,SWING+.0004),(.00191,.313,.00153),SHINE,skip='z')
    # Screw underneath, not part of the front decoration.
    m.box(pos-Y*.0491,(.00412,.018,.00436),OXIDE,skip='Y')
    if level<2:
        pressing(m,[(0,0,LIP),(5.61,.26,OXIDE),(6.16,1.026,SHINE),(6.161,4.394,METAL),(5.226,5.241,BRIGHT),(0,5.41,OXIDE)],7,at=pos-Y*.0562)
    rows=[(0,-5.41,OXIDE),(37.33,-5.416,METAL),(44.83,-4.107,OXIDE),(49.42,-.39,BRIGHT),
          (47.3,3.42,METAL),(44.918,5.62,SHINE),(40.914,6.318,METAL),(40.397,5.414,OXIDE),
          (38.817,5.766,BRIGHT),(31.18,9.338,METAL),(18.464,12.114,SHINE),(0,12.74,BRIGHT)]
    if level==1:rows=[rows[i] for i in [0,2,3,5,8,10,11]]
    if level==2:rows=[rows[i] for i in [0,3,5,11]]
    pressing(m,rows,[20,14,8][level],axis=Z,at=pos,crease=.531)
    plume(m,BRASS,start)

def movement():
    # A pendulum goes through the centre fastest. Sampling the small
    # cubic correction keeps the speed continuous at the two reversals.
    out=[]
    for p in np.linspace(0,1,37):
        theta=AMP*(sin(tau*p)+radians(AMP)**2/192.*(sin(3*tau*p)+sin(tau*p)))
        out.append((float(p*PERIOD),0.,0.,theta))
    return out

def walnut_clock(level=0,alive=False):
    paint,orm=press(level)
    m=Alloy(paint,orm,rough=.463,ao=.039)
    casework(m,level)
    faceplate(m,level)
    if alive:m.joint(len(m.faces),'Pendulum',Z*SWING,movement())
    bob(m,level)
    if level:
        for p,c,uv,*_ in m.faces:uv[:]*=.5**level
    return m

def under_glass():
    art,mask=press()
    g=Mechanism({'Carved walnut':lambda:Alloy(art,mask,rough=.411,ao=.036),
                 'Glass':lambda:Light(width=.002688,tone=.994)})
    m=g.fixed['Carved walnut']
    casework(m,0)
    faceplate(m,0)
    sheet=g.fixed['Glass']
    sheet.sheet(V(0.,-.31,.079621),.179,.2275,(31,42))
    # Drawn glass over the dial. It seats in the narrowest part of
    # the turned lip and rises over the brass nut on the centre pin.
    profile=[(0.,127.944,'ffffff'),(58.87,127.15,'ffffff'),(119.48,123.834,'ffffff'),
      (146.184,121.49,'fffefd'),(146.184,124.17,'fffefa'),(119.48,126.51,'ffffff'),
      (58.87,129.836,'ffffff'),(0.,130.632,'ffffff')]
    a=len(sheet.faces)
    pressing(sheet,profile,36,axis=Z,ref=X,crease=.711)
    for p,c,uv,*_ in sheet.faces[a:]:
        uv[:]=V(114,121)+p[:,[0,1]]*V(688.172,-688.172)
    arm=g.body('Pendulum',Z*SWING,rotations=movement())
    bob(arm['Carved walnut'],0)
    return g

def make(add):
    add('drop-clock','Octagonal drop dial','Objects',
        'wall clock octagon face brass dial roman numeral walnut watch regulator workshop pendulum tick time movement',
        'A walnut wall clock with a brass pendulum. Add an hour hand 108 mm forward of the wall and a minute hand at 112.6 mm. Both turn about the dial centre.',
        walnut_clock,(21,12),base=('rest','At rest'),states=[
         ('running','Running','A 1.2 second swing with a beat every 0.6 seconds. Hands are separate.',lambda:walnut_clock(0,True)),
         ('glazed','Under glass','Running, behind a slightly domed crystal and a small glazed door. For viewers with transmission.',under_glass),
         ('room','Room','Lighter case, enamel face and bob.',lambda:walnut_clock(1)),
         ('ticking','Ticking across the room','Lighter clock with an active pendulum.',lambda:walnut_clock(1,True)),
         ('distant','Distant','Simplified case and static bob.',lambda:walnut_clock(2))],
        summary='The origin is on the wall behind the dial centre. The unlettered winding holes and all the numerals are on one painted face. The pendulum runs in the lower case.')
