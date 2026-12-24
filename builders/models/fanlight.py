"""Burgundy street door, narrow enough to fit between the two bay windows."""
from ovenpaint import *
from build import part
from projectors import rebate
from jambs import close

def etched():
    # Reeded glass. The inside room is blurred into the glass. Frosted
    # flourishes form a light border, without any text or trade marks.
    q=random.Random(1840)
    g=Paint(142,181,ss=3)
    g.grad((0,0,142,181),'4c3340','aa6333')
    g.fill((19,26,66,121),'9d5631')
    g.fill((23,30,62,118),'6b3729')
    for a in [34,56,77,103]:
        for j in range(3):
            x=29+j*10
            g.oval((x-4,a+4,x+3,a+10),'feb35a')
        g.fill((23,a+10,63,a+13),'d88639')
    g.poly([(142,122),(115,117),(101,32),(82,24),(82,9),(142,4)],'532c31')
    g.line([(101,0),(101,40)],ink,2)
    g.oval((90,26,113,44),'fff4ac')
    g.oval((37,89,53,104),'fff69b')
    g.fill((52,130,142,181),'492729')
    g.fill((0,123,135,134),'d98a3c')
    a=np.array(g.image().convert('RGB').filter(ImageFilter.GaussianBlur(5))).astype(float)
    y,x=np.mgrid[:181,:142]
    j=np.rint(1.93*np.sin((x+.14*np.cos(y*.365))*pi*.414)).astype(int)
    a=a[y,np.clip(x+j,0,141)]
    a+=np.exp(-((x-94)/43)**2-((y-46)/63)**2)[:,:,None]*rgb('975b27')
    a+=(rgb('d6e2da')-a)*(.113+.1*(j==1)+.03*(j==-2)+.04*np.cos(x*1.33))[:,:,None]
    a*=np.clip(1-.2*(x/71-1)**6-.21*(y/90-1)**6,0,1)[:,:,None]
    paste(g,Image.fromarray(a.clip(0,255).astype('uint8')),0,0,pad=0)
    for i in [0,1]:
        c='eddbb0' if i else '593930'
        D=7+i*3
        g.line([(D,D),(142-D,D),(142-D,181-D),(D,181-D),(D,D)],c,.99)
        for sign in (-1,1):
            for t in (-1,1):
                x=71+sign*51;y=90+t*67
                g.oval((x-2,y-2,x+2,y+2),cream)
                for d in range(4):
                    a=1.57*d
                    leaf(g,x+3*cos(a),y+3*sin(a),7*cos(a),7*sin(a),1.83,'ffeeba')
    return g.image().convert('RGB')

def arch():
    p=Paint(218,49,ss=3)
    p.grad((0,0,218,49),'8c4330','ffc253')
    for z in range(56):
        x=2+z*3.96
        p.line([(x,0),(x,49)],'fed99b' if z%2 else 'b96c3b',.93)
    # An inlaid fan with scalloped lights either side.
    for j in range(12):
        t=np.linspace(j*pi/12,(j+1)*pi/12,13)
        for r in [1,.47]:
            ps=[(109+103*r*cos(u),49-45*r*sin(u)) for u in t]
            if r==1:
                p.poly([*ps,(109,49)],['d08637','f9ad43','ffce6c','d97f35'][j%4])
            p.line(ps,earth,1.72)
            p.line([(u,v+.83) for u,v in ps],gilt,.68)
            p.line([ps[0],(109,49)],earth,2.31)
            p.line([(ps[0][0]+1.3,ps[0][1]),(110.3,49)],gilt,.72)
    p.oval((93,38,125,60),earth)
    p.oval((95,40,123,57),'ac4031')
    return p.image().convert('RGB')

@lru_cache(None)
def paint():
    p=Paint(256,256)
    p.light=Paint(256,256,ss=1,bg='000000')
    q=random.Random(63)
    for f,x,y in [(etched(),15,5),(arch(),15,201)]:
        paste(p,f,x,y)
        a=(np.array(f,dtype=float)-31)*1.107
        paste(p.light,Image.fromarray(a.clip(0,255).astype('uint8')),x,y)
    inset(p,(162,3,89,129),'742d2f','cc8643',1)
    for j,(a,b,c) in enumerate([('421d26','702432','ae5743'),('4b2e26','724331','cd9c61'),('653825','ac7844','eece87')]):
        enamel_strip(p,163,137+20*j,89,17,a,b,c,q)
    return p

def slat(m,at,w,h,d,grain=0,skip='',shade=1,**kw):
    uv=uvbox(165,139+20*grain,84,13)
    if h>w:uv=uv[1:]+uv[:1]
    c=['572028','673826','9e6932'][grain]
    m.box(at,(w,h,d),tint(c,shade),skip=skip,
        uvs={'Z':uv,'z':uv},tones={'Z':tint(white,shade),'z':tint(white,shade*.83),'Y':tint(c,1.35)},**kw)

