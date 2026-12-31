"""Small-batch stoneware, fired, unfinished and stacked on ware boards."""
from mesh import *
from colors import *
from build import part
from kiln import turn,ear,kiln
import random

@lru_cache(None)
def salt():
    p=Paint(256,128,ss=3)
    rng=random.Random(11)
    # Salt spotting and uneven runs around the lower edge. Same slip, three glazes.
    for j,(dark,mid,top) in enumerate([('254944','49766c','839380'),('865128','ce892c','ecb446'),('352e56','343c81','5c77ab')]):
        x=15+80*j
        p.grad((x,0,x+79,118),top,dark)
        p.grad((x,9,x+79,78),mid,dark)
        p.grad((x,78,x+79,112),dark,mid)
        for i in range(22):
            a=rng.randint(0,113)
            p.line([(x,a),(x+79,a)],tint(blend(top,dark,a/113),rng.uniform(.78,.95)),rng.choice([.25,.46,.66]))
        for i in range(315):
            a=rng.uniform(x+1,x+77);b=rng.uniform(3,112);r=rng.uniform(.25,1.05)
            c=blend(top,dark,rng.random())
            p.oval((a-r,b-r,a+r,b+r),tint(c,rng.uniform(.67,1.48)))
        p.fill((x,113,x+79,128),'c18150')
        for i in range(18):
            a=x+3+i*4.3
            p.oval((a-2.53,110,a+2.38,rng.uniform(114,118)),mid)
        for y,c,w in [(2,'f6dcab',2),(5,'e4c691',1),(12,mid,.85),(96,dark,1.23),(98,top,.87)]:
            p.line([(x,y),(x+79,y)],c,w)
    return p

def pitch(form='milk',far=False,raw=False):
    # Millilitres by eye. Cream slip breaks around the pulled rims.
    m=Mesh(paint=None if raw else salt(),ao=.015,rough=.96 if raw else .36)
    if form=='milk':
        profile=[(38,0,126),(42,9,116),(53,32,91),(54,60,73),(38,103,34),(40,122,7),(46,133,1),(41,133,None),(34,106,None),(48,51,None),(35,11,None)]
        path=[(38,107),(56,116),(72,110),(80,90),(73,72),(48,54)]
        lip=21
        ci=0
    elif form=='lemon':
        profile=[(41,0,126),(44,11,118),(74,47,98),(79,98,72),(61,146,44),(47,178,19),(54,212,1),(48,212,None),(39,179,None),(71,87,None),(34,15,None)]
        path=[(47,174),(71,191),(88,188),(105,169),(112,136),(98,114),(73,103)]
        lip=34
        ci=1
    else:
        profile=[(38,0,126),(39,13,119),(68,36,100),(76,88,73),(68,110,63),(15,177,32),(13,231,7),(18,238,1),(11,238,None),(9,226,None),(11,179,None),(40,139,None)]
        lip=0
        ci=2
        path=[]
    if far:
        profile=[profile[i] for i in (0,3,4,6)]+[(19 if not ci else 26,83 if not ci else 142,None)]
    body=['5f8777','cb8e42','365298'][ci]
    inner=['405f57','b67d41','484778'][ci]
    rows=[]
    for i,(r,h,v) in enumerate(profile):
        c='ba8356' if i==0 else body if v is not None else 'e4bc87' if profile[i-1][2] is not None else inner
        if far and i>=3:c='e4bc87' if i==3 else inner
        if raw:c=blend('ab7357','efc498',h/134*.876)
        rows.append((r,h,c,v) if v is not None and not raw else (r,h,c))
    turn(m,rows,8 if far else 14,lip=lip)
    if not raw:
        for p,c,uv,norm,n,sm in m.faces:
            if np.any(uv[:,0]>14):uv[:,0]=16+ci*80+(uv[:,0]-1)*.302
    if path:
        if far:path=path[::2]+([path[-1]] if len(path)%2==0 else [])
        ear(m,path,8 if ci else 5.5,'c79674' if raw else body,3 if far else 6)
    return m

def blank():
    m=Mesh(rough=.89,ao=.014)
    turn(m,[(46,0,'9b6551'),(43,11,'c48c66'),(44,29,'cf986f'),(42,75,'e4af82'),
        (45,83,'e0a97c'),(39,83,'f4c696'),(36,66,'c39167'),(36,9,'a16543')],10)
    return m

def bowl():
    m=Mesh(ao=.021,rough=.57)
    turn(m,[(42,0,bark),(44,7,'ce885c'),(56,14,'dbab79'),(79,39,'be7344'),(85,57,'b66442'),
        (85,63,'f7d697'),(80,63,'fff4ce'),(75,46,'c8d1b2'),(62,29,'86ae96'),(40,15,'699c88')],13)
    return m

