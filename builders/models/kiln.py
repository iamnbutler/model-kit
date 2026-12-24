"""Fired ware. All dimensions are in metres. Co-ordinate the foot rings,
the wells in the saucers, the lid seats and the racks before laying out a set.
"""
from mesh import *
from colors import *
from brush import pottery,crossing
from build import part

bone='fff9ef'
glaze='fffcf4'
kiln='d2af7b'
leafgold='d89432'
platinum='ffdf85'

def china_mesh(texture=pottery,ao=.011):
    return Mesh(paint=texture() if texture else None,ao=ao,rough=.299)

def turn(m,profile,n=14,*,lip=0,closed=True,shaded=True):
    """(mm radius, mm height, colour, optional sheet ordinate) around Y.
    At the pouring side the clay is pinched, lifted and drawn out of round.
    """
    segments=circle(n)
    rows=[]
    for r,h,c,*_ in profile:
        a=max(0,(h-profile[0][1])/(max(q[1] for q in profile)-profile[0][1]))
        rows.append([V(x*r-lip*max(0,-x)**18*a**5,
                 h+lip*.214*max(0,-x)**12*a**6,z*r*(1-lip*.009*max(0,-x)**8*a**3))*.001 for x,z in segments])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        x,y,c,*u=profile[i]
        X1,Y1,d,*v=profile[i+1]
        if not x and not X1: continue
        for j in range(n):
            k=(j+1)%n
            # Positive segment angle is clockwise from above, so climb first.
            ps=[a[j],b[j],b[k],a[k]]
            cs=[c,d,d,c]
            uv=None
            if u and v:
                u0=1+j*253/n;u1=1+(j+1)*253/n
                uv=[(u0,u[0]),(u0,v[0]),(u1,v[0]),(u1,u[0])]
                cs=['ffffff']*4
            if not x:ps.pop(0);cs.pop(0)
            if not X1:ps.pop(1);cs.pop(1)
            dx,dy=X1-x,Y1-y
            def normal(j):
                dx0,dy0=dx,dy
                if i>0 and j==0:
                    dx0,dy0=x-profile[i-1][0],y-profile[i-1][1]
                if i+2<len(rows) and j==1:
                    dx0,dy0=profile[i+2][0]-X1,profile[i+2][1]-Y1
                a,b=unit([dy,-dx]),unit([dy0,-dx0])
                return unit(a+b) if np.dot(a,b)>.37 else a
            lo,hi=normal(0),normal(1)
            def at(v,j):
                return (v[0]*segments[j,0],v[1],v[0]*segments[j,1])
            norms=[at(lo,j),at(hi,j),at(hi,k),at(lo,k)]
            if not x:norms.pop(0)
            if not X1:norms.pop(1)
            m.face(ps,cs,uv=uv,norm=norms if shaded else None)
    if closed:
        if profile[0][0]:m.face(rows[0],profile[0][2],-Y)
        if profile[-1][0]:m.face(rows[-1],profile[-1][2],Y)

def ear(m,p,r,c=bone,n=5,caps=False):
    m.pipe(np.column_stack((np.asarray(p)*.001,np.zeros(len(p)))),np.asarray(r)*.001,c,n,ref=Z,caps=caps)

def teacup(tea=False,far=False):
    m=china_mesh()
    if far:
        turn(m,[(19,0,bone,123),(34,14,bone,100),(49.5,67,leafgold,22),(46,67,bone),(25,10,glaze)],10)
        ear(m,[(45,51),(66,59),(76,46),(68,28),(34,17)],4.4,n=4)
        return m
    pr=[(22,0,kiln),(23,7,bone,124),
        (33,12,bone,112),(42,26,bone,84),(48,53,bone,45),(51,69,leafgold,21),
        (48,70,platinum),(47,66,glaze)]
    if tea:pr.extend([(45,54.5,bone),(43,54,'913411')])
    else:pr.extend([(39,28,glaze),(28,15,bone),(19,13,glaze)])
    turn(m,pr,14)
    ear(m,[(47,55),(53,54),(58,63),(67,65),(76,61),(80,51),(77,40),(66,33),(47,33),(39,22)],
        [4.1,3.8,3.5,3.4,3.7,3.8,3.7,4,4.3,4.5])
    # A return curl under the handle, separate from the finger hole.
    ear(m,[(43,27),(52,28),(56,21),(54,14),(48,13)],[3.5,3.5,2.7,2.1,1.7],glaze,4)
    m.cylinder((.048,.013,0),(.046,.014,0),.0027,leafgold,6)
    return m