axis=V(-.563,0,-.248)
def entrance(ang=0,move=False):
    m=Mesh(paint=paint(),glow=(.854,.747,.512),ao=.074,rough=.612)
    for s in [-1,1]:
        slat(m,(.643*s,1.4,-.089),.154,2.8,.267,1)
        slat(m,(.64*s,1.331,.064),.118,2.662,.039,0,skip='zy')
        slat(m,(.64*s,1.378,.086),.018,1.989,.006,2,skip='z')
        slat(m,(.64*s,.188,.112),.127,.376,.066,1,skip='zy',shade=.711)
        slat(m,(.64*s,2.541,.096),.142,.105,.035,2,skip='z')
        slat(m,(.557*s,1.125,-.037),.043,2.25,.09,1,skip='yY')
    slat(m,(0,2.697,-.083),1.132,.206,.264,1,skip='Xx')
    slat(m,(0,2.659,.056),1.132,.134,.054,0,skip='Xxz')
    slat(m,(0,2.707,.087),1.13,.014,.011,2,skip='Xxz')
    slat(m,(0,2.294,-.078),1.132,.088,.282,0,skip='Xx')
    slat(m,(0,2.313,.078),1.13,.014,.036,2,skip='Xxz')
    m.box((0,2.466,-.061),(1.132,.256,.075),'764e32',skip='XxyY',uvs={s:uvbox(15,201,218,49) for s in 'zZ'},tones={s:white for s in 'Zz'})
    slat(m,(0,.014,-.072),1.132,.028,.31,1,skip='Xxy')
    m.box((0,.03,-.11),(1.128,.004,.086),brass,skip='y')
    for y in (.331,1.121,2.04):
        m.box((-.61,y,-.236),(.052,.147,.027),bronze,skip='Z')
        for sg in (-1,1):
            m.box((-.584,y+.0585*sg,-.245),(.032,.032,.018),bronze,skip='x')
            m.cylinder(axis+Y*(y+sg*.0405),axis+Y*(y+sg*.0765),.016,brass,n=6,smooth=True,caps=(False,True))
    d=Mesh()
    for s in [-1,1]:
        slat(d,(.488*s,1.144,-.153),.136,2.196,.074,0)
    for y,h in [(.141,.19),(.93,.164),(2.175,.134)]:
        slat(d,(0,y,-.152),.84,h,.066,0,'Xx')
    slat(d,(0,.542,-.154),.068,.612,.058,0,'yY')
    for s in [-1,1]:
        d.box((.227*s,.542,-.153),(.386,.612,.048),'804123',uvs={a:uvbox(165,6,83,123) for a in 'Zz'},tones={a:white for a in 'Zz'},skip='XxyY')
    d.box((0,1.56,-.153),(.84,1.096,.023),'95552f',uvs={a:uvbox(15,5,142,181) for a in 'Zz'},tones={a:white for a in 'Zz'},skip='XxyY')
    for y in (1.025,2.095):slat(d,(0,y,-.122),.84,.026,.039,2,'zXx',.952)
    # Brass mail slot, edge plate, tubular grip on outside and simple latch on inside.
    d.box((0,.927,-.111),(.327,.077,.022),'aa7842',skip='z',tones={'Y':gilt})
    d.box((0,.923,-.099),(.283,.049,.01),'593527',skip='z')
    d.box((0,.934,-.093),(.266,.028,.008),brass,skip='z')
    d.box((0,.107,-.112),(1.096,.103,.017),'9d6439',skip='z')
    for s in (-1,1):
        c=V(.484,1.042,-.153+.043*s)
        d.box(c,(.061,.33,.014),bronze,skip='z' if s==1 else 'Z')
        if s==1:
            for y in (-.109,.109):
                d.cylinder(c+Y*y+Z*.007,c+Y*y+Z*.071,(.027,.014),brass,7,smooth=True,caps=False)
            d.cylinder(c-Y*.124+Z*.063,c+Y*.124+Z*.063,.017,brass,7,smooth=True)
        else:
            d.cylinder(c-Z*.007,c-Z*.074,(.017,.034),brass,7,smooth=True,caps=(False,True))
    for y in (.331,1.121,2.04):
        d.cylinder(axis+Y*(y-.0395),axis+Y*(y+.0395),.016,brass,n=6,smooth=True,caps=False)
        d.box((-.548,y,-.213),(.022,.067,.069),brass,skip='Z')
    if move:
        m.joint(len(m.faces),'Bakery door',axis,[(t,a,0,0) for t,a in [
             (0,0),(.45,0),(.63,5),(.98,35),(1.54,86),(1.82,93),(2.07,92),
             (3.47,92),(3.89,83),(4.83,19),(5.08,6),(5.37,.5),(5.51,0),(6,0)]])
    R=rot(ang)
    m.put(d,axis-R@axis,R)
    return m

def far():
    line=[(-.72,0),(-.602,0),(-.529,-.121),(.529,-.121),(.602,0),(.72,0)]
    return close(rebate(entrance(),(-.72,0,.72,2.8),line,(96,168)),line,0,2.8)

def make(add):
    add('sunburst-door','Sunburst bakery door','Architecture','doorway door transom hinges brass swinging bay bakery shopfront fanlight textured glass street animated lamp',
        'A recessed 1.44 m entrance with etched glass, ribbed fan and an offset hinge on the room side. Two canted windows fit either side. Bottom of the threshold at the wall line.',
        entrance,(23,9),base=('shut','Closed'),states=[('open','Open','Door pushed inward, just beyond a right angle.',lambda:entrance(92)),
          ('swing','Someone calling','A six-second visit through the door.',lambda:entrance(move=True)),
          ('distant','Distant','A warm entrance in a shallow recess.',far)])