def bell():
    m=Mesh(rough=.28,metal=.06,paint=salt(),ao=.024)
    # Hollow skirt, flared foot and a porcelain finial.
    turn(m,[(37,36,'314576'),(46,22,blue),(54,5,blue),(56,0,gold),(62,1,gold,113),(59,9,blue,99),
            (43,28,blue,77),(38,69,blue,51),(22,86,blue,15),(11,89,brass,3),
            (9,96,gold),(11,114,blue),(19,128,blue),(12,142,cobalt),(5,143,gold)],12,closed=False)
    for p,c,uv,norm,n,sm in m.faces:
        if np.any(uv[:,0]>14):uv[:,0]=177+uv[:,0]*.296
    # Seal the handle tip, and terminate the inside under the shoulder.
    m.face([V(.005*x,.143,.005*z) for x,z in circle(12)],gold,Y)
    m.face([V(.037*x,.036,.037*z) for x,z in circle(12)],'253958',-Y)
    m.lathe((0,.003,0),[(.007,0),(.013,.009),(.01,.019),(.003,.021),(.003,.034)],7,brass)
    return m

def shopbell():
    m=Mesh(rough=.366,metal=.42,ao=.012)
    m.lathe(O,[(.053,0,earth),(.06,.005,walnut),(.061,.012,walnut),(.057,.017,oak),
        (.048,.018,bronze),(.046,.021,gold),(.039,.024,ink),(.039,.029,ink),(.054,.03,brass),
        (.055,.035,gilt),(.051,.039,gold),(.048,.057,gold),(.037,.073,'ebac42'),
        (.024,.081,brass),(.01,.083,bronze)],14,gold,smooth=True)
    # The plunger slides into the base without changing the bell's ground pivot.
    m.lathe((0,.082,0),[(.014,0,bronze),(.013,.005,brass),(.011,.007,gilt)],10,gold,caps=(False,True))
    m.lathe((0,.08,0),[(.006,0,bronze),(.006,.02,gold),(.014,.021,kiln),(.016,.024,ivory),(.014,.031,ivory),(.01,.032,ivory)],10,ivory,caps=(False,True),smooth=True)
    return m

def batt():
    sheet=Paint(256,64,ss=4)
    rng=random.Random(66)
    sheet.grad((13,0,255,64),'935632','b67648')
    for i in range(39):
        x=rng.uniform(14,199)
        y=rng.uniform(0,64)
        sheet.line([(x,y),(x+rng.uniform(11,90),y+rng.uniform(-.7,.7))],rng.choice(['a96748','b67e50','945433']),rng.uniform(.2,.85))
    for i in range(6):
        u=134+(-.625+.25*i)*153
        for e in [-1,1]:
            x=u+rng.uniform(-1.3,1.3);y=32+e*13.65+rng.uniform(-1,1)
            for r,c in [(9.6,'bd8a5a'),(8,'d7a273'),(6.36,'b37b48'),(5.8,'ddac7c'),(5,'b47c4d')]:
                sheet.oval((x-r,y-r,x+r,y+r),tint(c,rng.uniform(.96,1.04)))
            for j in range(6):
                a=rng.uniform(-9,10);b=rng.uniform(-11,11)
                sheet.oval((x+a-.6,y+b-.5,x+a+.8,y+b+.45),'ecd1a6')
    m=Mesh(paint=sheet,ao=.016)
    m.box((0,.0125,0),(1.562,.025,.365),'a36841',tones={'Y':'ffffff'},uvs={'Y':uvbox(15,4,238,56)})
    return m

def horse():
    m=Mesh(ao=.14)
    for x in [-.581,.581]:
        for s in [-1,1]:
            leg=Mesh()
            leg.beam((x,0,s*.242),(x,.742,s*.056),.074,.068,oak)
            for pts,*_ in leg.faces:
                pts[:,1]=np.where(pts[:,1]<.08,0,pts[:,1])
            m.put(leg)
        m.box((x,.725,0),(.119,.09,.391),walnut)
        m.box((x,.223,0),(.085,.064,.424),cedar)
    m.box((0,.229,0),(1.395,.086,.069),walnut)
    for x in [-.649,.649]:
        m.box((x,.229,0),(.03,.143,.034),plank)
    return m

