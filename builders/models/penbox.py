"""A long sycamore box with a recessed slide and a baize floor.
Lid staves, brass pins and the thumb piece use the same inlay sheet.
The recess is open at the negative X end. Dimensions in metres.
"""
from mesh import *
from closework import plane_field,cloud,quantise
from finish import Pixels
from build import part
import random

BASE=.005
REST=.0062
TOP=.0315
TRIP=.207
LID=.0235
CHERRY='8d4f32'
SEPIA='603621'
TAN='c38150'
BRASS='c68f44'
PITH='f7d591'
SHADOW='49322a'
VELVET='315958'
@lru_cache
def sides():
    n=384
    y,x=np.mgrid[:n,:n]+.5
    rng=random.Random(528)
    # One plank supplies the leaves and slender edges of all sizes.
    curl=plane_field(n,595,[(1.76,56,7.9),(.36,9.4,3.9),(3.1,47,51)])
    grade=plane_field(n,264,[(.77,37,12.1),(.46,22,3.72),(.39,7.29,.72)])
    knots=plane_field(n,145,[(.64,3.24,.32),(.81,6.8,.5),(.51,16.3,.82)])
    s=cloud(n,39,[(.57,.27),(.69,.76)])
    rays=np.cos(tau*(y+curl)*.087+.89*grade)+.614*np.sin(tau*(y+curl)*.293)
    tinting=.92+.027*grade+.021*rays+.034*knots+.022*s
    plies=rgb('ffddbe')+(rgb('edc494')-rgb('ffddbe'))*np.clip(.54-.31*grade,0.,1.)[:,:,None]
    pix=np.clip(np.rint(tinting[:,:,None]*plies),0,255).astype('uint8')
    pix[:151]=(pix[:151]*V(.728,.521,.39)).astype('uint8')
    f=Paint(384,384,ss=3,bg='ffffff')
    f.im.paste(Image.fromarray(pix).resize((384*3,384*3),Image.Resampling.BICUBIC))
    # The floor is mottled green baize, with a few pinholes in the nap.
    felt=np.clip(np.rint(rgb('c3dbbd')*(.87+.047*grade+.059*s+.012*rays)[:,:,None]),0,255).astype('uint8')
    f.im.paste(Image.fromarray(felt[:125]).resize((384*3,125*3)),(0,259*3))
    # Book-matched boxwood borders and a compass rose. Keep the rest of
    # the lid unmarked so it can be dressed as a pupil's pencil box too.
    for a,c,w in [(15,'71432d',2.7),(18,'ffe1a4',2.3),(21,'5b3929',.8),(27,'ffe3b1',1.6)]:
        f.line([(a,a),(384-a,a),(384-a,150-a),(a,150-a),(a,a)],c,w)
    for x in [22,362]:
        for y in [22,128]:
            f.poly([(x-7,y),(x,y-7),(x+7,y),(x,y+7)],'79523c')
            f.poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],'f7d292')
    c=V(202,75)
    for r,col in [(33,'965437'),(31,'ffeac7'),(28,'92532e'),(27,'c28749'),(22,'77503c')]:
        f.oval([*(c-r),*(c+r)],col)
    for j in range(8):
        a=j*tau/8
        v=V(cos(a),sin(a));w=V(-v[1],v[0])
        for sg in [-1,1]:
            r=28.3 if not j%2 else 16
            f.poly([c,c+v*7+w*sg*5,c+v*r],['f1c886','bf8453'][int(sg<0)])
    f.oval([*(c-3.31),*(c+3.31)],'ffe4b1')
    # Beside the plank: a warm golden sliver, cold pins and lip shade.
    for i,(a,b) in enumerate([('bb8559','fff3d0'),('5b3427','bc8b6b'),('89542c','e0b863')]):
        f.grad((296,152+33*i,382,181+33*i),a,b)
    f.fill((0,0,12,12),'ffffff')
    return f

def stave(m,at,size,stain=CHERRY,strip=0,rotate=False,skip='',art=None):
    uv={}
    for k,i,j in [('X',2,1),('x',2,1),('Y',0,2),('y',0,2),('Z',0,1),('z',0,1)]:
        if k in skip:continue
        if art and k in art:uv[k]=art[k];continue
        a,b=size[i],size[j]
        u=18+(3*strip+7*i)%34
        v=154+int((strip+j)*15)%47
        w=min(240,max(a,b)*1318)
        d=min(52,min(a,b)*1461)
        pts=uvbox(u,v,w,d)
        if b>a:pts=pts[1:]+pts[:1]
        uv[k]=pts
    m.box(at,size,stain,uvs=uv,skip=skip)

