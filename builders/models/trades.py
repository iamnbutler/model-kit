"""Canvas valance, iron sign bracket and terracotta trade emblem."""
from mesh import *
from colors import *
from plaster import field
from finish import Pixels
from build import part
import random

@lru_cache(None)
def canvas(stripe=False):
    p=Paint(256,256)
    rng=np.random.default_rng(392)
    x,y=np.meshgrid(np.arange(256),np.arange(256))
    # 7 broad runs across the full width. Two scallops to each sewn panel.
    u=(x-16)/224
    panel=(u*3.5)%1
    v=(y-8)/190
    freq=1+.016*np.sin((x+y*.012)*pi)+.012*np.cos(y*pi*.81)
    seam=1-.18*np.exp(-(np.minimum(panel,1-panel)*51)**2)+.073*np.exp(-((panel-.04)*47)**2)
    fade=.13*(1-np.cos(panel*tau))*.5+.124*v
    base=np.full((256,256,3),rgb('973134'))
    if stripe:
        base[:]=rgb('2a5854')
        base[panel>.55]=rgb('eee0c2')
        base[(panel>.472)&(panel<.507)]=rgb('c59952')
    col=base+(rgb('c98555')-base)*fade[:,:,None]
    wrinkles=(np.sin(u*97+.23*np.sin(v*9))*.029+np.cos(u*207+.19*np.sin(v*10))*.019)*(.38+v**2)
    col*=((freq+field(256,256,rng)*.048+wrinkles)*seam)[:,:,None]
    im=Image.fromarray(np.clip(col,0,255).astype('uint8'))
    p.im.paste(im.resize((768,768),Image.Resampling.BILINEAR))
    p.fill((0,0,11,256),'ffffff')
    for y in [9.1,195,198,203,205]:
        p.line([(12,y),(255,y)],'73422f' if not stripe else '9d7b48',1.13)
        p.line([(12,y+.71),(255,y+.71)],'d99960' if not stripe else 'ebcb84',.64)
    # Two lines of braid along the wavy bottom edge.
    for i in range(7):
        for k in [0,1]:
            pts=[(16+32*(i+t),238+11.5*sin(pi*t)-3.4*k) for t in np.arange(0,1.006,.01)]
            p.line(pts,'572a35',2 if k else 2.58)
            p.line(pts,'c0914d' if k else 'f1c679',.917 if k else 1.21)
    return p
def blind(stripe=False,rolled=False,far=False):
    m=Mesh(paint=canvas(stripe),ao=.048,rough=.887,both=True)
    w=2.24
    col=red if not stripe else bottle
    y=-.323 if not rolled else -.04086
    z=1.32 if not rolled else .13235
    # A shallow catenary with a long lower lip. Solid cast ends are necessary
    # on the rolled state, where the cut of the cloth stays visible below.
    if not rolled:
        coords=[(0,-.014,.092),(.246,-.14,.383),(.5,-.224,.719),(.76,-.287,1.048),(1,y,z)]
        if far:coords=[(0,-.009,-.089),coords[2],coords[-1]]
        for k in [-1,0]:
            for (t,a,b),(u,c,d) in zip(coords,coords[1:]):
                uv=uvbox(16,8+193*t,224,193*(u-t))
                m.face([(k*w,c,d),((k+1)*w,c,d),((k+1)*w,a,b),(k*w,a,b)],'ffffff',Y,uv,smooth='cloth')
    else:
        profile=[(-.005+sin(t)*.061,.083+cos(t)*.061) for t in np.linspace(0,tau,11)]
        for i,((a,b),(c,d)) in enumerate(zip(profile,profile[1:])):
            for k in [-1,0]:
                m.face([(k*w,c,d),((k+1)*w,c,d),((k+1)*w,a,b),(k*w,a,b)],'ffffff',V(0,a+.005,b-.083),
                    uv=uvbox(16,8+18*i,224,18),smooth='roll')
        for s in (-1,1):
            m.face([(s*w,a,b) for a,b in profile[:-1]],col,X*s)
    # The bottom is a silhouette, not a transparency mask.
    n=4 if not far else 3
    for i in range(14):
        def edge(t):
            p=-w+.32*(i+t)
            q=sin(pi*t)
            a=V(p,y,z)
            b=V(p,y-.124-.076*q,z+.031+.019*q)
            u=16+32*(i%7+t)
            return a,b,(u,202),(u,241+11.5*q)
        for j in range(n):
            a,b,u,v=edge(j/n)
            c,d,l,k=edge((j+1)/n)
            m.face([b,d,c,a],['ffffff','ffffff','ebd5b7','ebd5b7'],Z,uv=[v,k,l,u],smooth='cloth')
    # Cast return boxes and two rigid folding arms.
    if far:return m
    for s in [-1,1]:
        x=s*2.143
        m.box((x,-.217,.028),(.074,.486,.056),iron,skip='z')
        m.cylinder((x,-.033,.023),(x,-.033,.139),.039,brass,6)
        m.box((s*2.259,-.002,.077),(.036,.135,.155),walnut,skip='z')
        m.cylinder((s*2.267,0,.075),(s*2.32,0,.075),.039,gold,7,caps=(False,True))
        if not rolled:
            a=V(x,-.40,.044)
            b=V(x,-.37,.734)
            c=V(x,y-.019,z-.026)
            m.beam(a,b,.029,.041,iron,ref=X,skip='Zz')
            m.beam(b,c,.031,.039,'464444',ref=X,skip='Zz')
            m.cylinder(b-.022*X,b+.022*X,.033,bronze,6)
    if not rolled:
        m.cylinder((-2.265,-.008,.075),(2.265,-.008,.075),.058,earth,7,caps=False)
        m.cylinder((-2.252,y-.018,z-.029),(2.252,y-.018,z-.029),.026,'5c3930',6)
    return m

