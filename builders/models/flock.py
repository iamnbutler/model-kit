"""Lock birds. Face towards +X. Rigid idle motion is optional."""
from mesh import *
from colors import *
from build import part
import random

def feather_paint(chick=False):
    p=Paint(256,128,bg='ffffff',ss=3)
    rng=random.Random(997)
    p.grad((0,15,151,128),'78503a' if not chick else 'a86c39','eabe7b' if not chick else 'ffdf6a')
    if not chick:
        # Tail coverts and breast spots. Scalloped, offset courses of feathers.
        for j in range(11):
            for k in range(19):
                x=k*8-j%2*4
                y=j*8+24+rng.uniform(-4,4)
                s=rng.uniform(.41,.78)*(.93 if x<91 else .63)
                vec=V(-s*9,s*8)
                p.poly([(x+7,y-7),V(x,y)+vec,V(x+2,y+4)+vec,(x+8,y+1)],tint('704634',rng.uniform(.85,1.17)+.041*j))
                p.line([(x+9,y-3),V(x+2,y+4)+vec,V(x,y)+vec],'d9a05e',1.28)
        p.grad((1,110,148,128),'c78e55','d5ac77')
        old=p.im.copy()
        for x in range(84,151):
            p.line([(x,15),(x,127)],blend('a86936','c99159',max(0,(x-110)/41)),1)
        box=p.coords((84,15,122,128))
        mask=Image.linear_gradient('L').rotate(90).resize((box[2]-box[0],box[3]-box[1]))
        p.im.paste(Image.composite(p.im.crop(box),old.crop(box),mask),(box[0],box[1]))
        for j in range(49):
            x=rng.uniform(109,142);y=rng.uniform(29,118)
            p.oval((x,y,x+2,y+4),rng.choice(['b77641','94552e','7d4d30','91582b']))
        p.grad((0,0,152,14),'8c542d','603832')
        for x in range(-4,155,9):
            p.line([(x,1),(x+1,6),(x+5,12),(x+9,14)],'ddad72',1.45)
        p.fill((0,0,13,13),ivory)
    else:
        p.poly([(0,15),(104,15),(109,31),(93,53),(79,68),(61,69),(39,52),(20,69),(0,62)],'55382c')
        old=p.im.copy()
        p.grad((85,18,150,127),'fff078','e9b442')
        box=p.coords((85,18,116,127))
        mask=Image.linear_gradient('L').rotate(90).resize((box[2]-box[0],box[3]-box[1]))
        p.im.paste(Image.composite(p.im.crop(box),old.crop(box),mask),(box[0],box[1]))
        p.oval((46,43,81,77),'f3c348')
        p.oval((6,43,32,67),yellow)
    # Side of the head, including the dark cap and eyebrow merging into the bill.
    p.grad((152,1,255,126),'925732' if not chick else '65402e','ecc48a' if not chick else 'ffde61')
    if chick:
        p.fill((152,34,255,128),'ffdd63')
        p.poly([(152,0),(255,0),(255,32),(239,31),(216,25),(184,36),(167,57),(152,88)],'623a2a')
    else:
        p.poly([(152,0),(255,0),(255,31),(230,30),(210,20),(185,31),(163,57),(152,63)],'48302a')
        for j in range(59):
            x=rng.uniform(154,242);y=rng.uniform(52,120)
            p.line([(x,y),(x+5,y-6)],rng.choice(['d2a159','b58050','efd290']),1.35)
        p.line([(158,59),(186,39),(217,29),(242,34),(253,45)],'ffdfa1',7)
        p.line([(162,68),(179,52),(200,40),(220,36),(241,41)],'8b5436',2)
    p.poly([(164,74),(186,48),(210,41),(222,40),(231,47),(240,53),(231,52),(228,51),(198,57),(179,65)],'54342e')
    p.line([(177,58),(217,45),(235,50)],'2f2528',3)
    # Eye and catch light, projected onto both sides.
    x=216;y=46
    r=5.34 if chick else 4.58
    for size,c in [(1.32,'e8b966'),(1.11,'372328'),(.88,'271d21')]:
        t=r*size
        p.oval((x-t,y-t*1.42,x+t,y+t*1.42),c)
    p.oval((x+.4,y-5.4,x+2.8,y-1.25),ivory)
    return p

