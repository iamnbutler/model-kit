"""Small colour charts for looking across a town to its glass roof.

Read the original pattern from the same compass points that mark out
the 112 real openings. A second chart uses the full four-by-eight row of
roof lights. The colour is diffuse enamel. No pictures of skies, buildings,
letters or shadows. Resolve narrow bars in linear light before mipmapping.
"""
from lanternarc import *
import lunette,rooflight
from finish import Pixels
from PIL import Image,ImageDraw
from projectors import tolinear,tosRGB
from shapely.geometry import box
from functools import lru_cache
SIZES=[(512,384),(288,216),(128,96)]
# Both lateral risers occupy the same space as three fifths of a
# crown panel. Labels L and R refer to positive and negative travel
# along the arc when viewed from outside.
L=-.608
U=SECTIONS+.608
ZMIN=-WALL
ZMAX=BAY*4+WALL
H=RISING+EAVE
def front(p):return V(7.+(p[0]+OUTER)/OUTER*249.,139.-p[1]/H*130.)
def overhead(p):return V(7.+498.*(p[0]-L)/(U-L),157.+218.*(p[1]-ZMIN)/(ZMAX-ZMIN))
def units(c):return tuple(np.rint(c).clip(0,255).astype(int).tolist())
def grade(c):return units(tolinear(rgb(c))*255.)
SALT=['53716a','375458','284b4b','3e5d5b']
SHEETS=['9fbbb0','91abac','97b6af','9ebabc','86a59d','8cb0ac','96b0ad','8ea9a5']
@lru_cache
def flat():
    n=6
    im=Image.new('RGB',(512*n,384*n),grade(DEEP))
    draw=ImageDraw.Draw(im)
    def shape(poly,c,method):
        xy=[tuple(round(i*n)for i in method(q)) for q in poly]
        draw.polygon(xy,fill=grade(c))
    def paint(poly,c):
        for p in solid(poly):shape(p.exterior.coords,c,front)
    def rectangle(x,y,X0,Y0,c):
        shape([(x,y),(x,Y0),(X0,Y0),(X0,y)],c,overhead)
    paint(lunette.outer(),MOSS)
    paint(Polygon([(-OUTER+54.,43.),*rim(51.),(OUTER-54.,43.)]),COPPER)
    paint(Polygon([(-OUTER+71.,101.),*rim(97.),(OUTER-71.,101.)]),IRON)
    # Marine green, pale honey, cold glass in each intermediate
    # light. Understate the blue so that it holds against slate.
    for j,(p,c)in enumerate(lunette.openings(0)):
        alpha= .36 if c in (lunette.SKY,lunette.FAINT,lunette.MILKY)else .89
        fill=blend(SHEETS[j%8],c,alpha)
        paint(p,fill)
    for y,c in [(.139,BAND),(.104,GOLD),(.079,ENAMEL)]:
        b=Polygon([lunette.line(i,y)for i in range(17)])
        paint(b,c)
    for y,h,c in [(32.,28.,MOSS),(101.,15.,BAND),(164.,21.,COPPER)]:
        paint(box(-4370.,y,4370.,y+h),c)
    for j in range(-9,10):paint(Point(j*439.,160.).buffer(18.,quad_segs=2),BAND)
    rectangle(L,ZMIN,U,ZMAX,'32494a')
    for i in range(16):
        a=i+rooflight.amount(i)/rooflight.LENGTH
        b=i+1.-rooflight.amount(i+1)/rooflight.LENGTH
        rectangle(a-.017,ZMIN,b+.017,ZMAX,'57726f')
        for j in range(8):
            x=HALF if not j%2 else rooflight.HALFBAR
            z=HALF if j%2 else rooflight.HALFBAR
            y=j*.5*BAY+x
            yy=(j+1)*.5*BAY-z
            rectangle(a,y,b,yy,SHEETS[(j*3+i*5+1)%8])
            rectangle(a,y,a+.018,yy,'809796')
            rectangle(b-.017,y,b,yy,'afc3bc')
            if i==0:rectangle(.0,y,a-.02,yy,GRAPHITE)
    for j in range(5):
        z=j*BAY
        rectangle(L,z-HALF,U,z+HALF,IRON)
        rectangle(L,z-38.,U,z+38.,COPPER)
        rectangle(L,z-8.,U,z+8.,LEAD)
    for j in (0,1):
        x,y=(-.51,-.206)if j==0 else(16.206,16.51)
        rectangle(x,ZMIN,y,ZMAX,IRON)
        rectangle(x+.022,ZMIN,x+.067,ZMAX,BAND)
        rectangle(y-.072,ZMIN,y,ZMAX,GRAPHITE)
    return im
@lru_cache
def chart(l):
    layer=flat().resize(SIZES[l],Image.Resampling.LANCZOS)
    buf=tosRGB(np.asarray(layer).astype(float)/255.)
    return Image.fromarray(buf.round().astype('u1')).quantize([119,77,49][l],
      dither=Image.Dither.NONE).convert('RGB')
