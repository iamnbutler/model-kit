"""A winter fanlight. Sixteen lights come to the same low centre.
The inner ring follows a flattened rose. A pair of insect wings in
each long light repeats in the amber and eau-de-nil side panes.
The dark mullions and leading are the material left between openings.
"""
from lanternarc import *
from shapely.geometry import box
from shapely import set_precision
NAME='lb-garden-lunette'
JAMB=117.
Y0=EAVE-JAMB*cos(PHI)
ORIGIN=V(0.,Y0)
CORE=.163
DEPOT=-GABLE*.5
MILKY='e6e4d5'
SKY='d8ede9'
WATER='89b3a7'
CELADON='6fae9f'
MINT='b2d1bf'
HONEY='e4ae60'
DAWN='e3c888'
OPAL='eee6c6'
GEM='518582'
FAINT='e9f5ed'
FLAX='d5bd89'
ORANGE='de9962'
def line(s,r):
    i=min(SECTIONS-1,int(s))
    p=arc(i,JAMB)*(1.-s+i)+arc(i+1,JAMB)*(s-i)
    return ORIGIN+r*(p-ORIGIN)
def cell(j,verts):
    return Polygon([line(j+t,r) for t,r in verts])
def wedge(j,a,b):return cell(j,[(.0,a),(.0,b),(1.,b),(1.,a)])
def panes(l):
    for j in range(SECTIONS):
        k=min(j,SECTIONS-1-j)
        if l==2:
            yield wedge(j,.118,.853),FAINT if k%2 else SKY,19.
            yield wedge(j,.853,1.),WATER if k%2 else DAWN,17.
            continue
        # Narrow amber tongues turn out on each side of the central
        # star. A leaf turns down through the frosted outer band.
        u=.278+.023*(k%2)
        for a,b,c,w in [(CORE,u,(DAWN if k%2 else HONEY),8.4),
                       (u,.367,(CELADON if k%2 else MINT),8.4)]:
            yield wedge(j,a,b),c,w
        if not l:
            # The two thin cheeks meet a common point at the foot
            # of the clear glass. The blue strip crosses the crown.
            hull=[(.0,.367),(.0,.831),(.216,.731),(.304,.614),(.359,.447),(.5,.367)]
            yield cell(j,hull),SKY if k%2 else MILKY,8.1
            yield cell(j,[(1.-p,q)for p,q in hull]),FAINT if k%2 else SKY,8.1
            mid=[(.5,.367),(.359,.447),(.304,.614),(.216,.731),(.0,.831),
                 (1.,.831),(.784,.731),(.696,.614),(.641,.447)]
            yield cell(j,mid),FAINT,8.1
            top=[(.0,.831),(.501,.911),(1.,.831)]
            yield cell(j,top),HONEY if k%2 else CELADON,7.1
            yield cell(j,top+[(1.,1.),(.0,1.)]),MINT if k%2 else OPAL,7.1
        else:
            yield wedge(j,.367,.86),MILKY if k%2 else SKY,10.
            yield wedge(j,.86,1.),HONEY if k%2 else CELADON,10.
def openings(l):
    out=[]
    for q,col,w in panes(l):
        assert q.is_valid
        p=q.buffer(-w,join_style='mitre',mitre_limit=6.)
        assert p.geom_type=='Polygon'and p.area>91.,(q,p.area)
        z=set_precision(p,.004)
        out.append((z,col))
    return out
def outer():
    return Polygon([(-OUTER,.0),*rim(),(OUTER,.0)])
def skeleton(l):
    windows=openings(l)
    clipped=unary_union([v for v,c in windows])
    assert len(clipped.geoms)==len(windows)
    frame=outer().difference(clipped)
    assert frame.is_valid and len(frame.interiors)==len(windows)
    return frame,windows
def metal(m,l):
    frame,holes=skeleton(l)
    course(m,frame,-GABLE,.0,IRON,GRAPHITE,ALGAE,side=LEAD)
    if l==2:return holes
    for sign,z in [(-1.,-GABLE),(1.,.0)]:
        # A stripe of gilding between mouldings. The sill is narrow
        # enough to clear the webs of the transverse end ribs.
        def embossed(q,a,b,c):
            lo,hi=sorted([z+sign*a,z+sign*b])
            course(m,q,lo,hi,c,GRAPHITE,COPPER)
        # Set within the end face. Add relief to the room side only.
        if sign<0:continue
        for y,r,c in [(22.,21.,LEAD),(59.,44.,COPPER),(116.,13.,GOLD),(193.,24.,ALGAE)]:
            embossed(box(-4344.,y,4344.,y+r),.0,14. if r>20. else 6.,c)
        if l==0:
            foil=[line(i,.125)for i in range(17)]
            embossed(Polygon(foil),.0,14.,BRONZE)
            embossed(Polygon([line(i,.109)for i in range(17)]),14.,18.,GOLD)
            embossed(Polygon([line(i,.097)for i in range(17)]),18.,22.,ENAMEL)
            ray=Polygon([line(i,.065)for i in range(17)])
            embossed(ray,22.,27.,BAND)
            for j in range(-9,10):
                bead(m,j*439.,161.,.0,19.,12.,(BRONZE,GOLD,GILT),6)
    return holes
def build(l=0):
    m=shell(l!=2)
    holes=metal(m,l)
    if l!=2:crystal(m,.891,.187)
    for panel,shade in holes:
        p=panel.buffer(-.173,join_style='mitre',mitre_limit=7.)
        assert p.area>90.
        if l<2:course(m,p,DEPOT-2.45,DEPOT+2.45,shade)
        else:
            # Two opposed faces at distance. No volume scattering.
            course(m,p,DEPOT-2.2,DEPOT+2.2,tint(shade,.841))
    return m
def make(add):
    add(NAME[3:],'Garden lunette','Architecture',
      'window glass fanlight garden barrel arcade arch iron coloured stained tympanum skylight sunburst',
      'The upper end wall of a glass arcade. The pivot marks the centre of the moulded inner face at the head of the wall. Face positive Z into the room.',
      build,(18.,11.),summary='A low sunburst of amber tongues, sea-green shoulders and clear lights. Sixteen iron divisions follow the outer glazing bars.',
      base=('near','Close'),states=[('room','Room','A simpler division of the two coloured bands.',lambda:build(1)),
          ('distant','Distance','Keep the fan and border in opaque colour.',lambda:build(2))])
