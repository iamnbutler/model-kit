"""A shopfront in two interchangeable bays. Floor-level, back of frame Z = 0.
The two clear apertures fill 5.84 m of the 6.48 m terrace module.
"""
from mesh import *
from colors import *
from plaster import enamel_strip,field
from surfaces import inset,board
from mortar import paste,grit,white
from build import part
from projectors import rebate
from finish import Pixels
import random

@lru_cache(None)
def frontpaint():
    p=Paint(512,256,ss=3)
    rng=random.Random(8532)
    r=rng.uniform
    # Fish scales are individual painted fired tiles, with glaze pooling at
    # the lower edge. Stagger neighbouring runs by half a tile on both axes.
    a=Paint(254,128,ss=4,bg='173840')
    for j in range(-1,9):
        for i in range(-1,10):
            x=15.875+i*31.75-(j%2)*15.875
            y=j*16+1
            c=tint(rng.choice(['2b5956','25524d','28585c','285653','335d51','2a6158']),r(.885,1.05))
            ps=[(x-15.72,y+24),(x-15.72,y+15.2)]+[(x-15.72*cos(t),y+15.2-14.94*sin(t)) for t in np.linspace(.12,pi-.12,12)]+[(x+15.72,y+15.2),(x+15.72,y+30)]
            a.poly(ps,c)
            a.line(ps[1:-1],tint(c,.48),2.51)
            a.line(ps[1:-1],tint('d1b272',r(.73,1.06)),.7)
            a.line([(u,v+1.4) for u,v in ps[3:8]],tint(c,1.61),.64)
            for _ in range(14):
                u=x+r(-12,12);v=y+5+r(1,10)
                a.oval((u-.58,v-.25,u+.67,v+.39),tint(c,r(.66,1.59)))
            if rng.random()<.11:a.line([(x-4,y+2),(x-2,y+7),(x-4,y+11),(x-3,y+16)],'28352f',.37)
    im=a.im.resize((254,128),Image.Resampling.LANCZOS)
    k=1+.025*field(128,254,np.random.default_rng(17))
    paste(p,Image.fromarray(np.clip(np.array(im)*k[:,:,None],0,255).astype('uint8')),14,6)
    enamel_strip(p,5,141,263,29,'142d30','215751','709075',rng)
    enamel_strip(p,5,173,263,31,'543329','8a5437','ba8957',rng)
    board(p,(4,208,263,44),'855739',rng,knots=2)
    inset(p,(276,3,115,208),'214940','af8b48',1)
    inset(p,(394,4,113,154),'274f48','bb924d',1)
    grit(p,(395,164,114,47),('85735f','c2aa84'),47)
    # Fanlight in old reeded glass, led in brass.
    p.grad((276,217,511,255),'855840','f2c06b')
    for i in range(49):
        x=277+i*4.8
        p.line([(x,217),(x,255)],'f7d780',r(.33,.94))
        p.line([(x+1.5,217),(x+1.5,255)],'955735',r(.48,1.17))
    for i in range(-2,9):
        x=277+i*33
        for sign in [-1,1]:
            pts=[(x+sign*j,255-2.2*j) for j in range(18) if 275<x+sign*j<511]
            if len(pts)>1:p.line(pts,'633f2a',1.1)
    return p

def wood(m,at,size,trim='jade',skip='',sides=None,shade=1,**kw):
    x,y,w,h={'jade':(7,142,256,26),'oak':(7,175,256,26),'board':(6,210,257,39),
             'stone':(397,165,109,43)}[trim]
    c={'jade':'254940','oak':'855539','stone':'a48f74','board':'815333'}[trim]
    uvs={};tones={}
    for k,a,b in [('X',2,1),('x',2,1),('Y',0,2),('y',0,2),('Z',0,1),('z',0,1)]:
        if k in skip or (sides and k not in sides):continue
        f=max(size[a],size[b])/min(size[a],size[b])
        uvs[k]=pts=uvbox(x,y,min(w,h*f),h)
        if size[a]<size[b]:uvs[k]=pts[1:]+pts[:1]
        tones[k]=tint(white,shade)
    m.box(at,size,tint(c,shade),uvs=uvs,tones=tones,skip=skip,**kw)

across=4.36
centre=-.74
span=4.08
lights=8
step=span/lights
def lights_at():
    return [centre+(i+.5)*step-span/2 for i in range(lights)]
