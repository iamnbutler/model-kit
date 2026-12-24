"""A hinged drop on a six-panel door. Pivot at the height of the axle,
against the door skin. Two free swings, each with a short after-bounce.
"""
from mesh import *
from colors import *
from build import part
from math import sin,cos,pi

centre=V(0,0,.046)
drop=.157
def rap():
    ks=[(0,0),(.55,0)]
    for t,a in [(.56,48),(1.23,56)]:
        for i in range(8):
            u=i/7
            ks.append((t+.301*u,.5*a*(1-cos(pi*u))))
        for i in range(1,8):
            u=i/7
            ks.append((t+.301+.173*u,a*cos(.5*pi*u)))
        for i in range(1,9):
            u=i/8
            ks.append((t+.474+.154*u,a*.137*sin(pi*u)*(1-u*.29)))
    ks.extend([(2.26,0),(3.6,0)])
    return [(t,0,-a,0) for t,a in ks]

def knocker(move=False):
    m=Mesh(rough=.338,metal=.709,ao=.021)
    # Stepped escutcheon and bosses worn bright by the handle.
    m.box((0,-.069,.004),(.045,.224,.008),'774d2c',skip='z')
    m.lathe(V(0,-.027,.007),[(.047,0,bronze),(.047,.008,brass),(.042,.012,'9c6139'),
       (.033,.0124,brass),(.024,.016,'8e562c')],8,brass,axis=Z,smooth=True,caps=(False,True))
    m.lathe(V(0,-drop,.0078),[(.028,0,bronze),(.031,.009,brass),(.023,.015,bronze),
       (.019,.0242,'f0ae50')],8,brass,axis=Z,smooth=True,caps=(False,True))
    # Clear the two moving eyes. Axle seat is 1 mm narrower at both ends.
    m.box((0,.001,.026),(.033,.036,.038),bronze,skip='z')
    m.cylinder(centre-X*.023,centre+X*.023,.016,brass,n=8,smooth=True)
    if move:m.joint(len(m.faces),'Drop',centre,rap())
    for s in (-1,1):
        m.cylinder(centre+X*(s*.024),centre+X*(s*.043),.014,'bd8140',n=8,smooth=True)
    path=[(.034,0,.008),(.034,-.028,.008),(.058,-.057,.009),(.072,-.083,.01),(.074,-.103,.009),
          (.062,-.127,.01),(.037,-.146,.009),(.018,-.154,.011),(0,-drop,.014)]
    path=[(-a,b,d) for a,b,d in path[:-1]]+path[::-1]
    m.pipe([centre+X*x+Y*y for x,y,r in path],[r for x,y,r in path],
         [gold if i in [2,3,8,9,13] else brass for i in range(len(path))],6,ref=Z,caps=False)
    return m
def make(add):
    add('door-ring','Brass drop knocker','Hardware','door ring brass hardware porch rap knock double animated letter box brass fitting entrance merchant handle metal',
        'An old brass loop, hinged just above the plate. Use the top pivot at the door surface, about 1.4 m above the threshold.',knocker,(23,11),
        base=('quiet','Still'),states=[('rap','Two knocks','Rotate on the axle, strike the boss and bounce. Two knocks every 3.6 seconds.',lambda:knocker(True))])
