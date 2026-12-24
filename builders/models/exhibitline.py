"""A gallery cord and turned standard. Pitch 1.464 m between standards.
Two flat mounting lands survive at each LOD. The short sleeves
start on those planes and the braid drops under its own weight."""
from mesh import *
from build import part
from scipy.optimize import brentq

STEP=1.464
BAND=.781
TIP=.028
PLY=STEP*.5-TIP
START=PLY-.039
FALL=.187
DEPTH=.010
TAIL=brentq(lambda r:r*(math.cosh(START/r)-1.)-FALL,.21,3.)

CHOC='49332c'
AUBURN='844e30'
AGED='aa7642'
WARM='d2954d'
SUN='f1bb64'
ECHO='f7cf87'
def post(level=0):
    # Long central facet with a high narrow waist, then a flared
    # petal collar. Separate highlight rims at the foot and finial.
    m=Mesh(rough=.344,metal=.71)
    n=[12,8,6][level]
    def turn(profile,indices=None,smooth=True,ends=(False,False),N=n):
        if indices is not None:profile=[profile[i] for i in indices[level]]
        m.lathe(O,[(r*.001,h*.001,c)for r,h,c in profile],N,AGED,phase=pi/N,smooth=smooth,caps=ends)
    foot=[
        (107,0,CHOC),(110,4,CHOC),(110,12,AUBURN),(108,15,ECHO),(102,18,WARM),
        (98,18,CHOC),(94,23,AGED),(87,25,AUBURN),(53,29,AGED),(42,38,SUN),
        (32,49,WARM),(27,66,AGED),(25,68,CHOC)]
    turn(foot,[range(13),(0,2,3,5,7,8,10,12),(0,3,8,12)],ends=(True,False))
    shaft=[(25,68,CHOC),(27,71,SUN),(27,78,AGED),(22,82,CHOC),(21,95,WARM),
       (17,205,AGED),(15,626,AGED),(17,683,SUN),(18,698,AGED),(17,700,CHOC),
       (21,704,ECHO),(21,707,WARM),(19,711,AUBURN),(23,733,WARM),(29,753,AGED),
       (29,755,CHOC)]
    turn(shaft,[range(16),(0,1,3,5,7,10,12,14,15),(0,5,6,12,15)])
    # The sockets land on planar mounting flats, even at distance.
    # Hold the same section count across the two transition rings.
    N=n
    edge=TIP*1e3/cos(pi/N)
    profile=[(29,755,CHOC),(edge,759,ECHO),(edge,765,AUBURN),
            (edge,797,AGED),(edge,801,ECHO),(26,805,CHOC)]
    turn(profile,[range(6),(0,1,2,3,4,5),(0,1,4,5)],False)
    knob=[(26,805,CHOC),(19,808,AUBURN),(15,814,CHOC),(20,818,SUN),
          (29,826,AGED),(35,841,WARM),(34,852,SUN),
          (27,866,WARM),(16,875,SUN),(0,879,ECHO)]
    turn(knob,[range(10),(0,2,4,5,7,9),(0,2,5,7,9)])
    return m

def stations(l):
    # Socket section at delta=0 must hit the post in a single plane.
    # Swivel to the natural tangent by the far side of the ferrule.
    side=[6,5,4][l]
    d=math.atan(math.sinh(START/TAIL))
    rows=[(0.,0.,0.,.0072,CHOC),
        (.004,0.,0.,.0119,AGED),(.008,0.,0.,.0098,WARM),
        (.013,0.,.21*d,.0094,AUBURN),(.019,.001,.55*d,.0146,SUN),
        (.022,.002,.73*d,.0146,'9d6439'),(.031,.006,.94*d,.0135,'be7d40'),
        (.035,.008,d,.0141,ECHO),(.038,.0095,d,.014,AGED),(.039,DEPTH,d,.0116,'4f2024')]
    sides=[range(10),(0,2,4,6,8,9),(0,4,9)][l]
    left=[(V(-PLY+t,-h,0.),-th,r,c) for t,h,th,r,c in [rows[j] for j in sides]]
    # The rich centre hue is lighter on the free part of the rope.
    mid=[]
    for x in np.linspace(-START,START,[15,11,7][l])[1:-1]:
        h=FALL+DEPTH-TAIL*(math.cosh(x/TAIL)-1.)
        theta=math.atan(math.sinh(x/TAIL))
        mid.append((V(x,-h,0.),theta,.0116,blend('883036','b03a3b',h/(FALL+DEPTH))))
    right=[(q*V(-1.,1.,1.),-th,r,c)for q,th,r,c in reversed(left)]
    return left+mid+right,len(left),side