def loft(m,rings,n,axis,c,paint=None,phase=0,smooth=True):
    """Elliptical sections normal to X for breasts, tails and bills or Y for a neck."""
    B=basis(axis,Y if axis is X else X)
    seq=circle(n,phase)
    rows=[(x,y,0)+np.outer(seq[:,0]*u,B[:,0])+np.outer(seq[:,1]*v,B[:,1]) for x,y,u,v in rings]
    group=object() if smooth else None
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            k=(j+1)%n
            points=[a[j],a[k],b[k],b[j]]
            cols=c(points) if callable(c) else c
            m.face(points,cols,uv=[paint(q) for q in points] if paint else None,smooth=group)
    for j in [0,-1]:
        row=rows[j]
        m.face(row,c(row) if callable(c) else c,axis*(-1 if j==0 else 1),uv=[paint(q) for q in row] if paint else None)

def mallard(chick=False,animated=False,far=False):
    m=Mesh(paint=feather_paint(chick),ao=.034,rough=.875)
    if chick:
        body=[(-.205,.078,.016,.02),(-.155,.045,.073,.079),(-.061,.048,.103,.102),(.043,.056,.101,.099),(.133,.057,.084,.074),(.16,.056,.057,.046),(.174,.055,.014,.011)]
        neck=[(.093,.082,.079,.069),(.094,.136,.071,.062),(.107,.18,.089,.081),(.115,.24,.081,.074),(.115,.275,.056,.052),(.117,.289,.028,.025)]
        bill=[(.174,.193,.025,.029),(.216,.187,.014,.03),(.254,.186,.011,.021),(.267,.19,.005,.009)]
    else:
        body=[(-.313,.137,.009,.019),(-.221,.066,.045,.072),(-.11,.048,.083,.102),(.007,.044,.1,.114),(.114,.054,.092,.089),(.169,.056,.074,.066),(.193,.061,.016,.017)]
        neck=[(.094,.089,.067,.065),(.104,.141,.053,.049),(.114,.175,.057,.054),(.121,.206,.065,.057),(.121,.235,.06,.053),(.113,.263,.042,.042),(.107,.274,.022,.021)]
        bill=[(.159,.211,.021,.025),(.197,.198,.013,.031),(.244,.184,.012,.032),(.26,.184,.008,.026),(.267,.185,.004,.013)]
    if far:
        body=[body[i] for i in [0,2,3,-2,-1]]
        neck=[neck[i] for i in [0,2,3,-2,-1]]
        bill=[bill[0],bill[1],bill[-2],bill[-1]]
    def flank(q):
        return (max(2,min(147,(q[0]+.32)*(260 if chick else 280))),max(18,min(126,91-q[1]*455)))
    def cheek(q):
        mid=np.interp(q[1],[r[1] for r in neck],[r[0] for r in neck])
        return (253-99*math.atan2(abs(q[2]),q[0]-mid)/pi,
                max(3,min(124,46-(q[1]-(.226 if chick else .219))*(619 if chick else 694))))
    loft(m,body,6 if far else 8,X,'ffffff',flank)
    if not chick:
        for s in (-1,1):
            # Swept wing, dark flight feathers, banded blue speculum.
            def q(x,y,z):return V(x,y,z*s)
            # The rim returns into the body instead of ending in an open flap.
            a=q(-.256,.107,.031); b=q(-.169,.096,.085); d=q(-.142,.057,.104)
            e=q(-.043,.124,.08);f=q(.047,.109,.095);g=q(.042,.044,.119)
            mid=q(-.088,.087,.12)
            h=q(.074,.084,.109)
            m.face([a,b,d],ink,s*Z)
            m.face([a,e,b],bark,s*Z)
            m.face([d,g,mid],walnut,s*Z)
            m.face([mid,g,h,f,e],['855138','ad7450','9c5832','bd8156','82522c'],s*Z,uv=[(23,10),(87,12),(129,8),(119,3),(47,1)])
            m.face([b,e,mid],cedar,s*Z)
            m.face([b,mid,d],indigo,s*Z)
            rim=[a,e,f,h,g,d]
            inner=[q(-.22,.089,.041),q(-.052,.104,.028),q(.054,.089,.04),q(.084,.058,.036),q(.027,.028,.057),q(-.117,.034,.071)]
            for j,pt in enumerate(rim):
                k=(j+1)%len(rim)
                m.face([pt,rim[k],inner[k],inner[j]],['5b3931','905736','8c5734','79482e','5d3927','493331'][j],
                       mix(pt,rim[k],.5)-q(-.07,.078,.06))
            if not far:
                for c,u,v in [(ivory,.02,.14),('42469e',.14,.65),('6a68c2',.65,.76),(ivory,.76,.87)]:
                    m.face([mix(b,d,u)+s*Z*.0018,mix(mid,d,u)+s*Z*.0018,mix(mid,d,v)+s*Z*.0018,mix(b,d,v)+s*Z*.0018],c,s*Z)
                for j in range(4):
                    x=mix(e,mid,j*.186)
                    y=mix(f,g,j*.23)
                    m.face([x+Z*.002*s,mix(x,y,.73)+Z*.003*s,mix(x,y,.2)+Z*.004*s-Y*.006],plank,s*Z)
    if animated:
        m.joint(len(m.faces),'Neck',(.095,.1,0),[(0,0,0,0),(.68,0,0,0),(1.11,-33,-5,5),(1.62,-38,-4,7),
        (1.96,-31,0,-9),(2.24,-32,0,4),(2.88,0,0,0),(3.34,0,0,0),(3.88,24,0,-4),(4.66,27,0,1),(5.25,0,0,0),(6,0,0,0)])
    loft(m,neck,8 if far else 12,Y,'ffffff',cheek)
    def beak(q):
        return [ink if v[0]>.255 or v[1]>.207 else ('ad6332' if chick else 'd88a42') for v in q]
    loft(m,bill,5 if far else 6,X,beak,phase=pi/8)
    if not far:
        for sign in (-1,1):
            x=.21 if chick else .199
            y=.199 if chick else .207
            m.face([(x-.005,y+.002,sign*.013),(x+.006,y,sign*.014),(x,y,sign*.021)],ink,Y)
    if chick:
        return Mesh(paint=m.paint,ao=.012,rough=.96).put(m,scale=.379)
    return m

