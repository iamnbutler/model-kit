"""A sidelight with a lower sash that can be taken out for deliveries.
Two solid rebates in the jamb protect the glass. Removable brass-pinned
beads on the room side return the opening to use as a display window.
The transom stays glazed. Position the replaceable plate from the sill."""
from workshopdoor import *
from finishset import clear,Finishes
from revolving import split,join
from brassing import slotted
from mesh import Mesh
from build import part

BREADTH=.720
HIGH=1.172
SILL=.066
DEPTH_GLASS=.0076
EXTENT=.35986

def border(p,wide,high,thin):
    # An applied double pinstripe and quarter sunbursts, all in a
    # single untextured foil draw. Seen from outside through the glass.
    z=-.000102 if thin else -DEPTH_GLASS/2.-.000041
    tone='846038'
    def field(pts,c):
        p.face([V(x,y,z)for x,y in pts],c,-Z)
    for a,d,col in [(.024,.0095,'546251')] if thin else [(.021,.0057,'5a5939'),(.0298,.0034,'c79751')]:
        lo=-wide/2+a
        hi=-lo
        b=high-a
        field([(lo,a),(hi,a),(hi-d,a+d),(lo+d,a+d)],col)
        field([(lo,b),(lo+d,b-d),(hi-d,b-d),(hi,b)],col)
        field([(lo,b),(lo,a),(lo+d,a+d),(lo+d,b-d)],col)
        field([(hi,a),(hi,b),(hi-d,b-d),(hi-d,a+d)],col)
    if thin:return
    for i in [-1,1]:
        for j in [-1,1]:
            def at(x,y):
                v=.0349+y
                return i*(wide*.5-.0349-x),v if j==1 else high-v
            def arc(r,a):return at(r*math.cos(a),r*math.sin(a))
            field([at(.0,.0),at(.018,.006),at(.025,.025),at(.006,.018)],'b58639')
            for n in range(7):
                lo=n*pi/14;hi=lo+pi/14
                field([arc(.042,lo),arc(.047,lo),arc(.047,hi),arc(.042,hi)],'ae7c3a')
                t=(lo+hi)/2
                r=.063+.006*(3-abs(n-3))
                field([arc(.05,t),arc(.056,t-.086),arc(r,t),arc(.056,t+.086)],'995f2f' if n%2 else 'ce9b4c')

def plate(style='polished'):
    thin=style=='thin'
    info=clear('Glass',ior=1.515,polish=.011 if style!='cloud' else .431,
         amount=.992 if style!='cloud' else .882,
         thickness=0. if thin else DEPTH_GLASS,colour=(.636,.923,.84),depth=.116)
    if thin:info.update(doubleSided=True)
    p=Finishes(info)
    wide=EXTENT*2;high=HIGH-.00021
    at=Y*high*.5
    if thin:p.plane(at,wide,high,'ffffff')
    else:
        p.box(at,V(wide,high,DEPTH_GLASS),'ffffff',b=.00084,
            tones={'x':'a2c7aa','X':'aecdb5','y':'a6c4a7','Y':'c6dfca'})
    p.next_material(dict(name='Gilding',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=.615,roughnessFactor=.317)))
    border(p,wide,high,thin)
    return p