def braid():
    # Use a single tiny, padded patch once per segment, with a whole
    # number of diagonal turns per repetition. Only the near state
    # resolves the nap on the twisted cord.
    p=Paint(64,64,3)
    y,x=np.mgrid[0:192,0:192]+.5
    u=((x/3.-17.)/44.-(y/3.-12.)/48.)*3.
    spiral=np.maximum(.0,np.cos(tau*u)*.5+.5)**3.
    cloth=232.+6.*np.sin(u*tau*5.)+5.*np.cos(u*tau*8.)-69.*spiral
    cloth+=np.random.default_rng(97343).normal(0.,5.,cloth.shape)
    cloth[x<38.]=255.
    p.im=Image.fromarray(np.uint8(np.clip(cloth,0,255))).convert('RGB')
    return p

def rope(level=0):
    # Sections are perpendicular to the true curve. Keep the two open
    # ends for mounting. A rotated highlight follows the three lays.
    m=Mesh(rough=.625,paint=braid() if level==0 else None)
    rows,count,side=stations(level)
    last=None
    for j,(center,theta,r,col)in enumerate(rows):
        e=V(-sin(theta),cos(theta),0.)
        normals=circle(side)@np.array([e,Z])
        ring=center+r*normals
        band=count<=j<len(rows)-count
        cols=colors(col,side)
        if band:
            if level==0:cols*=1.125
            cols*=np.array([1.+.135*cos(3.*tau*k/side-.974*j+.584)for k in range(side)])[:,None]
        if last is not None:
            for k in range(side):
                t=(k+1)%side
                # Hard edges around the sleeve, soft around the braid.
                edge=count<=j<=len(rows)-count
                patch=None
                if edge and level==0:
                    v=17.+k*44./side;w=v+44./side
                    patch=[(v,12.),(w,12.),(w,60.),(v,60.)]
                m.face([last[k],last[t],ring[t],ring[k]],[shade[k],shade[t],cols[t],cols[k]],
                       normals[k]+normals[t],uv=patch,norm=[old[k],old[t],normals[t],normals[k]] if edge else None)
        old=normals;last=ring;shade=cols
    return m
def rail(l=0,segments=1):
    state=[None,'room','distant'][l]
    return [part('finial-post',(j-segments*.5)*STEP,state=state)for j in range(segments+1)]+[
         part('velvet-cord',(j-(segments-1)*.5)*STEP,BAND,state=state)for j in range(segments)]
def make(add):
    add('finial-post','Brass gallery post','Furniture','gallery museum display stanchion barrier exhibition brass standard queue reception hall velvet',
        'Weighted foot and turned ball. Centre of base at grade. Mount a rope 781 mm high on either flat, 28 mm from the shaft axis.',
        post,(26,9),base=('near','Turned brass'),states=[
            ('room','Room','Keep the bead and collar.',lambda:post(1)),
            ('distant','Distant','The land for a rope stays 28 mm out.',lambda:post(2))])
    add('velvet-cord','Claret gallery cord','Objects','velvet cord museum gallery rail barrier rope catenary queue drape brass exhibition',
        'A hanging length with two swivel ferrules. Pivot halfway between the two mounting faces, each 704 mm out along X. Drops 197 mm on centre.',
        rope,(28,19),base=('near','With ferrules'),states=[
            ('room','Room','Ten curved segments and simpler shoulders.',lambda:rope(1)),
            ('distant','Distant','Four-sided lay and short end fittings.',lambda:rope(2))])
    add('velvet-line', 'Velvet barrier', 'Furniture',
        'queue gallery brass rail posts rope velvet museum exhibition cord low-poly',
        'Two brass standards on 1.464 m centres and one claret cord. Extend in either direction by the same pitch and share the last post.',
        rail(0), (19.0, 14),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Two brass standards on 1.464 m centres and one claret cord. Extend in either direction by the same pitch and share the last post.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', rail(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', rail(2)),
        ])