def make(add):
    add('mallard-hen','Mallard hen','Nature','duck hen brown mallard bird waterfowl feather animal wildlife river swimming pond',
        'Mottled breast, dark eye stripe and indigo wing feathers. The waterline goes through the origin. Faces +X.',
        mallard,(29,15),base=('still','Still'),
        states=[('watching','Looking round','A six second loop with the head on a separate pivot. Translate the body along +X for a swim.',lambda:mallard(animated=True)),
                ('distant','Distant','Reduced contours for a loose flock across a canal.',lambda:mallard(far=True))])
    add('mallard-chick','Mallard duckling','Nature','duck duckling mallard chick bird waterfowl animal down wildlife small pond',
        'Yellow down, brown cap and a dark stripe through the eye. Faces +X. Place at water level.',lambda:mallard(True),(30,17),states=[('distant','Distant','Smaller contour mesh for swimming in groups.',lambda:mallard(True,far=True))])
    add('brood','Hen and ducklings','Nature','ducks ducklings mallard animal family pond swimming flock birds wildlife',
        'A hen looks back at four young strung out across the water. The last one swims slightly off course.',
        [part('mallard-hen',.49,0,0,state='watching'),part('mallard-chick',.036,0,.061,12),
        part('mallard-chick',-.165,0,-.166,-26,.88),part('mallard-chick',-.249,0,.126,14,.914),
        part('mallard-chick',-.602,0,-.068,-36)],(23,24))
