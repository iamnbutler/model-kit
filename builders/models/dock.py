"""Tide marks at Y=0. Deck modules have a common datum of 62 centimetres."""
from mesh import *
from colors import *
from build import part
import random

def rope_finish():
    p=Paint(256,64,ss=4)
    for i in range(2):
        top=16+24*i
        p.grad((0,top-2,256,top+22),straw,'a96936' if i else '945633')
        for j in range(-1,33):
            x=j*8
            p.line([(x-1,top-1),(x+4,top+9),(x+8,top+21)],'784327',1.5)
            p.line([(x+1,top-1),(x+6,top+9),(x+10,top+21)],'f9d68a',1.6)
            p.line([(x+3,top),(x+7,top+9),(x+10,top+17)],'d89c55',1.2)
    return p

def coil():
    m=Mesh(paint=rope_finish(),ao=.06,rough=.89)
    # Three hanks wound with a shared seam. Leave the working end loose.
    # Use four sides where the strand disappears inside a second winding.
    for k,(r,y) in enumerate([(.187,.033),(.251,.033),(.219,.081)]):
        prev=None
        count=13
        for j in range(count+1):
            a=j*tau/count+.038*k
            b=V(cos(a),0,sin(a))
            o=V(cos(a)*1.14,0,sin(a)*.93)*(r+.006*sin(3*a+k))+Y*(y+.002*cos(2*a))
            row=[o+.038*(cos(t)*b+sin(t)*Y) for t in np.arange(4)*tau/4+.75]
            if prev:
                for i in range(4):
                    nxt=(i+1)%4
                    u0=255*(j-1)/count+.5
                    u1=255*j/count+.5
                    v0=16+i*5
                    v1=v0+5
                    m.face([prev[i],prev[nxt],row[nxt],row[i]],'ffffff',
                           uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)],smooth=k+1)
            prev=row
    pts=[(-.18,.073,-.1),(-.094,.118,-.164),(.017,.111,-.199),(.148,.081,-.23),
         (.32,.035,-.19),(.416,.034,-.091),(.433,.033,.043),(.379,.034,.13)]
    tail=Mesh()
    tail.pipe(pts,.030,'ffffff',5,caps=False)
    for i,(ps,c,uv,norm,n,g) in enumerate(tail.faces):
        k=i//5
        q=i%5
        u=5+k*21
        v=40+q*4
        m.face(ps,'ffffff',uv=[(u,v),(u,v+4),(u+21,v+4),(u+21,v)],smooth='tail')
    m.cylinder((.402,.034,.093),(.372,.034,.142),.033,'663b2b',6)
    m.cylinder((.396,.034,.101),(.391,.034,.11),.035,brass,6,caps=False)
    return Mesh(paint=m.paint,ao=.06,rough=.89).put(m,at=(0,-min(p[:,1].min() for p,*_ in m.faces),0))