def curl(m,pts,w,c):
    # A little wrought strip with a broad face and narrow return. Retain its
    # thickness in silhouette without paying for a segmented round pipe.
    ps=np.array([V(0,y,z) for z,y in pts])
    last=None
    for i,p in enumerate(ps):
        vec=ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]
        k=w*(1-max(0,(i-len(ps)+5)*.135))
        n=unit(np.cross(vec,X))*k
        a,b=p-n,p+n
        if last is not None:
            u,v=last
            m.face([u,v,b,a],c,X)
            m.face([v+X*.0065,v-X*.0065,b-X*.0065,b+X*.0065],tint(c,1.27),n)
        last=a,b
def coil(z,y,r,t,a,n,ratio=.15):
    return [(z+r*(1-u*(1-ratio))*cos(t+a*u),y+r*(1-u*(1-ratio))*sin(t+a*u)) for u in np.linspace(0,1,n)]

def bracket_far():
    m=Mesh(both=True,rough=.59)
    def strap(y,z,y1,z1,width):
        a=V(0,y,z);b=V(0,y1,z1)
        v=unit(np.cross(b-a,X))*width*.5
        m.face([a-v,a+v,b+v,b-v],iron,X)
        m.face([a+.016*X,a-.016*X,b-.016*X,b+.016*X],iron)
    strap(-.57,.03,.054,.03,.06)
    strap(.007,0,.007,1.357,.046)
    strap(-.51,0,.006,1.056,.033)
    strap(.008,1.341,-.089,1.364,.032)
    return m

def bracket(far=False):
    m=Mesh(ao=.057,rough=.55,metal=.31,both=True)
    m.box((0,-.252,.028),(.102,.697,.056),iron,skip='z')
    m.box((0,.011,.693),(.041,.042,1.29),iron,skip='z')
    m.beam((0,-.516,.048),(0,.001,1.044),.028,.032,'31343b',ref=X,skip='Zz')
    if not far:
        for y in (.032,-.523):
            m.cylinder((0,y,.049),(0,y,.079),.025,brass,6,caps=(False,True))
        curl(m,[(.052,-.47),(.074,-.331),(.111,-.193),(.159,-.111)]+coil(.282,-.175,.137,2.48,-tau*1.08,12),.013,iron)
        curl(m,[(.042,-.149),(.12,-.071),(.195,-.03),(.29,-.022)]+coil(.453,-.119,.115,2.244,-tau,11),.011,iron)
        curl(m,[(.996,-.013),(.871,-.082),(.764,-.118)]+coil(.68,-.065,.072,-.764,-tau,9),.009,'503e34')
        curl(m,[(.071,-.517),(.144,-.48),(.253,-.435)]+coil(.32,-.49,.072,.976,-tau,10),.012,iron)
        curl(m,[(1.313,.012)]+coil(1.331,-.073,.097,pi/2,-tau,11),.019,iron)
    # A mounting lug marks the exact hanging point for any interchangeable sign.
    m.cylinder((-.029,-.026,1.133),(.029,-.026,1.133),.036,bronze,8)
    return m

