"""A glazed-ware stand for a strip of wall. Shelf heights measured
on the upper arris. Rear uprights, two open feet and paired ogee
brackets leave the vessel silhouettes visible through the sides."""
from pinework import *
from closework import stock

STAND='jug-stand'
LEVELS=(.191,.497,.786,1.044,1.301,1.581,1.876,2.166)
STILE=.172
BACK=.038
HEIGHT=2.166
WALL=.216
DEPTH=.287
SEAT=.0235
FACE='b29885'
WARM='d5b394'
PITH='7e6050'
@lru_cache
def fumed():
    d,n,o=aged(451)
    def down(im,w):return im.convert('RGB').resize((w,w),Image.Resampling.LANCZOS)
    color=down(d,320).quantize(192,dither=Image.Dither.NONE)
    return color,down(n,256),down(o,160)

def brace(m,post,y,l,i,foot=False):
    # A quadrant cut from a rectangular blank. Fan each of the two
    # visible side faces from the right angle at the back of the tenon.
    sign=-1 if foot else 1
    if foot:
        depth=DEPTH-.009
        curve=[(.038,.000),(.038,.1675),(.064,.1675),(.071,.118),(.087,.081),
               (.119,.052),(.152,.042),(.219,.0425),(.235,.043),(.263,.044),(.278,.029),(.278,.0)]
        if l:curve=[(.038,.0),(.038,.1675),(.069,.1675),(.099,.062),(.266,.044),(.278,.0)]
        shade='ac8972'
        b=.023
    else:
        depth=.215
        curve=[(.038,.0),(.038,.115),(.056,.115),(.063,.108),(.064,.089),
               (.077,.065),(.099,.046),(.131,.038),(.153,.037),(.171,.027),(.211,.023),(.215,.014),(.215,.0)]
        if l:curve=[(.038,.0),(.038,.111),(.063,.111),(.085,.049),(.209,.014),(.21,.0)]
        shade='a4826b'
        b=.015
    points=np.array([V(post,y-sign*h,z)for z,h in curve])
    fraction=m.tile/PITCH
    uv=[((.482+i*.063+z)*fraction,(h+.0184*i)*fraction)for z,h in curve]
    for turn in [-1,1]:
        strip=points+X*b*turn
        for j in range(1,len(curve)-1):
            m.face(strip[[0,j,j+1]],shade,X*turn,uv=[uv[k]for k in [0,j,j+1]])
    for j,(a,c)in enumerate(zip(points[1:],points[2:])):
        # The flat ends sit against the post and underside of the shelf.
        if foot and j==0:continue
        outward=V(0.,-sign*(c[2]-a[2]),sign*(c[1]-a[1]))
        m.face([a-X*b,a+X*b,c+X*b,c-X*b],PITH,outward,
            uv=uvbox(.132*fraction,(.31*i+.027*j)*fraction,b*2*fraction,np.linalg.norm(c-a)*fraction))
def mould(m,level,j):
    y=LEVELS[j]
    cap=j==len(LEVELS)-1
    end=WALL if cap else WALL-.007
    start=.0 if cap else BACK
    front=DEPTH if cap else DEPTH-.006
    p=V(0.,y-.5*SEAT,.5*(front+start))
    dim=V(2*end,SEAT,front-start)
    if level==2:
        m.box(p,dim,'87644a')
        return
    # Carry the corner bevel all the way round. The aged quarter bead
    # is below the edge so every version has an identical seating plane.
    plank(m,p,dim,color=('caa281','c29d87','c9ac92')[j%3],
          phase=(.27*j,.19*j),radius=.0 if level==1 else .00242)
    if level==0:
        tr=V(0.,y-.0181,front+.003)
        plank(m,tr,V(2*end-.0045,.0069,.006),color='ae876e',phase=(.347*j,.164*j),radius=.00182,skip='z')

def frame(level=0):
    m=Mesh(rough=.735) if level==2 else stock(fumed(),level==1,.723)
    if level<2:m.ao=.136
    hh=HEIGHT-SEAT
    for s in (-1.,1.):
        x=s*STILE
        at=V(x,.5*hh,.5*BACK);size=V(.046,hh,BACK)
        if level==2:
            m.box(at,size,'684836',skip='Y')
            m.box(V(x,.019,.153),V(.046,.038,.23),'795536',skip='z')
            m.box(V(x,.10275,.053),V(.046,.1295,.03),'714e39',skip='Yyz')
        else:
            plank(m,at,size,axis=1,radius=(0. if level else .0022),color=FACE,phase=(.243*s,.411*s),skip='X')
            brace(m,x,.0,level,0,True)
            for j,h in enumerate(LEVELS[1:],1):
                brace(m,x,h-SEAT,level,j)
            if not level:
                for j,h in enumerate(LEVELS):
                    # The small iron nails are let into the leading edge.
                    v=V(x,h-.00866,DEPTH-(0. if j==len(LEVELS)-1 else .006))
                    m.cylinder(v,v+.0011*Z,(.00342,.00316),'624837',5,caps=(False,True),smooth=False)
    for j in range(len(LEVELS)):mould(m,level,j)
    for j in (0,3,6):
        p=V(0,LEVELS[j]-.0395,BACK*.5);s=V(2*STILE-.046,.079,.016)
        if level==2:m.box(p,s,'593725',skip='xX')
        else:plank(m,p,s,color='846952',phase=(j*.246,.083*j),radius=.0 if level else .00139,skip='xX')
    return m

def make(add):
    add(STAND,'Bracketed jug stand','Furniture','oak timber bracket shelf kitchen workshop jug pots display shelf wall rack ware shop counter pottery',
          'Eight narrow shelves on a pair of carved feet. The back centre at floor height is the pivot. Upper faces at 191, 497, 786, 1044, 1301, 1581, 1876 and 2166 mm.',
          frame,(25.,11.),states=[
            ('room','Room','Faceted brackets and a smaller oak map on the same bearing planes.',lambda:frame(1)),
            ('distant','Distant','Simple oak silhouette and eight level boards.',lambda:frame(2))],
          summary='One draw. Centre pots at Z 159 mm. Keep the two outer 6 cm free for the brackets under the next shelf.')
