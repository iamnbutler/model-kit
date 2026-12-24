"""Lift-off plate glass over an upholstered base. Design the outer
rail and the inner bearing as separate flat bands. No painted room.
The origin of the cover is the same as the centre of the lining.
"""
from finishset import *
from finish import Surface,Pixels,matte
from joinery import timber,grain
from build import part
from metalpress import pressing
GLASS=(.534,.358,.252)
PANE=.004
DECK=.044
HEAD=.978
INK='24474c';PITCH='263a43';CLOVE='693923';SHADE='452820';IVY='44635d'
TOPAZ='cc9049';SHINE='ffdb89';AMBER='a06935';BLUE='2e5056'
def surround(m,rows):
    all=[]
    for w,d,h,cham,*_ in rows:
        all.append(np.array([V(x,h,z) for x,z in rect(w,d,cham)])*.001)
    for k,(p,q) in enumerate(zip(all,all[1:])):
        colour=rows[k+1][4]
        for i in range(len(p)):
            j=(i+1)%len(p)
            # A walk around XZ from front left looks clockwise from
            # overhead. Go up first to give the outer face its normal.
            m.face([p[i],q[i],q[j],p[j]],colour)
    return all[0],all[-1]
def caprail(m,w,d,h,c,thin):
    # A slim brass channel protects the top arris and leaves the
    # centre unobstructed. Bevel and return on the thicker cover.
    m.next_material(dict(name='Brass keeper',pbrMetallicRoughness=dict(metallicFactor=.691,roughnessFactor=.348)))
    if thin:
        surround(m,[(w+1.8,d+1.8,h-4,c+.5),(w+1.8,d+1.8,h+1.86,c+.5,TOPAZ),
                    (w-9,d-9,h+1.86,c-2.8,SHINE)])
        # The upper glass face meets the vertical return.
        surround(m,[(w-9,d-9,h+1.86,c-2.8),(w-9,d-9,h,c-2.8,AMBER)])
    else:
        brim=[(w+3.4,d+3.4,h-4.85,c+1.),(w+3.4,d+3.4,h+1.61,c+1.,TOPAZ),
               (w+2.3,d+2.3,h+2.19,c+.65,SHINE),(w-11,d-11,h+2.19,c-3.23,'d19c52'),
               (w-11,d-11,h,c-3.23,AMBER),(w+.14,d+.14,h,c+.041,'b77c35'),
               (w+.14,d+.14,h-4.85,c+.041,TOPAZ),(w+3.4,d+3.4,h-4.85,c+1.,AMBER)]
        surround(m,brim)
    for s in (-1.,1.):
        for t in (-1.,1.):
            n=unit(s*X+t*Z)
            f=unit(np.cross(Y,n))
            R=np.column_stack((f,Y,n))
            edge=V(s*(w-c),0.,t*(d-c))*.0005
            line=h*.001-(.004 if thin else .00485)
            if thin:
                m.box(edge+n*.00066+line*.5*Y,(.0051,line,.00118),TOPAZ,R=R)
            else:
                m.box(edge+n*.000865+line*.5*Y,(.00638,line,.00173),TOPAZ,R=R)
                for e in (.0073,line-.0067):
                    m.box(edge+n*.00207+e*Y,(.00775,.009,.00132),SHINE,R=R)
    return m
def pane(light=False):
    w,d,h=(u*1.e3 for u in GLASS)
    c=10.
    if light:
        m=Finishes(clear('Single surface plate',thickness=0.,amount=.997,polish=.048),both=True)
        base,cap=surround(m,[(w,d,0,c),(w,d,h,c,'ffffff')])
        m.face(cap,'ffffff',Y)
        return caprail(m,w,d,h,c,light)
    m=Finishes(clear('Bevelled plate',thickness=PANE,polish=.043,amount=.997,
                       colour=(.758,.943,.924),depth=.128))
    p,q=surround(m,[(w-1.4,d-1.4,0,c-.4),(w,d,.71,c,'def3ef'),
             (w,d,h-1.92,c,'ffffff'),(w-3.84,d-3.84,h,c-1.16,'effcfa')])
    inside,bottom=surround(m,[(w-8,d-8,h-4,c-2.35),(w-8,d-8,0,c-2.35,'ffffff')])
    m.face(q,'ffffff',Y)
    m.face(inside,'ffffff',-Y)
    for i in range(len(p)):
        j=(i+1)%len(p)
        m.face([p[i],p[j],bottom[j],bottom[i]],'ebf8f4',-Y)
    return caprail(m,w,d,h,c,light)