def lantern(lit=True):
    p=Paint(64,64)
    p.grad((16,0,64,64),'d76529','ffc84b')
    p.light=Paint(64,64,bg='#000000')
    p.light.grad((16,0,64,64),'873f12','ffdb6c')
    for k in [p,p.light]:
        k.line([(18,2),(19,61),(61,61),(61,2)],'652d19',2)
        k.poly([(25,51),(24,41),(39,17),(41,35),(48,30),(53,42),(48,53),(43,56),(30,55)],'fff0a2')
        k.oval((32,38,45,54),'ffffd3')
        k.line([(18,2),(61,62)],'623923',2.7)
        k.line([(18,62),(61,2)],'784427',2.6)
    if not lit:
        p=Paint(64,64)
        p.grad((16,0,64,64),'3c5257','b3b89d')
        p.line([(20,29),(35,7)],'d6dec4',5)
        p.line([(27,30),(44,6)],'ced9c4',2)
        p.line([(18,2),(61,62)],'623923',2.7)
        p.line([(18,62),(61,2)],'784427',2.6)
        p.fill((29,53,51,62),bronze)
    m=Mesh(rough=.54,metal=.04,ao=.037,glow=(.94,.62,.22) if lit else None,paint=p)
    m.lathe(O,[(.123,0,ink),(.128,.028,iron),(.101,.058,brass),(.091,.076,bronze)],
            6,iron,phase=pi/6)
    m.lathe(O,[(.093,.295,gold),(.126,.304,iron),(.129,.329,iron),(.061,.39,'435551'),
               (.042,.392,brass),(.039,.427,'604031')],6,iron,phase=pi/6)
    for i in range(6):
        a=i*pi/3+pi/6
        u,v=V(cos(a),0,sin(a)),V(cos(a+pi/3),0,sin(a+pi/3))
        m.face([u*.095+.065*Y,v*.095+.065*Y,v*.098+.301*Y,u*.098+.301*Y],'ffffff',u+v,uv=uvbox(18,2,43,60))
        m.cylinder(.055*Y+.098*u,.312*Y+.104*u,.009,bronze,4,caps=False)
    m.pipe([(.111*cos(t),.315+.219*sin(t),0) for t in np.linspace(0,pi,9)],.008,iron,4)
    return m

def life():
    m=Mesh(rough=.85,ao=.05)
    steps=24
    for k in range(steps):
        a=tau*k/steps
        def hoop(t):
            return [(.294+.081*u)*V(cos(t),sin(t),0)+Z*.078*v for u,v in circle(6,pi/6)]
        l,r=hoop(a),hoop(a+tau/steps)
        c=['fff1c8','f6d993','c43b26','df4828','ca3724','f5d785'][k%6]
        for i in range(6):
            j=(i+1)%6
            m.face([l[i],r[i],r[j],l[j]],c,smooth='tube')
        if k%6==0:
            J=rot(k*360/steps+7.5,Z)
            m.box(J@V(.394,0,0),(.104,.067,.08),walnut,R=J)
    pts=[]
    for j in range(20):
        a=tau*j/20+radians(7.5)
        t=.408+.032*abs(sin(2*(a-radians(7.5))))
        pts.append((cos(a)*t,sin(a)*t,0))
    m.pipe(pts,.012,rope,4,closed=True)
    return Mesh(rough=.81,ao=.078).put(m,at=(0,-min(p[:,1].min() for p,*_ in m.faces),0))

def pile():
    m=Mesh(ao=.09)
    # Cut from an old log. Irregular end grain, darkened below the high water mark.
    rng=random.Random(13)
    steps=8
    g=[V(x,0,z)*rng.uniform(.111,.133) for x,z in circle(steps)]
    lower=[q*.89-.77*Y for q in g]
    top=[q+.973*Y+Y*(q[0]*.17+rng.random()*.013) for q in g]
    for a,b in zip(range(steps),[*range(1,steps),0]):
        t=rng.uniform(.83,1.14)
        edge=[(lower,[49,40,42]),([q*.95+.014*Y for q in g],deep),
              ([q*.985+(.18+.032*cos(j*3))*Y for j,q in enumerate(g)],'675341'),(top,oak)]
        for (l,c),(h,d) in zip(edge,edge[1:]):
            m.face([l[a],l[b],h[b],h[a]], [tint(c,t)]*2+[tint(d,t)]*2,g[a])
        m.face([top[a],top[b],top[b]*.79+Y*.228,top[a]*.79+Y*.228],plank,Y)
    m.face([q*.79+Y*.228 for q in top],oak,Y)
    m.face(lower,earth,-Y)
    for y,c in [(.775,iron)]:
        m.lathe((0,y,0),[(.107,0),(.137,.012),(.137,.047),(.105,.056)],steps,c,caps=False)
    # Two forged pins register the straps.
    for y in [.805]:m.cylinder((0,y,.124),(0,y,.143),.016,brass,5,caps=(False,True))
    return m