def plate(dinner=False,far=False):
    m=china_mesh(crossing if dinner else pottery)
    n=12 if far else 20 if dinner else 16
    # The centre well is level. Keep the print hidden until the cup moves.
    shape=([(62,0),(66,5),(105,15),(126,25),(126,28),(123,29),(96,16),(70,10)] if dinner else
           [(34,0),(36,3.5),(63,10),(75,17),(75,19.5),(72,20),(51,12),(28,7)])
    if far:shape=[shape[i] for i in [0,3,4,6,7]]
    elif not dinner:shape=[shape[i] for i in [0,1,3,4,5,6,7]]
    width=126 if dinner else 75
    rows=[np.array([V(x*r,h,z*r) for x,z in circle(n)])*.001 for r,h in shape]
    center=V(128 if dinner else 384,128)
    def tex(q):return center+q[[0,2]]*(124000/width)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            k=(j+1)%n
            ps=[a[j],b[j],b[k],a[k]]
            border=shape[i][0]==width
            decorated=i>=len(shape)-3
            c='ffffff' if decorated else leafgold if border else bone
            m.face(ps,c,uv=[tex(q) for q in ps] if decorated else None,smooth='top' if decorated else 'foot' if not border else None)
    m.face(rows[0],bone,-Y)
    m.face(rows[-1],'ffffff',Y,uv=[tex(q) for q in rows[-1]])
    return m

def pot(far=False):
    m=china_mesh()
    profile=[(55,0,'b99165'),(57,6,leafgold),(53,11,glaze,122),(71,19,glaze,111),
        (91,47,glaze,85),(96,80,glaze,62),(88,107,glaze,41),(65,131,bone,20),
        (56,133,blue),(58,139,blue),(60,140,leafgold),(56,143,platinum),
        (59,144,glaze,225),(43,155,glaze,192),(13,161,glaze,146),(10,166,blue),
        (15,178,blue),(12,183,gold),(6,185,platinum)]
    if far:profile=[profile[i] for i in (0,2,4,5,7,10,12,14,16,18)]
    else:profile=[profile[i] for i in (0,2,3,4,5,6,7,9,10,12,13,14,16,18)]
    turn(m,profile,10 if far else 14)
    if not far:
        ear(m,[(70,117),(101,133),(132,132),(145,119),(148,95),(140,71),(123,52),(92,46),(83,41)],
            [9,7.5,9,9,8,7.5,7,6,9],[bone,bone,glaze,bone,bone,bone,glaze,glaze,bone],6)
        ear(m,[(79,110),(91,119),(101,133),(98,143),(90,145),(87,139)],
            [5,5.5,5,4,3.4,3],[glaze,glaze,glaze,glaze,platinum,leafgold],4,caps=True)
    else:
        ear(m,[(70,118),(123,133),(148,114),(139,74),(86,43)],8.8,n=5)
    # Swept hollow pouring lip. The opening turns upwards at the end.
    path=[(-72,48,0),(-104,58,0),(-124,81,0),(-137,111,0),(-157,135,0),(-174,140,0)]
    rings=[27,26,18,12,12,15]
    if far:path=[path[j] for j in (0,2,3,5)];rings=[26,19,13,15]
    n=5 if far else 8
    prev=None
    for i,(pt,r) in enumerate(zip(path,rings)):
        tangent=unit(np.subtract(path[min(i+1,len(path)-1)],path[max(i-1,0)]))
        if i==len(path)-1:tangent=unit(V(-.61,1,0))
        b=basis(tangent,Z)
        ring=(circle(n)@b[:,:2].T*r+pt)*.001
        if prev is not None:
            for j in range(n):
                k=(j+1)%n
                m.face([prev[j],prev[k],ring[k],ring[j]],glaze,smooth='tube')
        prev=ring
    inner=(circle(n)@b[:,:2].T*(r-3.5)+pt)*.001
    deep=inner-tangent*.007
    for j in range(n):
        k=(j+1)%n
        m.face([ring[j],ring[k],inner[k],inner[j]],leafgold,tangent)
        m.face([inner[j],inner[k],deep[k],deep[j]],'976b3b',np.array(pt)*.001-inner[j])
    m.face(deep,'422829',tangent)
    return m

def creamer(far=False):
    m=china_mesh()
    shape=[(23,0,kiln),(24,4,bone,227),(36,14,bone,219),(43,39,glaze,197),(38,65,bone,172),
           (31,86,bone,150),(36,99,leafgold,136),(36.5,101,leafgold),(32,101,bone),(27,86,bone),(37,38,bone),(21,9,glaze)]
    if far:shape=[shape[i] for i in (0,1,3,5,6,8,10,11)]
    turn(m,shape,10 if far else 12,lip=18)
    ear(m,[(31,81),(48,89),(62,84),(65,69),(55,54),(39,45)],[5,4,5,4,4,5],n=4 if far else 5)
    return m

def eggcup():
    m=china_mesh()
    turn(m,[(21,0,leafgold),(21,3,leafgold),(11,8,bone),(7,18,cobalt),(10,26,bone,225),
           (19,32,bone,208),(24,45,bone,182),(24,58,gold,137),(21,58,bone),(19,43,bone),(10,32,bone)],10)
    return m

def jar(closed=True):
    m=china_mesh()
    shape=[(37,0,kiln),(39,3,glaze,226),(42,9,glaze,213),(42,37,glaze,151),(41,41,blue,136)]
    if closed:
        shape.extend([(43,42,blue),(43,45,blue),(43,47,leafgold),(40,50,glaze)])
        turn(m,shape,14,closed=False)
        m.face([V(.037*x,0,.037*z) for x,z in circle(14)],bone,-Y)
        m.face([V(.040*x,.05,.040*z) for x,z in circle(14)],'ffffff',Y,uv=[V(384+x*85,128+z*85) for x,z in circle(14)])
    else:
        turn(m,shape+[(37,41,glaze),(37,7,bone)],14)
    return m