@lru_cache
def woodskin(l):
    image=grain().image().convert('RGB')
    # Region x<14 holds small metalwork and flat walnut edges.
    image.paste((255,255,255),(0,0,13,256))
    n=(256,128,64)[l]
    y,x=np.mgrid[:128,:128]
    metal=(x<6)&(y<53)
    return (image.resize((n,n),Image.Resampling.LANCZOS).quantize((115,70,32)[l],dither=Image.Dither.NONE),
            matte(np.where(metal,.307,.581),metal=metal*.742))
def support(l):
    im,orm=woodskin(l)
    m=Surface(ao=[.052,.037,0.][l],paint=Pixels(im),orm=orm,repeat=False)
    m.lod=l
    return m
def reduce_texel(m):
    if m.lod:
        for _,_,uv,*_ in m.faces:uv/=2**m.lod
    return m
def stand(l=0):
    m=support(l)
    # All four legs meet the same sockets. The edge of the top board
    # and the tenons underneath are covered by a brass reveal.
    for j,(s,g) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
        x=s*.242;z=g*.156
        if l==2:
            timber(m,V(x,.465,z),(.048,.930,.048),INK,j)
            continue
        p=[(0.,0.,AMBER),(16.,0.,TOPAZ),(19.,8.,AMBER),(18.,27.,SHINE),
           (16.,33.,PITCH),(18.,163.,INK),(23.,171.,IVY),(24.,185.,PITCH),
           (20.,193.,AMBER),(17.,238.,INK),(13.,306.,INK),(20.,601.,INK),
           (24.,731.,IVY),(26.,748.,INK),(21.,766.,SHADE),(23.,780.,AMBER),
           (29.,787.,TOPAZ),(30.,796.,SHINE),(27.,807.,PITCH),(24.,832.,INK)]
        if l:p=[p[i]for i in (0,1,3,5,7,10,12,15,17,19)]
        prof=[(r,h,c,6. if c in (AMBER,SHINE,TOPAZ) else 191.) for r,h,c in p]
        pressing(m,prof,8 if not l else 6,axis=Y,at=V(x,0.,z),u=(4.,9.),phase=pi/8)
        timber(m,V(x,.881,z),(.056,.098,.056),INK,j,skip='Y')
    for s in (-1,1):
        b=.028 if l!=2 else .024
        timber(m,V(0.,.891,s*.156),(.484-2*b,.078,.028),BLUE,1,trim='Z' if s==1 else 'z',skip='xX')
        timber(m,V(s*.242,.891,0.),(.028,.078,.312-2*b),INK,3,skip='zZ')
        timber(m,V(s*.242,.178,0.),(.024,.024,.283),INK,2,skip='zZ')
    timber(m,V(0.,.178,0.),(.46,.023,.021),IVY,5,skip='xX')
    if not l:m.box(V(0.,.178,.0),(.112,.0246,.032),TOPAZ,b=.0038)
    timber(m,V(0.,.941,0.),(.587,.022,.413),INK,2)
    m.box(V(0.,.954,0.),(.608,.004,.434),AMBER)
    timber(m,V(0.,.967,0.),(.618,.022,.444),CLOVE,4)
    return reduce_texel(m)
def cushion(l=0):
    m=support(l)
    timber(m,V(0,.010,0),(.602,.020,.424),SHADE,2)
    m.box(V(0.,.0215,0.),(.587,.003,.411),TOPAZ)
    timber(m,V(0.,.029,0),(.576,.012,.400),CLOVE,1)
    m.box(V(0.,.0395,0),(.570,.009,.394),PITCH,skip='Y')
    atlas=[(6.,196.)]*4
    m.plane(V(0.,.044,0.),.570,.394,'213943',Y,uv=atlas)
    # Edge bead outlining the area where the glass sits. Only the
    # narrow gold strip projects, well outside the glass footprint.
    for s in [-1,1]:
        m.box(V(.278*s,.0449,0),(.005,.0018,.387),AMBER)
        m.box(V(0,.0449,.191*s),(.551,.0018,.005),TOPAZ)
    if not l:
        for x in (-.278,.278):
            for z in (-.191,.191):m.cylinder(V(x,.04567,z),V(x,.047,z),(.0023,.00174),SHINE,7)
    return reduce_texel(m)

