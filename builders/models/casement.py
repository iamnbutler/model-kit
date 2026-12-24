"""A pair of outward-opening casements in an old oak frame.
Seated on the lower edge of the sill. Positive Z is the room side.
"""
from fittings import *
from blown import Light
from brassing import Antique,slotted
from pinework import plank,aged
from closework import stock,oak
from build import part
WIDTH=1.824
HIGH=1.896
SILL=.068
CASING=.065
POST=.038
STOP=.058
OUTER=WIDTH/2.-CASING
BOTTOM=SILL+.008
TOP=HIGH-.067
SIDE=OUTER-.003
IN=.043
STILE=.048
GLASS=IN+STILE,SIDE-STILE,BOTTOM+.062,TOP-.052
DX=(GLASS[1]-GLASS[0])/3
DY=(GLASS[3]-GLASS[2])/4
BAR=.021
PINX=OUTER-.0016
PINZ=-.0415
STATIONS=(.316,HIGH-.294)
HANDLE=.943
HW=.0775
HZ=.06991
CROWN='daaf89'
BODY='c5a58b'
GOLDEN='ddac72'
BRASS='c88b4e'
BLACK='5f4636'
IRON='654835'
SLIP='99806c'
PERIOD=8.75
ANGLE=78.
MATERIALS=['Saw marks','Burnished brass','Glass']
@lru_cache
def texture(lev):
    a=oak()
    n=[320,192,64][lev]
    maps=[]
    for j,m in enumerate(a):
        if j==1 and lev>0 or j==2 and lev>0:
            maps.append(None)
            continue
        r=m.convert('RGB').resize((n if j==0 else 224 if j==1 else n//2,)*2,Image.Resampling.LANCZOS)
        maps.append(r.quantize(126 if j!=2 else 48,dither=Image.Dither.NONE))
    return tuple(maps)
def timber(lev=0):
    m=stock(texture(lev))
    m.ao=[.064,.046,0][lev]
    # Longer strokes for the grain of the main stiles.
    m.tile*=1.142
    return m
def bases(lev):
    return {MATERIALS[0]:lambda:timber(lev),MATERIALS[1]:Antique,
            MATERIALS[2]:lambda:Light(bool(lev))}
def handle(s):return V(s*HW,HANDLE,HZ)
def jamb(s):return V(s*PINX,0,PINZ)
def rail(m,lev,at,dims,colour=BODY,chamfer=.0021,skip='',phase=0):
    q=V(*at);sx,sy,sz=dims
    axis=int(sy>sx)
    uv=V(.174*(q[0]+q[1]*.128)+phase,.156*(q[1]+q[2]*1.813))
    plank(m,q,dims,color=colour,axis=axis,phase=uv,radius=chamfer if not lev else 0,skip=skip)
def frame(rows,lev):
    w,b,g=rows.values()
    rail(w,lev,(0,SILL*.5,0),(WIDTH,SILL,[.421,.421,.226][lev]),CROWN,.0041)
    top=HIGH-.062
    rail(w,lev,(0,HIGH-.031,0),(WIDTH,.062,.119),SLIP,.0024)
    for i in [-1,0,1]:
        x=i*(OUTER+.5*CASING)
        wid=CASING if i else 2*POST
        rail(w,lev,(x,(SILL+top)*.5,.014),(wid,top-SILL,.089),'baa694' if i else BODY,.0033,'xX')
    if lev<2:
        # Room-side stops. Keep clear of the sweep of the catches.
        for s in [-1,1]:
            h=top-SILL
            x=s*(OUTER-.0115)
            mid=(top+SILL)*.5
            for t in [x,s*(POST+.0078)]:
                rail(w,lev,(t,mid,.038),(.023 if t==x else .0156,h,.022),CROWN,.0012,'xX')
            a=POST+.0156
            d=OUTER-.023-a
            for y in [SILL+.011,top-.011]:
                rail(w,lev,(s*(a+d*.5),y,.038),(d,.022,.022),GOLDEN,.0017,'xX')
        if not lev:
            rail(w,lev,(0,.052,.2145),(WIDTH-.004,.012,.008),'bf9976',.0014)
            rail(w,lev,(0,.009,-.2135),(WIDTH-.002,.013,.006),'7b6a61',.001)
            rail(w,lev,(0,top+.012,.064),(WIDTH-.005,.016,.009),BODY,.002)
    if lev==0:
        for s in [-1,1]:
            # The paired catches bear directly against this strike.
            b.box(V(s*.0235,HANDLE,.0602),(.025,.073,.0034),IRON,b=.00137)
            for t in [-1,1]:
                screw(b,V(s*.024,HANDLE+t*.027,.06193),Z,.00266)
            for k in STATIONS:knuckles(b,s,k,True)
def screw(m,pt,out,r):
    slotted(m,pt,out,r)
def knuckles(b,s,y,fixed):
    h=jamb(s)+y*Y
    u=s*X
    z=-Z
    if fixed:
        b.box(h+u*.019+Z*.0095,V(.034,.086,.003),IRON)
        for t in [-1,1]:
            a,c=sorted([.021*t,.042*t])
            b.cylinder(h+Y*a,h+Y*c,.00741,BLACK,6,caps=True)
            # A short portion of the pin shows in the running clearance.
            a,c=sorted([.02074*t,.021*t])
            b.cylinder(h+Y*a,h+Y*c,.00485,IRON,5,caps=(t>0,t<0))
            b.box(h+u*.0088+Y*t*.0315+Z*.00625,V(.0108,.016,.0047),BLACK)
            screw(b,h+.025*u+.026*t*Y+.00788*Z,z,.00387)
        b.cylinder(h+.042*Y,h+.0461*Y,(.00721,.005),BRASS,6,caps=(False,True))
        b.cylinder(h-.0461*Y,h-.042*Y,(.005,.00721),BRASS,6,caps=(True,False))
    else:
        b.cylinder(h-.0207*Y,h+.0207*Y,.00741,BRASS,6)
        b.box(h-.023*u+.0169*Z,V(.042,.039,.0032),IRON)
        b.box(h-.006*u+.0099*Z,V(.0032,.036,.014),BLACK)
        for t in [-1,1]:screw(b,h-.032*u+.0101*t*Y+.01529*Z,z,.00268)
def leaf(rows,s,lev=0):
    w,b,g=rows.values()
    h=TOP-BOTTOM
    x0,x1,y0,y1=GLASS
    center=s*(IN+SIDE)*.5
    width=x1-x0
    # Wide rails and stiles stand a little proud of the glazing bars.
    for x in [IN+.5*STILE,SIDE-.5*STILE]:
        rail(w,lev,(s*x,(TOP+BOTTOM)*.5,0),(STILE,h,.046),GOLDEN,.00265)
    for a,c in [(BOTTOM+.00031,y0),(y1,TOP-.00031)]:
        rail(w,lev,(center,(a+c)*.5,0),(width,c-a,.046),BODY,.00237,'xX')
    # Narrow through-tenons above and below the transoms.
    for i in range(1,3):
        x=s*(x0+i*DX)
        if lev==2:
            w.plane(V(x,(y1+y0)*.5,.012),BAR,y1-y0,'d7af89')
        else:
            rail(w,lev,(x,(y1+y0)*.5,0),(BAR,y1-y0,.033),'dfc8b6',.00154,'xX',phase=i*.087)
            if not lev:
                for t in [1,-1]:
                    rail(w,lev,(x,(y1+y0)*.5,t*.0174),(.007,y1-y0,.0018),CROWN,.00048,'xX',.17)
    for j in range(1,4):
        y=y0+j*DY
        for i in range(3):
            a=x0+i*DX+(.5*BAR if i else 0)
            c=x0+(i+1)*DX-(.5*BAR if i!=2 else 0)
            x=s*(a+c)*.5
            if lev==2:w.plane(V(x,y,.012),c-a,BAR,'d5b592')
            else:rail(w,lev,(x,y,0),(c-a,BAR,.032),'dbbb9f',.00166,'xX')
    if not lev:
        for j in range(4):
            a=y0+j*DY+(.5*BAR if j else 0)
            c=y0+(j+1)*DY-(.5*BAR if j!=3 else 0)
            for i in range(3):
                l=x0+i*DX+(.5*BAR if i else 0)
                r=x0+(i+1)*DX-(.5*BAR if i!=2 else 0)
                g.sheet(V(s*.5*(l+r),.5*(a+c),0),r-l,c-a,(.0487*j+.093*i+.016*s,.12*j-.139*i))
        for y in STATIONS:knuckles(b,s,y,False)
        # Rose plate and fixed spindle, on the same side as the lock.
        mid=V(s*HW,HANDLE,.023)
        b.box(mid+.0014*Z,(.027,.084,.0028),BRASS,b=.00118)
        for t in [-1,1]:screw(b,mid+.0326*t*Y+.00281*Z,Z,.00345)
        b.cylinder(mid+.0028*Z,mid+.0084*Z,(.0137,.0122),BRASS,10,smooth=True,caps=(False,True))
        b.cylinder(mid+.0084*Z,mid+(HZ-.023-.00487)*Z,.00674,BLACK,8,caps=False)
    else:
        g.sheet(V(center,(y1+y0)*.5,0),width,y1-y0)
        if lev==1:
            w.box(V(s*HW,HANDLE,.044),(.012,.017,.043),'d1b9a4',skip='z')
def turn(rows,s,lev=0):
    # Local coordinates are on the spindle. When released, the lift
    # points away from the meeting stile and the hook points straight down.
    w,b,g=rows.values()
    a=handle(s)
    if lev:
        w.box(a-.038*Y+.0045*Z,(.014,.094,.014),'edd2ac')
        return
    b.cylinder(a-.00483*Z,a+.0094*Z,(.0121,.0117),BRASS,10,smooth=True)
    b.box(a-s*.0297*X-Z*.00037,(.043,.012,.008),BRASS,b=.0012)
    b.box(a-s*.049*X-Z*.0008,(.011,.026,.0078),BRASS,b=.0012)
    b.pipe([a+V(s*x,y,z) for x,y,z in [(0,0,.006),(0,-.0187,.0081),(.002,-.032,.0149),
        (.004,-.066,.0218),(.0057,-.086,.0203),(.0057,-.097,.0161),(.0046,-.1005,.0156)]],
        [.0074,.0068,.00745,.0093,.0117,.0086,.00271],
        [BRASS,'906032',BRASS,'dbac65',BRASS,'ecc48a',BRASS],7,ref=X,smooth=True,caps=(False,True))
def action(s,lever):
    # Release in two phases. The room-side lever is always
    # at right angles to the stile before the casement moves.
    to=.0 if s<0 else 1.927
    if lever:
        now=[(0,0),(.211,0),(.273,11),(.399,75),(.451,90),(2.042,90)]
    else:
        now=[(0,0),(.494,0),(.561,1.289),(.699,9.701),(1.19,61.5),
             (1.357,73.201),(1.521,77.12),(1.623,ANGLE),(2.042,ANGLE)]
    turns=[(t+to,x) for t,x in now]
    if to:turns.insert(0,(0,0))
    turns+=list((PERIOD-t,x) for t,x in reversed(turns))
    return [(time,0,0,s*x) if lever else (time,-s*x,0,0) for time,x in turns]
def model(lev=0,state='left'):
    kit=Mechanism(bases(lev))
    frame(kit.fixed,lev)
    for s in [-1,1]:
        name='Left' if s<0 else 'Right'
        if state=='swing':
            key=len(kit.bodies)
            leaf(kit.body(name,jamb(s),action(s,False)),s,lev)
            turn(kit.body(name+' handle',handle(s),action(s,True),parent=key),s,lev)
        else:
            opened=state in ['open',name.lower()]
            a=rot(-s*ANGLE if opened else 0)
            parts=kit.blank()
            leaf(parts,s,lev)
            if lev<2:
                catch=kit.blank()
                turn(catch,s,lev)
                r=rot(90*s if opened else 0,Z)
                kit.mount(catch,r,handle(s)-r@handle(s),parts)
            kit.mount(parts,a,jamb(s)-a@jamb(s))
    if lev==2:
        kit.fixed[MATERIALS[0]].both=True
    return kit
def make(add):
    add('oak-casement','Pair of oak casements','Architecture','window casement oak glass wood opening room pane clear brass house workshop lattice mullion light sash',
        'Twelve lights per leaf. The left side opens outward as seen from inside. Use a 1.824 m by 1.896 m opening. Pivot below the sill, centre of the glass line. Handles face +Z.',
        model,(22,8),base=('left','Left open'),states=[
            ('closed','Shut','Both handles point down with the catches over the strike.',lambda:model(state='closed')),
            ('right','Right open','Same frame and glass. Right leaf swept out through 78 degrees.',lambda:model(state='right')),
            ('open','Both open','Both catches released and lights open for a through draught.',lambda:model(state='open')),
            ('swing','Turn the handles','Turn each handle, open the leaves and close them again in reverse order.',lambda:model(state='swing')),
            ('room','Room','Left side open. Plain glass on each side with the bars still in relief.',lambda:model(1)),
            ('room-shut','Room, shut','Both lights closed. Plain glass, all rails and bars retained.',lambda:model(1,'closed')),
            ('distant','Distant','Left side open. The bars are reduced to strips.',lambda:model(2)),
            ('distant-shut','Distant, shut','The closed silhouette and the pattern of the panes.',lambda:model(2,'closed'))],
        summary='Real apertures. Clear glazing in the original frames with a small ripple down the glass. Inside ledge 68 mm above the origin. No reflection image or lights included.')
