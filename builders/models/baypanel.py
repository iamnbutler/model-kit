"""Canted shopfront or open display. The canted footprint is mitred at each
step of the cornice. A pair flanks a central 1.44 m door, on a 5.84 m run.
"""
from ovenpaint import *
from build import part
from projectors import project,rebate
from finish import Pixels

def rail(m,at,w,h,d,grain=0,skip='z',shade=1.,**kw):
    uv=uvbox(327,352+38*grain,174,27)
    if h>w:uv=uv[1:]+uv[:1]
    col=['5d202b','5b382c','8b5835','38222c'][grain]
    m.box(at,(w,h,d),tint(col,shade),skip=skip,uvs={'Z':uv},tones={'Z':tint(white,shade),'Y':tint(col,1.135)},**kw)

def glasscase(lit=True,open=False):
    m=Mesh(ao=.105,rough=.545,paint=oven(lit),glow=(.922,.795,.57) if lit else None)
    # Rectangular carcass at the wall line. Return the two jambs right to
    # the inner face, with a shallow tongue to engage the reveals.
    for s in (-1,1):
        rail(m,(1.039*s,1.4,-.094),.122,2.8,.266,1,skip='')
        rail(m,(1.039*s,1.367,.056),.086,2.694,.034,0)
        rail(m,(1.039*s,.19,.094),.115,.38,.051,3,skip='yz')
        rail(m,(1.039*s,2.526,.085),.121,.132,.046,2)
        rail(m,(1.039*s,1.384,.075),.015,1.993,.005,2)
    rail(m,(0,2.702,-.087),1.956,.196,.274,1,skip='Xxy')
    rail(m,(0,2.667,.067),1.956,.113,.034,0,skip='zXx')
    rail(m,(0,2.704,.086),1.954,.011,.008,2,skip='zXx')
    # A profile strip keeps all the mitres flush from below and above.
    # Offsets are measured along the facade normals.
    def points(y,o=0):
        x=.614+.441*o
        return [V(-.978,y,o),V(-x,y,.434+o),V(x,y,.434+o),V(.978,y,o)]
    def moulding(y1,y2,o1,o2,style,shade=1.):
        a=points(y1,o1)
        b=points(y2,o2)
        for k in range(3):
            p=[a[k],a[k+1],b[k+1],b[k]]
            if style=='inset':uv=uvbox(8,352,170,142) if k==1 else uvbox(189,353,120,138)
            elif style=='glass':
                u=[16,132,378,494]
                uv=uvbox(u[k],8,u[k+1]-u[k],327)
            else:uv=uvbox(327,352+38*style,174,27)
            m.face(p,tint(white,shade),uv=uv)
    def wedge(y,o,h,c,sg):
        # Back edge of each sill is just inside the wall. Include a thin
        # rectangle behind the two splayed panels for visible open reveals.
        p=points(y,o)
        v=[V(.978,y,-h),V(-.978,y,-h)]
        m.face(p,c,sg*Y)
        m.face([p[3],*v,p[0]],c,sg*Y)
    skirt=[(0,.001,3),(.096,.013,1),(.117,-.012,0),(.158,-.012,0),
           (.181,-.034,'inset'),(.663,-.034,0),(.689,-.012,0),(.735,-.012,1),
           (.749,.041,0),(.816,.041,2),(.837,.02,1),(.851,-.021,'glass')]
    top=[(2.482,-.021,1),(2.495,.021,0),(2.544,.021,2),(2.559,.064,0),
         (2.591,.064,1),(2.604,-.023,None)]
    for (y,o,st),(h,t,b) in zip(skirt+top,(skirt+top)[1:]):
        if st=='glass' and open:continue
        moulding(y,h,o,t,st)
    wedge(0,.001,.227,'392931',-1)
    wedge(2.604,-.023,.227,'604235',1)
    # Glass panels have a mahogany interior. Open displays instead have
    # a real sill and a ceiling ready for individual contents.
    if open:
        wedge(.851,-.021,.227,'aa7446',1)
        wedge(2.482,-.021,.227,'6b3b2f',-1)
    for y,h in [(0,.851),(2.482,2.604)] if open else [(0,2.604)]:
        m.plane(V(0,(y+h)*.5,-.227),1.956,h-y,'613d2e',-Z,uv=uvbox(326,390,175,27))
    # Narrow uprights and transom. Behind the bands is the one-piece
    # painting, kept continuous even through the shadow of a glazing bar.
    for s in (-1,1):
        rail(m,(.614*s,1.666,.422),.075,1.648,.086,1,'yY',R=rot(s*23.16))
        rail(m,(.614*s,1.672,.465),.017,1.641,.011,2,'yYz',R=rot(s*23.16))
        rail(m,(.205*s,1.667,.414),.037,1.631,.061,0,'yY')
        rail(m,(.944*s,1.666,.028),.064,1.636,.121,1,'Yy',R=rot(s*25.1))
    # Raised narrow rail across the three panes of the light.
    for y,h,o,st in [(2.216,.048,.027,1),(.878,.044,.019,0),(2.461,.041,.018,0)]:
        moulding(y-h/2,y+h/2,o,o,st)
        moulding(y+h/2,y+h/2,o,-.023,2)
        moulding(y-h/2,y-h/2,-.023,o,3)
        if open:
            a=points(y-h/2,-.023)
            b=points(y+h/2,-.023)
            for k in range(3):m.face([a[k],b[k],b[k+1],a[k+1]],earth)
    if open:
        im=m.paint.image().convert('RGB').crop((0,336,512,512))
        # The clear version never ships the painting it replaces.
        im.paste((255,255,255),(0,0,13,12))
        m.paint=Pixels(im)
        for f in m.faces:
            if f[2].min(axis=0)[1]>337:f[2][:,1]-=336
    return m

def far(lit=True):
    src=glasscase(lit)
    p=project(src,(-1.1,0,1.1,2.8),(132,168),q=3)
    m=Mesh(paint=p,rough=.627,glow=src.glow)
    line=[(-1.1,0),(-.978,0),(-.615,.437),(.615,.437),(.978,0),(1.1,0)]
    for (a,b),(x,z) in zip(line,line[1:]):
        m.face([(a,0,b),(x,0,z),(x,2.55,z),(a,2.55,b)],white,uv=uvbox(66+a*60,15,(x-a)*60,153))
    for y,s in [(0,-1),(2.55,1)]:
        m.face([(x,y,z) for x,z in line[1:-1]],'6b3f31',s*Y,uv=[(2,3)]*4)
    m.plane(V(0,2.675,0),2.2,.25,white,uv=uvbox(0,0,132,15))
    return m

def make(add):
    add('bun-window','Canted bakery window','Architecture','shopfront bakery canted bay shop window loaf bread baguettes currants buns croissants brass gilded wheat sugar front display glazed',
        'An angled display with a striped valance and painted shelves. One projecting 2.2 m bay. Two fit at X ±1.82 m beside a central 1.44 m door.',
        glasscase,(23,10),base=('lit','Evening'),states=[
        ('day','Daylight','Cool daylight over the loaves.',lambda:glasscase(False)),
        ('clear','Open display','Open lights and a bare sill at 851 mm for your own stock.',lambda:glasscase(False,True)),
        ('distant','Distant evening','Lit bay, with real sloping sides.',far),
        ('distant-day','Distant daylight','Sunlit bay without an emission map.',lambda:far(False))])