def display(far=False):
    m=Mesh(paint=frontpaint(),ao=.127,rough=.517)
    # Lower solid bulkhead, within the standard head and jambs.
    for k in (-1,1):
        wood(m,(k*2.11,1.4,-.088),(.14,2.8,.278),'oak',skip='Yy')
        if not far:
            wood(m,(k*2.112,1.41,.071),(.089,2.712,.04),'jade',skip='z')
            wood(m,(k*2.109,.127,.082),(.134,.254,.082),'stone',skip='zy')
    wood(m,(0,.061,-.072),(span,.122,.264),'oak',skip='Xxy')
    wood(m,(0,.806,-.173),(span,.102,.568),'board',skip='Xx')
    # One 2.04 m repeat on each side. Match half-tiles at the central join.
    wood(m,(0,.4385,-.091),(span,.633,.217),'board',skip='XYyxZ')
    for d in (-1,1):
        m.plane(V(d*span*.25,.4385,.0175),span*.5,.633,white,Z,X,uvbox(14,6,254,128))
    wood(m,(0,2.731,-.084),(span,.138,.274),'oak',skip='XxY')
    if not far:
        wood(m,(0,.144,.033),(span,.042,.034),'jade',skip='Xxz')
        wood(m,(0,.76,.049),(span,.045,.079),'jade',skip='Xxz')
        wood(m,(0,2.674,.056),(span,.036,.055),'jade',skip='Xxz')
        m.box((0,.821,.112),(span,.012,.006),'c89f5e',skip='zXx')
    # The clear lights have their own inside and outside arrises. A brighter
    # transverse bar holds the row of small square lights above head height.
    for i in range(lights+1):
        x=-span/2+i*step
        if i==0 or i==lights:x+=.027 if i==0 else -.027
        thick=.054 if i%4==0 else .042
        wood(m,(x,1.7595,-.021),(thick,1.805,.092),'jade',skip='Yy')
        if not far:
            m.box((x-.007,1.758,.027),(.009,1.795,.006),'b38c4e',skip='zyY')
    wood(m,(0,2.209,-.019),(span,.064,.121),'jade',skip='xX')
    if not far:
        wood(m,(0,.885,-.017),(span,.056,.112),'jade',skip='xXy')
        wood(m,(0,2.647,-.028),(span,.041,.13),'jade',skip='xXY')
    return m

def simple_display():
    # All bars are opaque flat strips, kept in front of the backing artwork.
    p=frontpaint().image().convert('RGB').resize((256,128),Image.Resampling.LANCZOS).quantize(128,dither=Image.Dither.NONE)
    m=Mesh(paint=Pixels(p),rough=.572)
    for s in (-1,1):
        m.plane(V(s*2.11,1.4,0),.14,2.8,walnut)
        m.plane(V(s*span*.25,.419,0),span*.5,.678,white,uv=uvbox(7,3,127,64))
    for y,h in [(.043,.086),(.809,.107),(2.731,.138)]:
        m.plane(V(0,y,.009),span,h,oak if y>.78 else walnut)
    for i in range(9):
        x=-span/2+i*step
        m.plane(V(x,1.758,.003),.053,1.808,'344a3b')
    m.plane(V(0,2.209,.016),span,.054,'2a4436')
    for f in m.faces:
        if (f[2]==6).all():f[2][:]=2
    return m