def deck_finish():
    p=Paint(256,128)
    rng=random.Random(33)
    for i in range(10):
        w=25
        x=3+i*w
        color=rng.choice(['a46945','b37952','a86b47','ab7853','bb8051'])
        p.grad((x,20,x+w,125),tint(color,.84),tint(color,1.1))
        p.line([(x,20),(x,125)],'402c2a',1.8)
        p.line([(x+1.6,21),(x+1.6,124)],'d19c64',1.4)
        for j in range(12):
            a=x+rng.uniform(3,23);b=rng.uniform(21,116)
            p.line([(a,b),(a+rng.uniform(-.6,.6),min(b+rng.uniform(4,29),124))],tint(color,rng.uniform(.73,1.24)),rng.choice([.5,1]))
        for a in (x+5,x+19):
            for b in (29,114):
                p.oval((a-1.4,b-1.2,a+1.4,b+1.2),'4d3329')
                p.oval((a-.75,b-.9,a+.75,b+.15),'d1ab79')
        if i%3!=1:
            a=x+12;b=rng.uniform(32,97)
            p.oval((a-3,b-6,a+3,b+6),tint(color,.82))
            p.oval((a-2,b-4,a+2,b+4),tint(color,1.14))
            p.oval((a-1.3,b-2,a+1.3,b+2),bark)
    return p

def deck():
    m=Mesh(ao=.17,paint=deck_finish())
    for z in (-.52,.52):
        m.box((0,.448,z),(2.4,.188,.155),walnut,skip='Y')
    # Three planked strips, stepped front, interrupted tongue at either end.
    for x,w,d in [(-1.2,.48,1.33),(-.72,.72,1.31),(0,.24,1.367),(.24,.96,1.34)]:
        u=(x+1.2)/2.4*250+3
        m.box((x+w/2,.581,0),(w-.003,.078,d),oak,uvs={'Y':uvbox(u,21,w*250/2.4,102)},tones={'Y':'ffffff','y':bark})
    return m

def gangway():
    m=Mesh(ao=.115,paint=deck_finish())
    m.box((0,-.043,0),(2.4,.086,.91),walnut,
          tones={'Y':'ffffff'},uvs={'Y':[(3,124),(3,21),(251,21),(251,124)]})
    for j in range(7):
        m.box((j*.34-1.02,.015,0),(.044,.034,.842),oak,skip='y')
    for x in [-1.12,0,1.12]:m.cylinder((x,-.045,-.421),(x,.819,-.421),.028,iron,5,caps=False)
    m.pipe([(x,y,-.421) for x,y in [(-1.12,.64),(-1.08,.762),(-.974,.815),(.97,.815),(1.08,.78),(1.12,.64)]],.037,brass,6)
    for x in [-1.108,1.108]:
        m.box((x,.003,0),(.116,.012,.909),iron,skip='y')
    return m

def postlamp():
    m=Mesh(ao=.14)
    m.lathe(O,[(.143,0,walnut),(.135,.129,oak),(.099,.145,cedar),(.087,2.12,plank),
              (.12,2.19,iron),(.119,2.243,iron),(.024,2.337,copper)],6,cedar)
    m.beam((-.17,1.985,0),(.82,1.985,0),.095,.11,oak)
    m.beam((0,1.592,0),(.425,1.978,0),.064,.084,walnut)
    m.cylinder((.693,1.939,0),(.693,2.058,0),.047,brass,6)
    for y in (1.88,1.335,.24):m.cylinder((0,y,0),(0,y+.061,0),.114,iron,6)
    m.pipe([(.693,1.96,0),(.693,1.876,0),(.65,1.819,0),(.662,1.789,0),(.708,1.792,0),(.722,1.83,0)],.015,iron,4,ref=Z)
    return m

def pile_low():
    m=Mesh()
    m.lathe(O,[(.116,-.77,deep),(.131,.695,oak),(.137,.824,iron),(.105,1.02,plank)],6,oak)
    return m

