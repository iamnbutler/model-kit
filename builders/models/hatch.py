"""A side serving window. Tailor the shutter to a pair of locking pivots."""
from mesh import *
from ovenpaint import sheaf,bakery
from colors import *
from sideyard import bay
from mortar import paste,render,white
from surfaces import board
from build import part
from projectors import rebate
from finish import Pixels
from jambs import close
import random

hinge=V(0,2.261,.134)
theta=78
shelf=.893

@lru_cache(None)
def paint():
    p=Paint(512,256)
    paste(p,render(240,236,127),14,14)
    # Narrower stock, for one counter behind the shutter.
    a,b=bakery()
    box=(155,80,383,287)
    paste(p,a.crop(box).resize((126,117),Image.Resampling.LANCZOS),260,5)
    p.light=Paint(512,256,bg='000000',ss=1)
    paste(p.light,b.crop(box).resize((126,117),Image.Resampling.LANCZOS),260,5)
    # Painted outside of the old boarded shutter. Twin battens inside.
    q=random.Random(333)
    for j in range(8):
        c=q.choice(['742b30','792b2a','6a2429','813732'])
        y=7+j*14
        board(p,(392,y,114,14),c,q,1)
        p.line([(392,y+.1),(505,y+.1)],'3a2430',1.9)
        p.line([(392,y+1.5),(506,y+1.5)],'af5944',.86)
    sheaf(p,449,63,1.51)
    for j in range(4):board(p,(261,131+j*31,246,27),['5e3329','782b2f','b17948','824432'][j],q,2,True)
    return p

def booth(ang=theta,stock=True,move=False):
    m=Mesh(paint=paint(),glow=(.91,.636,.411),rough=.724,ao=.126)
    bay(m,1.56,.804,2.297)
    def oak(m,x,y,z,w,h,d,style=0,skip=''):
        uv=uvbox(263,133+31*style,241,22)
        if h>w:uv=uv[1:]+uv[:1]
        m.box((x,y,z),(w,h,d),'56362c',uvs={s:uv for s in 'ZzYy'},
              tones={'Z':white,'z':'f2c79b','Y':white,'y':'c1aa95'},skip=skip)
    for s in (-1,1):
        oak(m,.748*s,1.574,-.055,.064,1.448,.206,1,skip='yY')
        oak(m,.798*s,1.582,.036,.07,1.48,.071,0,'zyY')
        oak(m,.649*s,.684,.057,.098,.24,.112,0,'Yz')
        m.beam((s*.649,.561,.075),(s*.649,.807,.363),.083,.076,'63372b',ref=X,skip='zZ')
        # Heavy cheeks hold a pair of positive stops.
        m.box((.886*s,2.26,.081),(.086,.157,.162),iron,skip='z')
        m.cylinder(V(.831*s,2.261,.134),V(.94*s,2.261,.134),.034,brass,8)
    oak(m,0,2.32,-.024,1.701,.126,.199,0)
    oak(m,0,2.401,.064,1.799,.043,.132,2)
    oak(m,0,(.804+shelf)*.5,.092,1.847,shelf-.804,.691,2)
    m.box((0,.835,.438),(1.841,.018,.009),brass,skip='z')
    if stock:
        m.box((0,1.58,-.163),(1.439,1.38,.038),'754932',
              uvs={'Z':uvbox(260,5,126,117)},tones={'Z':white},skip='XxyY')
    leaf=Mesh()
    # Pivot sleeves turn inside the fixed cheeks. The shutter has a dark
    # edge with an ochre drip channel that catches the light when raised.
    leaf.cylinder(hinge-X*.83,hinge+X*.83,.025,iron,7)
    leaf.box((0,1.579,.134),(1.644,1.326,.061),bark,uvs={'Z':uvbox(392,7,114,112),'z':uvbox(263,164,238,23)},tones={'Z':white,'z':white})
    for s in (-1,1):
        oak(leaf,.713*s,1.566,.098,.092,1.218,.024,0,'Z')
        leaf.box((s*.564,2.117,.177),(.059,.286,.027),iron,skip='z')
        leaf.cylinder(V(.564*s,2.261,.134)-X*.049,V(.564*s,2.261,.134)+X*.049,.033,'3e3841',6)
    oak(leaf,0,.945,.178,1.645,.047,.029,2,'z')
    if move:
        m.joint(len(m.faces),'Shutter',hinge,
            [(t,0,-a,0) for t,a in [(0,0),(.81,0),(1,6),(1.63,57),(2.05,76.5),(2.198,78),(5.97,78),(6.11,74),(6.58,37),(6.94,5),(7.16,0),(8,0)]])
    R=rot(-ang,X)
    if ang<100:m.put(leaf,hinge-R@hinge,R)
    if not stock:
        m.paint=Pixels(paint().image().convert('RGB'))
        m.paint.pixels.paste((126,93,58),(259,1,388,124))
        m.paint.pixels=m.paint.pixels.quantize(156,dither=Image.Dither.NONE)
        m.glow=None
    return m

def far():
    line=[(-1,0),(-.825,0),(-.721,-.117),(.721,-.117),(.825,0),(1,0)]
    m=close(rebate(booth(100),(-1,0,1,2.8),line,(98,136)),line,0,2.8)
    p=Paint(176,144,ss=1)
    p.light=Paint(176,144,ss=1,bg='000000')
    for a,b in [(p,m.paint),(p.light,m.paint.light)]:
        paste(a,b.image().convert('RGB'),0,4,pad=2)
    img=paint().image().convert('RGB').crop((392,7,506,119)).resize((64,58),Image.Resampling.LANCZOS)
    paste(p,img,106,7,pad=3)
    for f in m.faces:f[2][:]+=V(0,4)
    # Keep the salient canopy overhang and shelf at their original level.
    p.fill((108,80,124,98),white)
    m.paint=p
    A=hinge
    B=A+rot(-theta,X)@V(0,-1.345,0)
    m.face([B-X*.823,B+X*.823,A+X*.823,A-X*.823],white,Y,uvbox(106,7,64,58))
    m.face([B-X*.823,B+X*.823,A+X*.823,A-X*.823],walnut,-Y,[(112,86)]*4)
    m.face([B-X*.823,B+X*.823,B+X*.823-Y*.045,B-X*.823-Y*.045],brass,Z,[(112,86)]*4)
    m.plane(V(0,shelf,.212),1.844,.449,oak,Y,uv=[(112,86)]*4)
    m.plane(V(0,shelf-.043,.436),1.844,.086,walnut,Z,uv=[(112,86)]*4)
    return m

def make(add):
    add('bread-hatch','Serving window with lifting shutter','Architecture','hatch back lane alley bakery counter shutter serving window cafe bread food door side service animated',
        'Fits a 2 m bay. The locking flap becomes a canopy. Counter height 893 mm above the shop floor, projecting 437 mm into the lane.',
        booth,(-30,9),base=('trading','Open for trade'),states=[
          ('clear','Clear passage','Street and room meet at the counter. No painted stock.',lambda:booth(stock=False)),
          ('shut','Shut','Counter empty and shutter down.',lambda:booth(0,False)),
          ('raise','Raise and lower','Open the shutter over a lit serving window in eight seconds.',lambda:booth(0,True,True)),
          ('distant','Distant','The tilted canopy over a painted recess.',far)])