def trolley():
    # Three pairs of bearing rails for six boards, three to each face.
    m=Mesh(ao=.14)
    for x in (-.825,.825):
        for z in (-.366,.366):
            m.box((x,.804,z),(.067,1.318,.066),oak)
            m.cylinder((x-.034,.091,z),(x+.034,.091,z),.091,iron,10,ref=Y)
            for k in [-1,1]:
                m.box((x+k*.042,.129,z),(.013,.111,.066),iron,skip='Y')
            m.cylinder((x-.056,.091,z),(x+.056,.091,z),.019,brass,7)
        for y in (.2,.748,1.296):
            m.box((x,y-.038,0),(.231,.076,.842),walnut)
            m.box((x,y+.011,0),(.075,.034,.797),oak)
        m.beam((x,.245,-.365),(x,1.427,.366),.048,.042,cedar)
    for z in (-.38,.38):
        m.box((0,.159,z),(1.635,.072,.067),walnut)
        m.box((0,1.401,z),(1.675,.044,.064),walnut)
    for z in (-.366,.366):
        m.beam((.825,1.424,z),(.983,1.424,z),.032,.032,iron)
    m.cylinder((.98,1.424,-.39),(.98,1.424,.39),.024,brass,8)
    return m

def make(add):
    add('moss-milk-jug','Moss glaze milk jug','Kitchen','pitcher milk jug clay glaze green pottery stoneware pour spout slip',
        'Spotted green glaze, a narrow pouring lip and an exposed foot. Holds its position from the drying board to the shelf.',pitch,(-26,23),
        base=('fired','Glazed'),states=[('greenware','Unfired','Leather-hard clay before firing.',lambda:pitch(raw=True)),
        ('distant','Distant','Eight-sided shelf version with a pulled handle.',lambda:pitch(far=True))])
    add('honey-jug','Honey glaze pitcher','Kitchen','large jug pitcher stoneware yellow ceramics handle pottery honey breakfast',
        'A full belly, deep thumb crook and a pinched yellow pouring lip. The handle points along +X.',lambda:pitch('lemon'),(-28,21),
        states=[('distant','Distant','A reduced version for a window or high shelf.',lambda:pitch('lemon',True))])
    add('stem-vase','Blue stem vase','Containers','bud vase tulip pottery wheel narrow cobalt flowers blue bottle glaze',
        'A rounded bottle pulled to a slender stem. The opening takes a single flower.',lambda:pitch('stem'),(-26,18))
    add('thrown-cylinder','Freshly thrown pot','Containers','clay cylinder wet wheel unfired jar ceramic throwing pottery craft',
        'Soft clay with a thick foot, still waiting for the final cut from the wheel.',blank,(23,31))
    add('slip-bowl','Celadon slip bowl','Kitchen','bowl ceramic celadon pottery green stoneware terracotta earthenware',
        'Red body and a celadon pool in the well. The foot is unglazed.',bowl,(17,32))
    add('blue-handbell','Blue porcelain bell','Objects','bell ceramic blue handbell pottery sound cobalt clapper',
        'Glazed bell with a gold lip and a small brass clapper visible under the skirt.',bell,(22,15))
    add('counter-bell','Brass counter bell','Objects','service hotel bell brass reception counter shop ivory button call',
        'Turned wood base, brass dome and an ivory button. Place it within reach at a desk or shop counter.',shopbell,(24,17))
    add('ware-board','Pottery drying board','Equipment','wood board pottery kiln drying slip clay ware tray shelves',
        'Slip marks show the positions for two rows of six. The upper surface is 25 mm above the support.',batt,(20,42))
    add('trestle-pair','Ware board trestle','Furniture','trestle wood rack support pottery workbench horse workshop',
        'Splayed feet with a through tenon in each end. Supports a loose top or drying board at 77 cm.',horse,(27,15))
    add('ware-trolley','Rolling ware rack','Equipment','trolley cart caster shelves rack wood pottery ceramics warehouse workshop',
        'Three pairs of open side runners carry loose boards at 20, 74.8 and 129.6 cm. Load from the long sides.',trolley,(28,20))
    jugs=[part('moss-milk-jug',-.625+i*.25,.795,z,i*4-10,state='greenware') for i in range(6) for z in (-.089,.089)]
    add('greenware-table','A dozen jugs','Equipment','jug ceramics pottery drying shelf workshop clay milk kiln',
        'Twelve unfired milk jugs left to firm up on a removable ware board.',
        [part('trestle-pair'),part('ware-board',0,.77),*jugs],(23,22))
    pots=[]
    for level in (.2,.748,1.296):
        for z in (-.196,.196):
            pots.append(part('ware-board',0,level,z))
            for j in range(6):
                for row in [-.089,.089]:
                    pots.append(part('moss-milk-jug',-.625+j*.25,level+.025,z+row,7-j*3,state='distant'))
    add('six-dozen','Six dozen milk jugs','Equipment','order batch drying table pottery jugs kiln warehouse rack cart ceramics',
        'Seventy-two fired jugs on six boards. Three unique meshes are shared across 79 placements.',[part('ware-trolley'),*pots],(29,20))
