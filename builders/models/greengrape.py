"""Vines still green at the ends. Two pendant sprays to stagger along
a garden cane. The hanging tip is always the far end of the local -Y
axis, so a row can share placement, scale, wind and distance choices."""
from viticulture import *
from breeze import Breeze
from build import part

def berry(m,at,r,tone,spin):
    # A tapered five-sided berry, with a low equator and a highlight
    # on the bloom. Vertex colours vary around each bunch.
    c=rgb(tone)
    n=5 if m.lod==0 else 3
    axis=rot(spin)
    equator=at+r*(np.column_stack([circle(n)[:,0],np.full(n,-.094),circle(n)[:,1]])@axis.T)
    south=at-Y*(1.217*r)
    north=at+Y*(1.049*r)
    group=object()
    for j in range(n):
        a,b=equator[j-1],equator[j]
        for tip,exposure in [(north,1.12),(south,.622)]:
            m.face([a,b,tip],[c,c,exposure*c],side=(a+b+tip)/3.-at,smooth=group)
def grapes(m,at,s,k):
    rng=random.Random(k)
    tilt=V(s*.47,-.14,.59)
    shoulder=at+tilt*.061
    tail=shoulder+V(s*.007,-.086,.01)
    if m.lod==2:
        wire(m,[at,shoulder,tail],[.00267,.00213,.00144],'b29441')
        for i,(x,y,z) in enumerate([(0.,0,.011),(0.,-.028,.006),(.002,-.053,-.004)]):
            berry(m,shoulder+V(x,y,z),.029-i*.004,['bcc666','aab549','bfcd70'][i],82.*i)
        return
    wire(m,[at,at+tilt*.038+Y*.006,shoulder,mix(shoulder,tail,.53)+X*.003,tail],[.0032,.0029,.0027,.0024,.001],'9b8140')
    n=21 if m.lod==0 else 12
    for j in range(n):
        t=j/(n-1.)
        a=j*2.399+1.634
        point=mix(shoulder,tail,t)
        size=(.0119 if not m.lod else .0151)*rng.uniform(.875,1.08)*(1.-.15*t**3)
        w=.0263*(1.-t**2)+.002*math.sin(1.1*j)
        b=point+w*V(sin(a),-.182,cos(a))-Y*(size*.39)
        if not m.lod and j<14:sprue(m,point+Y*.004,b,.00135,'a6924d')
        berry(m,b,size,rng.choice(['b4bc4f','ced567','cdd97a','9da945','9eae51','bfcf64','d9d879']),rng.uniform(0.,54.))
def branch(m,line,k,main=False,skip=(),size=.085):
    # Rounded shoots in front, simple ribbons in the distance. A long
    # interval between nodes leaves irregular openings for the light.
    pts=np.array(line)
    rng=random.Random(k)
    n=len(pts)-1
    wire(m,pts,np.linspace(.0057 if main else .00264,.00163 if main else .00086,len(pts)),'82632d' if main else '967831',main)
    for i in range(1,n+1):
        if i in skip:continue
        f=i/n
        s=1. if (i+k)%2 else -1.
        a=pts[i]
        v=unit(pts[i]-pts[i-1])
        across=unit(np.cross(v,Z))*s
        petiole=unit(across*.94+Z*rng.uniform(.24,.83)+Y*rng.uniform(.11,.44))
        scale=size*rng.uniform(.806,1.206)*(1.-.31*f**4)
        root=a+petiole*(scale*rng.uniform(.29,.63))
        tilt=unit(.463*v+V(.245*math.sin(i),-.72,rng.uniform(-.31,.32))+across*rng.uniform(.41,1.38))
        normal=unit(V(rng.uniform(-.71,.72),rng.uniform(.119,.742),1.))
        sprue(m,a,root,.00153 if not m.lod else .00192,'927431')
        tint=rng.choice(['b9ce8b','acbf7b','8cb07a','9cb673','b1d184','bbc27a'])
        col=mix(rgb(tint),rgb('ffe99b'),.51*f**3+rng.uniform(.03,.22))
        leaves(m,root,tilt,normal,scale,scale*rng.uniform(.861,1.086),col,k*43+i,
           rng.uniform(.091,.26),rng.uniform(-.039,.18),rng.uniform(-.21,.22),s<0)
        if not m.lod and i in (n-1,3) and (main or k%3==0):
            hook(m,a,unit(-across+Z*.49+Y*.315),v,1.31,.029 if main else .021,'ac8f43')
def spill(m,pts,k):
    route=np.array(pts)*.001
    branch(m,route,k,True,size=.095)
    return route
def fork(m,start,pts,k,sz=.079):
    branch(m,start+.001*np.array([(0,0,0),*pts]),k,size=sz)