ANGLE=-57.
TICKET=(.152,.058)
def lean():
    Q=rot(ANGLE,X)
    return Q@V(0.,.031,.0),Q
def mount(l=0):
    m=Mesh(ao=.021,rough=.337,metal=.707)
    # Triangular folded brass. The lower edge is the origin.
    w=.164
    Q=rot(ANGLE,X)
    toe=O
    head=Q@V(0.,.062,0.)
    foot=V(0.,0.,-.060)
    left=X*w*.5
    for a,b,c in [(toe,head,'d29148'),(head,foot,'ab763e'),(foot,toe,'774326')]:
        v=unit(b-a)
        m.face([a-left,a+left,b+left,b-left],c,np.cross(X,v))
    for s in (-1,1):m.face([toe+left*s,head+left*s,foot+left*s],'8f6033',X*s)
    if not l:
        p,r=lean()
        for x in (-.079,.079):
            for y in (-.024,.024):
                a=p+r@V(x,y,-.00048)
                m.cylinder(a,a+.00116*(r@Z),(.00156,.00119),SHINE,7)
    return m
def fitted(l=0,cover=True):
    s=(None,'room','distant')[l]
    return [part('ebon-stand',state=s),part('velvet-dais',0.,HEAD,state=s),
        *([part('plate-hood',0.,HEAD+DECK,state='thin' if l else None)] if cover else [])]
def make(add):
    add('ebon-stand','Gilt stretcher display stand','Furniture',
        'display table furniture museum wooden counter stand turned lamp hall pedestal plinth',
        'Deep green legs with brass collars, a low stretcher and a striped apron. Flat walnut top at 978 mm, 618 × 444 mm.',
        stand,(27,13),base=('near','Near'),states=[
          ('room','Room','Faceted collars.',lambda:stand(1)),
          ('distant','Distant','Straight legs for rows of stands.',lambda:stand(2))])
    add('velvet-dais','Velvet display plinth','Furniture',
        'cushion felt museum jewellery shop glass plinth display stand presentation tray',
        'Dark velvet with a thin brass line around the rim. Bearing surface 44 mm above the underside. The gilt line leaves room for a glass hood.',
        cushion,(26,33),base=('near','Near'),states=[
         ('room','Room','Simpler edge.',lambda:cushion(1)),('distant','Distant','Small grain texture.',lambda:cushion(2))])
    add('plate-hood','Plate glass display hood','Objects',
        'display glass vitrine cover cabinet case glassware display museum exhibition bevel transmission cloche',
        'A lift-off cover in 4 mm polished plate with a brass keeper around the top. Inside space 526 × 350 mm, 248 mm high. Origin at the centre of the footprint.',
        pane,(28,17),base=('bevel','Thick plate'),states=[
         ('thin','Thin','Single two-sided shell for a more distant display.',lambda:pane(True))])
    add('label-block','Small brass ticket rest','Objects',
        'name ticket label card business desk brass wedge stand display museum placard',
        'An angled brass rest for 152 × 58 mm cards. Place the centre 31 mm along the sloping face, pitched −57 degrees about X. Pivot at the front edge.',
        mount,(24,31),base=('near','Near'),states=[
         ('distant','Plain','Solid silhouette without pins.',lambda:mount(1))])
    add('vitrine', 'Table vitrine', 'Furniture',
        'display glass table hood pedestal cabinet museum gallery case exhibition shop window low-poly',
        'Removable cover and plinth on a matching table. The centre of the blue velvet is at Y 1.022 m.',
        fitted(0), (29, 17),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Removable cover and plinth on a matching table. The centre of the blue velvet is at Y 1.022 m.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', fitted(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', fitted(2)),
        ])