def slider(far=False):
    m=Mesh(paint=None if far else sides(),ao=.012,rough=.482)
    if far:
        m.box(V(0,.00245,0),(.245,.0049,.084),CHERRY,skip='y')
        m.box(V(-.097,.0069,0),(.008,.0055,.037),TAN)
        return m
    stave(m,O+Y*.00245,(.245,.0049,.084),'be9061',3,skip='Y')
    m.plane(Y*.0049,.245,.084,'fff6ed',Y,X,uv=uvbox(6,7,372,136))
    stave(m,V(-.095,.00731,0),(.009,.00482,.042),CHERRY,1,skip='y')
    for s in [-1,1]:
        z=s*.0161
        m.cylinder(V(-.095,.0082,z),V(-.095,.01015,z),.00143,BRASS,7,caps=(False,True))
        m.box(V(-.095,.01017,z),(.002,.00014,.000274),SEPIA,skip='y',R=rot(17+23*s))
    # Brass thumb plate inset into the cleat.
    m.box(V(-.095,.0098,0),(.0054,.00026,.021),PITH,skip='y',uvs={'Y':uvbox(301,156,74,21)})
    return m

def case(state='closed'):
    far=state=='distant'
    m=Mesh(paint=None if far else sides(),rough=.562,ao=.014 if not far else 0)
    w=.249
    d=.094
    if far:
        m.box(V(0,.0145,0),(w,.029,d),CHERRY,skip='Y')
        m.plane(V(0,.029,0),w,d,CHERRY,Y,X)
        m.box(V(-.095,.031,0),(.008,.005,.039),CHERRY,skip='y')
        return m
    stave(m,V(0,BASE/2,0),(w,BASE,d),CHERRY,1)
    # Through groove, 5.75 mm high. Right hand end stops the slide.
    for k in (-1,1):
        stave(m,V(0,.01425,.043*k),(w,.0185,.008),'ab724e',k+3,skip='y')
        stave(m,V(0,.026375,.045*k),(w,.00575,.004),'754934',4,skip='Yy')
        stave(m,V(0,.030375,.043*k),(w,.00225,.008),'cb8e5f',1)
    stave(m,V(-.121,.01425,0),(.007,.0185,.078),'aa6d46',3,skip='yZz')
    stave(m,V(.121,.01825,0),(.007,.0265,.078),'ac7546',2,skip='yZz')
    for s in (-1,1):
        m.box(V(0,.0056,.0203*s),(.235,.0012,.0374),VELVET,skip='yXxZz',
            uvs={'Y':uvbox(11,266+(s+1)*25,361,47)})
    stave(m,V(0,.0116,0),(.235,.0132,.0032),'b38150',2,skip='yXx')
    # The pins through the case ends belong to the rails, not the slide.
    for s in (-1,1):
        for x in [-.121,.121]:
            for y in [.0088,.0198]:
                p=V(x,y,.047*s)
                m.cylinder(p-.0007*s*Z,p+.00039*s*Z,.00129,BRASS,7,caps=(False,True))
    if state=='uncovered':return m
    pivot=V(-.00642,LID,0)
    if state=='slide':
        keys=[[0,0,0,0],[.174,0,0,0]]
        for t in np.linspace(0.,1.,15)[1:]:
            keys.append([.174+.811*t,-TRIP*t*t*(3-2*t),0,0])
        keys+=[[2.68-t,x,y,z] for t,x,y,z in keys[::-1]]
        m.slide(len(m.faces),'Sliding lid',pivot,keys)
    m.put(slider(),pivot-X*(TRIP if state=='drawn' else 0))
    return m

def make(add):
    add('brush-box','Divided brush box','Tools','box case wood drawing pencil brush paint storage lid brass marquetry inlay workshop artist sliding',
        'Two baize-lined channels, 235 × 37.4 mm. Rest objects at 6.2 mm, centred at Z ±20.3 mm. The lid slides toward −X. Centre of base at zero.',
        case,(19,38),base=('closed','Closed'),states=[
            ('drawn','Lid drawn out','The last 38 mm of lid stay in the grooves.',lambda:case('drawn')),
            ('uncovered','Lid removed','Use the separate slide for a tabletop arrangement.',lambda:case('uncovered')),
            ('slide','Slide open and shut','A 207 mm travel in grooved rails, returning in 2.68 seconds.',lambda:case('slide')),
            ('distant','Distant','Shut, for high shelves.',lambda:case('distant'))],
        summary='One material for the body and lid. Five and three-quarter millimetre grooves let the 4.9 mm slide withdraw to the left.')
    add('brush-box-lid','Inlaid box slide','Tools','lid brush paint pencil inlay brass slide cover wood case drawing',
        'The removable 245 × 84 mm cover. Lower face centred at the pivot. Seat in the brush box at X −6.42 mm, Y 23.5 mm.',
        slider,(-17,54))