pin=V(0,-.026,1.133)
def emblem_far():
    # The handle is readable in profile from both directions down the street.
    m=Mesh(both=True,rough=.52)
    for u in [X,Z]:
        m.face([-.014*u-Y*.3,.014*u-Y*.3,.014*u+Y*.015,-.014*u+Y*.015],iron)
    m.lathe(O,[(.099,-.76,'9f5731'),(.186,-.609,'b95135'),(.172,-.509,'b15433'),
             (.09,-.398,'9c4632'),(.139,-.278,'d1844d')],6,brick,smooth=True)
    pts=[(-.083,-.35),(-.208,-.317),(-.235,-.421),(-.134,-.521)]
    for (u,v),(x,y) in zip(pts,pts[1:]):
        a=V(0,v,u);b=V(0,y,x)
        c=V(0,-.411,-.143)
        m.face([a,b,mix(b,c,.39),mix(a,c,.39)],'a45331')
    return m

def emblem(far=False,move=False):
    m=Mesh(ao=.04,rough=.41)
    # Pivot is the lower half of a clevis. Pin runs left-right.
    m.box((0,-.05,0),(.035,.10,.026),iron)
    p=V(0,-.113,0)
    if move:
        m.joint(len(m.faces),'Jug',p,[(t,0,a,0) for t,a in [(0,0),(.3,3.4),(.55,4.3),(.89,1.27),
           (1.12,-2.48),(1.46,-4.77),(1.68,-4.08),(1.98,0),(2.28,3.4),(2.48,3.71),(2.77,2.2),
           (2.97,-.2),(3.23,-2.78),(3.51,-3.58),(3.77,-2.5),(4,0)]])
    m.cylinder((-.037,-.113,0),(.037,-.113,0),.024,brass,6)
    if not far:
        for s in (-1,1):
            m.cylinder(p+X*s*.018,p+X*s*.095-Y*.226,.0085,iron,4,caps=False)
    else:m.cylinder(p,p-Y*.211,.014,iron,4)
    rows=[(.099,-.761,'73372b'),(.182,-.618,'b95135'),(.179,-.516,'c76437'),(.099,-.421,'a14c31'),
          (.103,-.313,'b45337'),(.141,-.278,'cf7946'),(.105,-.278,'8e3e2e'),(.074,-.397,'432938')]
    if not far:rows[1:1]=[(.106,-.733,'d88c46'),(.094,-.713,'81402c')]
    m.lathe(O,rows,7 if far else 12,brick,smooth=True)
    path=[(0,-.353,-.095),(0,-.31,-.181),(0,-.326,-.229),(0,-.412,-.241),
          (0,-.481,-.194),(0,-.50,-.149)]
    if far:path=path[::2]+[path[-1]]
    m.pipe(path,.022,'a45331',4,ref=X,caps=False)
    return m

def make(add):
    add('piped-blind','Scalloped sunblind','Architecture','awning canvas valance red cloth textile street bakery cafe terrace shop shade',
        'Fourteen scallops tipped in gold braid, with hinged iron supports. Mount the winding bar just below the cornice, at Z zero on the wall.',
        blind,(27,12),base=('red','Oxblood'),states=[
          ('rolled','Rolled','Wound up with the braided valance still hanging free.',lambda:blind(rolled=True)),
          ('stripe','Striped','Seven broad runs of cream and green ticking.',lambda:blind(stripe=True)),
          ('distant','Distant','Retain the oxblood silhouette without the ironwork.',lambda:blind(far=True))])
    add('curling-iron','Scrollwork sign bracket','Hardware','hanging sign trade shop bracket wrought iron frontage street',
        'Hand-formed scrolls on a braced cantilever. Hang a trade sign at Z 1.133, Y −0.026 relative to the wall pivot.',bracket,(-67,16),
        states=[('distant','Distant','Only the bar, support and suspension lug remain.',bracket_far)])
    add('jug-emblem','Terracotta jug sign','Signs & decor','pitcher pottery jug trade red clay hanging shop sign animated sway',
        'A fired jug with a scroll handle suspended by two wires. Its origin sits at the mounting lug above the sign.',emblem,(63,6),
        base=('still','Still'),states=[('breeze','In a breeze','The jug swings gently on its clevis in a four-second loop.',lambda:emblem(move=True)),
        ('distant','Distant','A simplified profile with a single hanger.',emblem_far)])
    add('potter-sign','Potter’s hanging sign','Signs & decor','potter jug iron sign shop front projection bracket street hanging',
        'Fix the backplate to a wall. The terracotta jug swings separately from the ironwork.',
        [part('curling-iron'),part('jug-emblem',*pin,state='breeze')],(-67,8))