def tray():
    m=Mesh(rough=.41,ao=.056)
    # Raised corners and two handle apertures. Serving surface at 16 mm.
    pts=rect(.609,.384,.036)
    def outline(w,h):return [V(x*w,h,z*w) for x,z in pts]
    rings=[outline(1,0),outline(1.028,.035),outline(1.027,.041),
           outline(.999,.041),outline(.978,.016)]
    m.face(rings[0],earth,-Y)
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(8):
            j=(i+1)%8
            m.face([a[i],b[i],b[j],a[j]],[spruce,brass,gilt,bottle][k])
    m.face(rings[-1],tide,Y)
    for s in (-1,1):
        m.pipe([(s*x,y,z) for x,y,z in [(.308,.036,-.071),(.33,.064,-.069),(.338,.073,-.054),(.338,.073,.054),(.33,.064,.069),(.308,.036,.071)]],.0066,gold,6,caps=False)
    return m

def make(add):
    add('swallow-cup','Swallow teacup','Kitchen','cup teacup swallow cobalt bird gilt porcelain china tea handle',
        'Two flying swallows on warm porcelain. A curled lower handle and a fine gilt lip. The foot fits the flower saucer.',teacup,(16,21),
        base=('empty','Empty'),states=[('tea','With tea','Filled to 16 mm below the rim. No hidden interior under the liquid.',lambda:teacup(True)),
        ('distant','Distant','Simplified foot and handle with the same printed swallows.',lambda:teacup(far=True))])
    add('flower-saucer','Flower rim saucer','Kitchen','cup saucer tea cobalt gilt porcelain china bird blue flowers',
        'A swallow appears as the cup is lifted. Set the foot of a cup 7 mm above the table.',plate,(12,51),
        states=[('distant','Distant','A thinner section with the same centre well.',lambda:plate(far=True))])
    add('bridge-plate','River crossing plate','Kitchen','plate blue bridge china pottery willow river ceramic cobalt landscape dinner',
        'A transfer print of the bridge, a pollard and three birds. Turned foot and gilt edge. 25.2 cm across.',lambda:plate(True),(0,64),
        states=[('distant','Distant','Simpler section for a dresser or a restaurant.',lambda:plate(True,True))])
    add('swallow-pot','Swallow teapot','Kitchen','teapot tea brew porcelain bird blue cobalt gilt pot handle spout',
        'A high swan neck with an open tip, a pulled loop and a domed lid. The spout faces −X. Closed silhouette only.',pot,(-18,18),
        states=[('distant','Distant','A lower resolution outline for café tables and shop displays.',lambda:pot(True))])
    add('sprig-cream','Sprigged cream jug','Kitchen','milk jug cream pitcher cobalt china ceramic floral porcelain spout',
        'Blue flower sprigs circle the shoulder. The rim pulls out to a lip on −X.',creamer,(-36,26),
        states=[('distant','Distant','A simplified handle, lip and belly for a dresser.',lambda:creamer(True))])
    add('sprig-eggcup','Sprigged eggcup','Kitchen','eggcup breakfast china ceramic flower cobalt porcelain pedestal',
        'A narrow cobalt stem under a deep cup for a breakfast egg. Gold at the rim and foot.',eggcup,(23,19))
    add('sprig-jar','Porcelain salve pot','Containers','jar ointment cobalt box trinket blooms salve ceramic bird lid',
        'Blue flowers around a shallow round jar and a swallow on its fitted lid. The closed shell has no hidden cavity.',jar,(32,32),
        base=('closed','Closed'),states=[('open','Open','Hollow for a shelf or a dressing table. The lid is removed.',lambda:jar(False))])
    add('lacquer-tray','Green serving tray','Kitchen','tea tray lacquer oval green brass handles serving cafe',
        'Low gallery with clipped corners and turned brass handles. The serving surface sits 16 mm above the table.',tray,(26,29))
    add('morning-cup','Tea on a saucer','Kitchen','cup teacup tea saucer bird breakfast porcelain cobalt',
        'A single hot cup. Lift it to reveal the painted bird.',[part('flower-saucer'),part('swallow-cup',0,.007,0,12,state='tea')],(11,28))
    setting=[part('lacquer-tray'),part('swallow-pot',-.066,.016,-.065,4),part('sprig-cream',.189,.016,-.075,-24)]
    for i,x in enumerate([-.148,.107]):
        setting.extend([part('flower-saucer',x,.016,.092),part('swallow-cup',x,.023,.092,12 if i else 166,state='tea')])
    add('swallow-service','Swallow tea service','Kitchen','tea service two cups saucer jug tray porcelain cobalt kitchen blue',
        'Two cups, two saucers, a pot and a milk jug on a green tray. Six pieces of china share a single printed sheet.',setting,(19,30))
