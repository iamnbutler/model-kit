"""Firm orchard apples and a paring curled over a saucer."""
from mesh import *
from colors import *
from build import part
from layout import placed
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
import random

skin='9caa37';sprig='71852e';flesh='ffeda5';seed='4b2b25'

@lru_cache(None)
def fruit():
    p=Paint(128,128,ss=3)
    rng=random.Random(57)
    # A rosy face on the sunlit side, pale freckles on the other.
    y,x=np.mgrid[0:128,0:112]
    t=.5+.5*np.cos(tau*(x/112-.58))*np.sin(pi*y/127)
    n=np.random.default_rng(17).normal(size=(128,112))
    f=.53+.38*(1-y/128)+.176*np.sin(tau*x/112*6)+.05*gaussian_filter(n,1)
    c=rgb('618727')+(rgb('ccd445')-rgb('618727'))*f[:,:,None]
    c+=np.maximum((t-.75)*3.5,0)[:,:,None]*(rgb('d27c36')-c)
    c*=(.83+.15*np.sin(y*pi/127)+.041*n)[:,:,None]
    cols=Image.fromarray(np.rint(c).clip(0,255).astype('uint8'))
    p.im.paste(cols.resize((112*p.scale,128*p.scale)),(16*p.scale,0))
    for i in range(335):
        x=rng.uniform(16,127);y=rng.uniform(5,124);r=rng.uniform(.17,.73)
        p.oval((x-r,y-r,x+r,y+r*.84),rng.choice(['ebd577','f8dd79','7d7e2c','999b29']))
    return p

def apple(cut=False,far=False):
    m=Mesh(paint=None if far else fruit(),ao=.008,rough=.492)
    rows=[]
    n=8 if far else 14
    sq=circle(n)
    profile=[(7,3,126),(14,0,123),(28,7,107),(37,22,86),(40,36,62),
        (40.5,46,51),(37,57,32),(31,65,19),(21,69.7,7),(13,68,3),(5,62,1)]
    if far:profile=[profile[i] for i in [1,3,5,7,9]]
    for i,(r,h,v) in enumerate(profile):
        ring=[]
        for u,z in sq:
            t=math.atan2(z,u)
            q=1+.021*cos(t*5+.254)+.018*u
            a=math.sin(5*t+.61)
            y=h+(.52+abs(39-h)*.038)*a
            if h<=.01:y=1+1*a
            if cut and i>=6:
                r1=r-1.5
                y+=.83*u-.8*max(0,z)
            else:r1=r
            if cut and i==5:y+=7.04*u-2.19*z+1.4*sin(2*t+.4)
            if cut and i==6:y+=3.41*u-1.8*z
            if cut and i==4:y+=3.89*u-1.47*z
            ring.append(V((u*r1*q+h*.011)*.001,y*.001,z*r1*q*.001))
        rows.append((ring,v))
    low=min(p[1] for ring,v in rows for p in ring)
    for ring,v in rows:
        for p in ring:p[1]-=low
    for i,((a,v),(b,w)) in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            k=(j+1)%n
            ps=[a[j],b[j],b[k],a[k]]
            if cut and 5<=i<9:
                c=['e4d879','f4e498','fff3b5','f3d98c'][i-5]
                m.face(ps,c,smooth='peeled')
            elif far:
                m.face(ps,['70872c','a3b043','a7af3c','9dab36'][i],smooth='pome')
            else:
                uv=[(17+q*109/n,h) for q,h in [(j,v),(j,w),(j+1,w),(j+1,v)]]
                m.face(ps,'fff5e5',uv=uv,smooth='pome')
    m.face(rows[0][0],sprig,-Y)
    m.face(rows[-1][0],olive,Y)
    if not far:
        m.pipe([(0,.06,0),(-.002,.073,.0005),(-.006,.084,.001),(-.009,.087,.002)],
            [.0026,.002,.0016,.0013],[seed,walnut,wood,oak],5,ref=Z,caps=(False,True))
    else:m.cylinder((0,.066,0),(-.009,.087,.002),.0019,bark,4,caps=(False,True))
    return m
wood='74472c'

def peel():
    # A thumbnail turn on the fruit, then two loosening curls as the strip falls.
    m=Mesh(ao=.0045,rough=.61)
    controls=[(-.003,.048,.039,.013,-.09),(.017,.047,.045,.015,.04),
              (.025,.035,.062,.015,.22),(.017,.024,.082,.017,.35),
              (-.008,.031,.087,.015,.49),(-.017,.042,.106,.017,.6),
              (-.003,.038,.118,.018,.7),(.028,.017,.125,.014,.81),
              (.026,.0085,.148,.016,.97),(.005,.013,.154,.016,1.14),
              (-.017,.023,.155,.016,1.4),(-.025,.027,.171,.014,1.54),
              (-.012,.013,.183,.015,1.77),(.011,.007,.185,.012,2.02),
              (.027,.008,.201,.009,2.24),(.019,.003,.213,.001,2.4)]
    curve=CubicSpline(np.arange(len(controls)),controls)
    rows=[]
    for t in np.linspace(0,len(controls)-1,39):
        x,y,z,w,twist=curve(t)
        pt=V(x,y,z)
        tangent=unit(curve(t,1)[:3])
        up=unit(Y-np.dot(tangent,Y)*tangent)
        a=rot((twist+.09)*148,tangent)@up
        b=unit(np.cross(tangent,a))
        w*=.5
        d=.00072
        ring=[pt+u*a+v*b for u,v in [(-w,-d),(w,-d),(w,d),(-w,d)]]
        h=min(p[1] for p in ring)
        if h<.00265:
            for q in ring:q[1]-=h
        rows.append(ring)
    for a,b in zip(rows,rows[1:]):
        for i,c in enumerate([flesh,'dfd979','9eb03c','d4da71']):
            j=(i+1)%4
            m.face([a[i],a[j],b[j],b[i]],c,smooth=i+1)
    m.face(rows[0][::-1],skin)
    m.face(rows[-1],flesh)
    return m

def make(add):
    add('green-pippin','Green pippin','Food','apple fruit green orchard kitchen harvest cider tree cooking pippin stem',
        'A five-lobed apple with a dusty blush and a bent stem. Place with the stalk uppermost.',
        apple,(22,25),base=('whole','Whole'),
        states=[('started','Partly peeled','The skin has been cut away on the shoulder.',lambda:apple(True)),
         ('distant','Distant','An untextured fruit for hampers and orchard branches.',lambda:apple(False,True))])
    add('peeling','Apple on a saucer','Kitchen','apple hand peel spiral fruit kitchen snack green tea porcelain',
        'The long strip slips over the rim of a small saucer and comes to rest on the tabletop.',
        [part('flower-saucer'),part('green-pippin',0,.007,state='started'),part('apple-curl')],(26,29))
    add('apple-tea','Apple and two teas','Kitchen','tea green apples snack kitchen table cups place setting afternoon',
        'Two cups of tea around an apple, with the paring just started. All three saucers share the same decoration.',
        [*placed('morning-cup',-.168,0,.022,170),*placed('morning-cup',.167,0,.009,15),
         *placed('peeling',0,0,0,3)],(21,33))
