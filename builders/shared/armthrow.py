"""A terry bath sheet eased over the rounded return of a cane chaise.
Both chair and sheet have unchanged floor pivots. Bake in SI units.
"""
from tailoring import *
from sewcheck import *
from pavers import ramp
from seatpad import ready
from support import geometry
from scipy.interpolate import CubicSpline
from fit import collide
WIDTH=.646
LENGTH=1.43
COLS=40
ROWS=89
def bolt(n=COLS,k=ROWS):
    a=Cut(WIDTH,LENGTH,n,k,bend=.183,shear=.34)
    a.layout(np.ones(len(a.p),bool))
    return a

@lru_cache
def chair(level=0):
    return np.vstack([geometry(row) for row in ready(level)])
def guide():
    # The curve follows the roll, falls toward us and trails over
    # the boards. Coordinates of the line of least fullness.
    pts=np.array([[.465,.212],[.481,.269],[.517,.331],[.536,.39],
                  [.525,.449],[.492,.486],[.419,.497],[.293,.501],
                  [.134,.527],[.078,.544],[.049,.582],[.032,.686],
                  [.024,.792],[.024,1.272]])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    return CubicSpline(d,pts)
def place(a):
    u=a.ref[:,0]
    v=a.ref[:,2]+LENGTH*.5
    # Let the loose corners spread to their real width on the boards.
    floor=ramp(v,.718,1.43)
    early=ramp(v,.0,.355)
    near=1-ramp(v,.716,.899)
    width=.567+.064*early+.34*floor
    x=-.129+width*u+.017*np.cos(7.62*v-1.2*u)+.013*np.sin(11.*v+16.6*u)+.012*np.cos(17.5*u+21*v)*floor
    x-=.028*floor
    start=.081*ramp(-x,.128,.251)
    t=.993*v+.009*np.cos(13*u+3*v)+start*(1-ramp(v,.1,.637))
    g=guide()
    y,z=g(t).T
    dy,dz=g(t,1).T
    # Corrugations are not a path the cloth is held on. Give it slack
    # across the rolled edge before the unsupported part is released.
    w=1.14*np.sin(u*11.+v*4.1)+.51*np.sin(v*11.2+2*u)
    fold=.019*np.sin(53*u+2.04*v+w)+.009*np.cos(84*u-3*v)
    fold+=.004*np.sin(117*u+6.94*v+sin(4.38))
    fold=(fold+.0155)*(.81+.206*early)
    field=.021*np.sin(29*v+5.2*u+np.cos(12*u))+.015*np.cos(44*v+9*u+.272)
    fold+=field*floor+.022*np.sin(38*u+2.1*v)*floor
    y+=fold*dz
    z-=fold*dy
    y=np.maximum(.0061,y)
    # Start clear of the rear corner of the roll and of the headrest.
    z+=.012*ramp(-x,.17,.28)*(1-ramp(v,.29,.47))
    a.p=np.column_stack((x,y,z))
    return a
def test(a,level=0):
    t=a.p[a.f]
    h=check(t,eps=1.e-6)
    print('self',len(h),'bounds',t.min((0,1)).round(3),t.max((0,1)).round(3))
    if h:print('at',np.array(h[0][-1]).round(4))
    for p in ready(level):
        x=collide(t,geometry(p))
        if len(x):print(p['id'],len(x),'min',x.min(0).round(4),'max',x.max(0).round(4))
def held():
    a=place(bolt())
    u=a.ref[:,0]
    v=a.ref[:,2]+LENGTH*.5
    # A tuck on either side of the end of the arm. Leave the back,
    # the rail and the falling end free to seek their own level.
    ids=(abs(u)<.263)&(v<.178)
    a.pin(ids,k=.0092)
    a.pin((u>.016)&(v<.049),k=.029)
    return a
def file(k):return CACHE/('baths-'+k+'.npz')
def bake(tag):
    a=held()
    test(a)
    a.save(file(tag+'-0'))
    for i,(n,step,sub) in enumerate([(62,.0032,9),(82,.0035,8),(117,.0027,9),(137,.00175,12)]):
        a.relax(n,chair(),step=step,sub=sub,drag=.917,depth=.00761,
                floor=.00381,friction=.45,selfgap=.0091,skip=.022,maximum=.0031,verbose=True)
        a.save(file(tag+'-'+str(i+1)))
        test(a)
    return a
def restore(k):
    a=bolt()
    q=np.load(file(k))
    assert np.array_equal(a.f,q['f']) and np.array_equal(a.ref,q['ref'])
    a.p=q['p'].copy()
    return a
def droop(tag='loose',earlier='terry-4'):
    if not file(earlier).exists():bake('terry')
    a=restore(earlier)
    # Remove the forming tacks. Rest under its own weight.
    for i,(n,dt,sub,damp) in enumerate([(103,.0036,7,.929),(120,.0031,10,.874),(96,.0017,15,.75)]):
        a.relax(n,chair(),step=dt,sub=sub,drag=damp,depth=.00714,friction=.617,
                selfgap=.0104,skip=.022,maximum=.00315,floor=.00371,verbose=True)
        a.save(file(tag+'-'+str(i)))
        test(a)
    return a
