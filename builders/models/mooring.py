"""Timber landing with a boat. One working coordinate system for the waterline."""
from mesh import *
from colors import *
from build import part

def bridle():
    m=Mesh(ao=.052,rough=.95)
    # Join the bollard and bitt with sliding eyes. The sag clears the water.
    for x,r in [(0,.153),(1.68,.09)]:
        s=1 if not x else -1
        arc=[(x+cos(a)*r*s,0,sin(a)*r) for a in np.linspace(.65,tau-.65,10)]
        m.pipe([(x+s*r*1.63,0,.017),*arc,(x+s*r*1.67,0,-.012)],.018,rope,4,caps=False)
        m.cylinder((x+s*r*1.38,0,0),(x+s*r*1.94,0,0),.031,walnut,6)
    m.pipe([(.29,0,0),(.54,-.11,0),(.818,-.17,0),(1.056,-.172,0),(1.325,-.109,0),(1.51,0,0)],.018,rope,5,caps=False)
    return m

def fender():
    # Painted laid line on a tapered pear shape.
    p=Paint(128,128)
    for y in range(19,123,11):
        p.grad((0,y,128,y+11),'e7ba78','8c542b')
        for x in range(-8,136,8):
            s=1 if y%2 else -1
            p.line([(x,y),(x+s*7,y+10)],'734326',1.42)
            p.line([(x+2,y),(x+2+s*7,y+10)],'f2c578',1)
    m=Mesh(paint=p,rough=.93)
    profile=[(.036,-.574),(.09,-.538),(.128,-.444),(.113,-.324),(.068,-.263),(.049,-.231)]
    m.lathe(O,[(x,y,'ffffff',121-(y+.574)*279) for x,y in profile],9,rope,smooth=True,uv=(1,127))
    m.pipe([(0,-.252,0),(0,-.204,-.01),(0,-.091,-.034),(0,-.018,-.082),(0,-.009,-.164)],.019,rope,5)
    m.cylinder((0,-.26,0),(0,-.211,0),.058,walnut,7)
    return m

def quay():
    # The shore is towards −X. The boat and the jetty share Y=0 at low water.
    h=[part('canal-houseboat'),part('jetty-bay',-6.02,0,0,90),
       part('vine-frame',-6.02,.62,0,90),part('wisteria',-6.02,3.69,0,90)]
    for s in [-1,1]:
        h+=[part('tidal-pile',-5.24,0,s*.886),
            part('tidal-pile',-6.80,0,s*.886),
            part('spliced-line',-5.24,.727,s*.886),
            part('twining-stem',-6.02,.62,1.12*s,35*s)]
    # Bottom of gangway at x=-6.06,y=.62 and supported on the transom at x=-4.06,y=.698.
    h.append(part('gangplank',-4.86,.7528,0,angles=(0,0,2.234)))
    h.extend([part('hawser',-3.119,.6254,.497,-28,.91,angles=(-28,0,-.59)),part('storm-light',-3.058,.6248,-.638,-22,angles=(-22,0,-.59)),
              part('storm-light',-6.29,.620,-.72,23),part('rope-fender',-.878,.611,1.392),
              part('rope-fender',1.318,.621,1.365)])
    return h

def make(add):
    add('spliced-line','Mooring line','Waterfront','rope mooring line dock boat yacht hawser hemp spliced loop',
        'The large eye fits a 27 cm post at the origin. The small eye sits 1.68 m along +X. Drop between eyes is 17 cm.',bridle,(23,32))
    add('rope-fender','Knotted boat fender','Waterfront','rope mooring boat yacht harbour fender buoy hemp coir',
        'Pear shaped side buffer wrapped in laid rope. Hang on the +Z side of the hull with the line turned inboard.',fender,(36,13))
    add('wisteria-landing','Houseboat at the arbour','Waterfront','boat houseboat quay jetty arbour wisteria cabin river canal rope lantern',
        'A stern mooring with a gangplank between two slack lines. Set Y at the water surface. The landward end is on the left.',quay(),(-38,27))