def bunch(lev=0):
    m=Growth(lev)
    v=spill(m,[(0,0,0),(-9,-94,24),(-36,-165,30),(-26,-226,41),(-14,-279,42),(-46,-378,32),
       (-21,-417,46),(-16,-488,52),(-23,-594,61),(-6,-641,66),(8,-712,79),(51,-793,83),
       (74,-883,65),(64,-992,68),(53,-1061,89),(43,-1117,94)],32)
    fork(m,v[2],[(-64,-42,8),(-121,-106,18),(-139,-174,28),(-119,-241,24),(-127,-294,16),(-149,-353,21)],19,.091)
    fork(m,v[3],[(46,-58,13),(118,-72,15),(144,-132,37),(161,-189,44),(155,-262,38)],21)
    fork(m,v[7],[(-58,-81,27),(-117,-154,63),(-144,-226,52),(-143,-297,47),(-132,-354,52),(-114,-426,23)],12)
    fork(m,v[8],[(63,-24,-4),(132,-83,8),(192,-124,29),(212,-175,13),(195,-236,33)],71,.084)
    fork(m,v[12],[(49,-91,38),(121,-145,42),(154,-191,21),(144,-244,31),(137,-302,25)],98,.071)
    grapes(m,v[5],-1,557)
    grapes(m,v[10],1,329)
    return m
def curl(lev=0):
    m=Growth(lev)
    p=spill(m,[(0,0,0),(43,-87,28),(84,-161,53),(149,-253,44),(156,-326,33),(144,-417,39),
       (123,-478,67),(75,-551,76),(58,-645,71),(28,-731,63),(11,-819,44),(29,-869,39),(67,-916,46)],511)
    fork(m,p[1],[(-54,-81,34),(-93,-157,27),(-96,-244,45),(-127,-297,61),(-169,-357,35),(-189,-448,29)],121,.090)
    fork(m,p[4],[(78,-49,14),(106,-107,29),(133,-198,18),(124,-252,4),(141,-315,27)],83)
    fork(m,p[5],[(-71,-44,-32),(-120,-91,-34),(-158,-149,-11),(-164,-215,0)],57)
    fork(m,p[9],[(-56,-53,11),(-119,-107,21),(-146,-171,8),(-146,-248,13),(-166,-318,32)],48,.068)
    return m
def make(add):
    for name,title,f,desc in [('green-bunches','Unripe grapes',bunch,
         'Two clusters of small green grapes below the cane. A long shoot with lighter green tips, bronze petioles and coils at the forks.'),
         ('summer-whip','Young grape shoot',curl,
         'A loose S-shaped hanging shoot. Minute hooked tendrils face the opposite way from the serrated leaves.')]:
        add(name,title,'Nature','grapevine vine tendril fruit shoot grape trellis foliage leaf climbing trailing garden hanging arbour summer',
         desc+' Place the origin on a beam or bough. Front is +Z.',f,(12.,4.),
         base=('close','Close'),states=[
         ('breeze','Gust','Individual leaves turn around the stem. Fruit and attachment points stay put.',lambda f=f:Breeze(f())),
         ('room','Room','Fewer facets on the canes and leaves. Same origin and span.',lambda f=f:f(1)),
         ('rustle','Gentle wind','The lighter mesh with a short breeze.',lambda f=f:Breeze(f(1))),
         ('light','Window','Thin stems and two triangles per blade for the back of a trellis.',lambda f=f:f(2)),
         ('distant','Far side','A single front-facing cutout with baked normal relief and a simplified carrier.',lambda f=f:wall_tile(f(),cuts=9,extra=.22))],
         summary='One cutout draw with two types of grape leaf. Place by the uppermost node. At a distance use the relief state within 25 degrees of the front.')
    window(add)
def line(level=0,motion=False):
    state=(['breeze','rustle'][level]if motion else [None,'room','light'][level])
    return [part('grape-arbour',state=['room','room','light'][level]),
        part('summer-whip',.143,.022,.034,12.,.882,state=state),
        part('green-bunches',.763,.034,.053,-8.,1.027,state=state),
        part('summer-whip',1.184,.031,.066,17.,.609,state=state)]
def window(add):
    add('summer-garland', 'Fruit on the cane', 'Nature',
        'grapes fruit vine trained climbing window shade lintel garden leaf leaves trellis summer hanging garland sprig low-poly',
        'A trained cane, two young sprays and two clusters of small green grapes. Place the lower left end of the trained cane at the lintel. Front is +Z.',
        line(0, False), (7.0, 3.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A trained cane, two young sprays and two clusters of small green grapes. Place the lower left end of the trained cane at the lintel. Front is +Z.'),
            ('distant', 'Distant', 'A light garland for the shady storey or a garden wall across the street. Place the lower left end of the trained cane at the lintel. Front is +Z.', line(2, False)),
            ('breeze-room', 'Breeze, room', 'A light breeze moves three separate hanging shoots. The cane keeps its silhouette. Place the lower left end of the trained cane at the lintel. Front is +Z.', line(1, True)),
        ])