def life_low():
    m=Mesh(rough=.84)
    for k in range(16):
        a=tau*k/16
        def hoop(t):
            return [(.301+.09*u)*V(cos(t),sin(t),0)+Z*.08*v+Y*.391 for u,v in circle(4)]
        l,r=hoop(a),hoop(a+tau/16)
        c=cream if k%4==0 else red
        for i in range(4):
            j=(i+1)%4
            m.face([l[i],r[i],r[j],l[j]],c,smooth='tube')
    return m

def coil_low():
    m=Mesh(paint=rope_finish())
    m.lathe(O,[(.262,0,'ffffff',16),(.262,.076,'ffffff',36),(.209,.102,'ffffff',16),(.15,.101,'ffffff',36),(.14,0,'ffffff',16),(.262,0,'ffffff',36)],10,rope,uv=(2,254),caps=False)
    return Mesh(paint=m.paint).put(m,scale=(1.14,1,.93))

def make(add):
    add('hawser','Coil of hemp rope','Waterfront','mooring hawser rope coil dock boat ship rigging',
        'Three hanks of laid hemp with a whipped end. Centre the coil on a deck, clear on the right for the tail.',coil,(23,44),states=[('distant','Distant','A bundled hank for distant decks, without a trailing end.',coil_low)])
    add('storm-light','Six-pane storm light','Lighting','lantern wick oil brass lamp warm dock portable boat',
        'Hexagonal oil lantern with a copper cap and wire bail. The loop is 53 cm above the base.',lantern,(24,15),base=('lit','Lit'),states=[('unlit','Unlit','Daylight glass, cold wick and no emission.',lambda:lantern(False))])
    add('lifebuoy','Canvas lifebuoy','Waterfront','life-belt lifebuoy ring coast buoy rope safety boat orange',
        'Segmented vermilion canvas with four ivory bands and a slack grab line. Upright with the eye facing +Z.',life,(21,13),states=[('distant','Distant','Keep the four bands. Omit the grab line.',life_low)])
    add('tidal-pile','Banded mooring pile','Waterfront','dock timber piling post bollard landing wharf tidal river',
        'Rough oak with an iron hoop and a dark wet foot. Set the origin at low water. Pairs flank a 1.34 m deck.',pile,(28,31),states=[('distant','Distant','Six-sided far bank piling, lined up on the same tide mark.',pile_low)])
    add('jetty-bay','Jetty deck bay','Waterfront','dock pier deck weathered planks timber landing jetty quay modular',
        'Ten planks over two joists. Repeat every 2.4 m on X. The walking surface is 62 cm above the waterline pivot.',deck,(32,34))
    add('gangplank','Brass rail gangplank','Waterfront','gangway gangplank bridge jetty dock rail wood boat',
        'A 2.4 m removable board with transverse cleats. Pivot on the walking surface. Tip around Z for a change in tide.',gangway,(-29,24))
    add('crook','Wharf lamp post','Lighting','lamp post crane hook bracket hanging oak quay pier jetty',
        'Braced oak post with a bent hanger. Place the base of the storm light at (0.69, 1.27, 0) relative to the foot.',postlamp,(28,12))
    hanging=[part('crook'),part('storm-light',.69,1.268,0,90)]
    add('night-watch','Quay light','Lighting','hanging lantern lamp pier post harbour dock', 'An oil light suspended from an oak bracket.',hanging,(25,7))
    parts=[part('jetty-bay',x) for x in (-1.2,1.2)]
    parts += [part('tidal-pile',x,0,z,23*x+z*66) for z in (-.787,.787) for x in (-2.198,0,2.198)]
    parts += [part('hawser',1.75,.62,.243,23),part('crook',-2.07,.62,-.447),part('storm-light',-1.38,1.888,-.447,90),part('lifebuoy',-2.068,.62,-.224,-7)]
    add('night-jetty','Lamplit landing','Waterfront','dock pier light river mooring wharf jetty wood safety',
        'Two repeating oak bays with a shared pair of centre piles, a hanging light and safety gear. Set origin at the water.',parts,(24,18))