leaf_axis=V(-.587,0,.151)
def door(opened=0,move=False,far=False):
    m=Mesh(paint=frontpaint(),ao=.103,rough=.59)
    # Door on offset hinges folds past the jamb and rests outside the glazing.
    for s in (-1,1):
        x=.672*s
        wood(m,(x,1.4,-.079),(.136,2.8,.276),'oak',skip='yY')
        wood(m,(x,1.351,.07),(.083,2.7,.022),'jade',skip='yYz')
        wood(m,(s*.602,1.123,-.124),(.061,2.23,.072),'jade',skip='yY')
    for y,h,c in [(2.259,.108,'jade'),(2.734,.132,'oak')]:
        wood(m,(0,y,-.082),(1.208,h,.295),c,skip='xX')
    m.box((0,2.4905,-.066),(1.208,.355,.092),'80573e',uvs={s:uvbox(279,218,229,35) for s in 'zZ'},tones={s:white for s in 'zZ'},skip='xXyY')
    for x in (-.196,.196):
        wood(m,(x,2.4905,-.057),(.025,.355,.132),'jade',skip='yY')
    wood(m,(0,.0115,-.041),(1.208,.023,.341),'oak',skip='xXy')
    if not far:
        for y in (.249,1.103,1.988):
            m.box((-.64,y,.104),(.051,.156,.049),bronze,skip='z')
            for b in (-1,1):
                m.box((-.616,y+.054*b,.141),(.062,.042,.043),brass)
            m.cylinder(leaf_axis+Y*(y-.086),leaf_axis+Y*(y+.086),.016,brass,7)
    # Main leaf and the inner and outer grips.
    leaf=Mesh()
    for x in (-.528,.528):
        wood(leaf,(x,1.114,0),(.122,2.158,.083),'jade')
    for y,h in [(.135,.2),(.998,.14),(2.13,.126)]:
        wood(leaf,(0,y,0),(.934,h,.077),'jade',skip='xX')
    wood(leaf,(0,1.15,.001),(.094,1.832,.071),'jade',skip='yY')
    for x in (-.257,.257):
        for y,h,pts in [(.5815,.693,uvbox(396,7,109,148)),(1.5675,.999,uvbox(278,5,111,204))]:
            leaf.box((x,y,0),(.42,h,.043),bottle,skip='xXyY',uvs={s:pts for s in 'Zz'},tones={s:white for s in 'Zz'})
    leaf.box((0,.117,.044),(1.114,.126,.018),'896238',skip='z')
    leaf.box((0,1,.048),(.338,.076,.016),'c2944f',skip='z')
    leaf.box((0,.997,.058),(.293,.048,.011),'654635',skip='z')
    if not far:
        for s in (-1,1):
            x=.521;y=1.01
            leaf.box((x,.951,.046*s),(.073,.215,.013),bronze)
            leaf.lathe(V(x,y,.046*s),[(.031,.007,brass),(.015,.031,bronze),(.042,.057,gold),(.034,.083,brass),(.014,.094,gilt)],
                       7,brass,axis=Z*s,smooth=True,caps=(False,True))
            leaf.cylinder((x,.904,.053*s),(x,.904,.057*s),.011,ink,6,caps=(False,True))
        for y in (.249,1.103,1.988):
            leaf.box((-.573,y,.094),(.027,.056,.106),brass,skip='z')
    if move:
        m.joint(len(m.faces),'Street door',leaf_axis,
            [(t,-a,0,0) for t,a in [(0,0),(.38,0),(.61,4),(.81,19),(1.375,89),(1.85,143),
              (2.08,166),(2.34,177.5),(2.6,176.5),(4.52,176.5),(4.82,169),(5.23,139),
              (6.11,45),(6.44,13),(6.7,2),(6.94,0),(8,0)]])
    R=rot(-opened)
    m.put(leaf,leaf_axis-R@leaf_axis,R)
    return m

def make(add):
    add('scale-shopfront','Shop window with scale tiles','Architecture','street shop window storefront tile glazed green ceramic terrace facade mullion muntin',
        'Eight clear lights over scalloped green tiles. Set the rear of the frame on the shop opening at floor height. The timber shelf is 85.7 cm high.',
        display,(24,14),states=[('distant','Distant','Keep the cadence and tiled bulkhead without the fine beading.',simple_display)])
    add('foldback','Broad folding shop door','Architecture','door opening swinging shop street exterior panelling brass letterbox transom timber animated',
        'A panelled 1.48 m entrance bay with a brass letter plate, reeded fanlight and offset hinges. Its companion display fits to the left.',
        door,(-24,13),base=('shut','Closed'),states=[
            ('open','Folded back','The leaf folds against the adjoining frontage, leaving the entrance clear.',lambda:door(176.5)),
            ('swing','Open and close','An eight-second loop with the outer leaf held open for customers.',lambda:door(move=True)),
            ('distant','Distant','Closed. Brass grips and letter plate painted into the shallow recess.',
                lambda:rebate(door(),(-.74,0,.74,2.8),[(-.74,0),(-.625,.039),(-.584,.012),(.584,.012),(.625,.039),(.74,0)],(96,160)))])