def post(lev=0,closed=False):
    # Separate stops on the outside are fixed. Only the room side
    # carries slotted brass screw heads. The plate lifts out that way.
    kit=Mechanism(bases(lev));wood,metal,glass=kit.fixed.values()
    top=SIDE_H-.061
    w=SIDELIGHT*.5;ins=BREADTH*.5
    rail(wood,lev,(0,SILL/2,0),(SIDELIGHT,SILL,.371),SUN,.0035)
    member(wood,lev,-w,top,w,SIDE_H,.13,0,TAN)
    for x in [-w,ins]:member(wood,lev,x,SILL,x+.058,top,.124,0,CORE,.0027,'xX')
    member(wood,lev,-ins,1.238,ins,1.287,.066,0,SUN,.0024,'xX')
    lights(kit.fixed,lev,-ins,1.287,2.*ins,top-1.287,3 if lev<2 else 1,bar=.022)
    if lev==2:return kit
    if not lev:
        for side in (-1,1):
            member(wood,lev,-w+.006,.044,w-.006,.056,.014,side*.189,CORE,.0017)
            member(wood,lev,-w+.002,top+.012,w-.002,top+.023,.015,side*.067,CORE,.0023)
    for side in [1,-1] if closed else [1]:
        width=.014;z=side*(.008537+DEPTH_GLASS*.5)
        for a in [-ins,ins-width]:
            member(wood,lev,a,SILL,a+width,SILL+HIGH,.017,z,SUN if side==1 else TAN,.0021,'xX')
        for h in [SILL,SILL+HIGH-width]:
            member(wood,lev,-ins+width,h,ins-width,h+width,.017,z,SUN,.00196,'xX')
        if lev or side==1:continue
        for ss in (-1,1):
            for h in [.206,.647,1.083]:
                slotted(metal,V(ss*(ins-width/2),h,z-.0085),-Z,.00406)
    if not lev and not closed:
        # Through hatch. A narrow rub strip protects the sill and
        # sits entirely inside its face, clear of the outdoor rebate.
        metal.box(V(.0,.06683,-.098),(.633,.00166,.053),BRASS,b=.00036)
        for x in [-.292,-.107,.107,.292]:
            slotted(metal,V(x,.06766,-.098),Y,.00394)
    return kit

def light(lev=0,glass=None):
    return [part('display-hatch',state=['beaded','beaded-room','distant'][lev]),
            part('display-plate',0,SILL+.000002,0,state=glass or ('thin' if lev else None))]

def make(add):
    add('display-hatch','Oak delivery hatch','Architecture',
        'shop display serving counter hatch opening street oak mullion transom sidelight',
        'An open counter under three little lights. A brass strip along the sill takes the knocks from parcels. Switch to the beaded frame for removable glazing.',
        post,(146,12),base=('counter','Open counter'),states=[
            ('beaded','Display frame','Inside bead held with six brass screws. Insert the plate 66 mm up from the origin.',lambda:post(0,True)),
            ('beaded-room','Display frame in a room','Plain rebates and lighter joinery.',lambda:post(1,True)),
            ('room','Counter in a room','A lighter open counter.',lambda:post(1)),
            ('distant','Distant','Top light and outside members only.',lambda:post(2))],
        summary='Bottom centre of sill. Fits an 836 by 1530 mm opening. The lower field accepts a separate plate or can be left open. Street is +Z.')
    add('display-plate','Polished display plate','Architecture',
        'clear glass display shop window panel frosted polished silicate hatch transmission',
        'A polished sheet with a green edge, two bands of foil and a tiny sunburst in each corner. Bottom centre at zero. The two parallel faces transmit and reflect the surrounding scene.',
        plate,(41,17),base=('polished','Polished'),states=[
            ('cloud','Ground','Diffuses the light for a privacy screen.',lambda:plate('cloud')),
            ('thin','Single sheet','Two triangles of glass with a plain border for long elevations.',lambda:plate('thin'))],
        summary='719.72 by 1171.79 by 7.6 mm. Appearance depends on renderer support for transmission and reflected rays.')
    add('plate-window', 'Plate glass display', 'Architecture',
        'oak shop glass panel hatch window street display low-poly',
        'A removable display panel between two strips of oak. Rippled top lights remain in place when the pane is removed.',
        light(0, None), (153, 15),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('plate', 'Plate glass', 'A removable display panel between two strips of oak. Rippled top lights remain in place when the pane is removed.'),
            ('room', 'Plate glass, room', 'Lighter parts at the same placements, for the far side of a room.', light(1, None)),
            ('ground', 'Ground glass', 'Ground glass display.', light(0, 'cloud')),
        ])
