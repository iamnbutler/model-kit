"""Cast iron, zinc and a soakaway. Reusable fittings between wall, path and street."""
from mesh import *
from colors import *
from build import part
from layout import placed
from mortar import grit,white

def guard(far=False):
    # Old cast stump with a turned neck and a brass band. A low flare keeps the
    # pedestrian route legible from above. Solid, no inaccessible top cavity.
    m=Mesh(ao=.033,rough=.54,metal=.29)
    top=.716
    row=[(.133,0,iron),(.103,.094,'293543'),(.078,.521,'31403e'),(.097,.611,brass),(.101,.68,'37434b'),(.049,top,'466062')]
    if not far:
        row=[(.136,0,'393a3d'),(.129,.043,'42484b'),(.108,.067,'353a3f'),(.106,.103,'4a4c49'),(.091,.11,'273235'),
             (.069,.502,'304342'),(.081,.52,'414a49'),(.078,.552,'192c36'),
             (.094,.581,bronze),(.099,.605,gold),(.104,.628,'232f39'),(.096,.674,'344446'),(.066,.706,'465657'),(.026,top,'4b5953')]
    m.lathe(O,row,6 if far else 9,iron,smooth=True,caps=(False,True))
    return m

def grate(far=False):
    p=Paint(128,128)
    grit(p,(14,3,112,122),('474441','928477'),781,.118)
    # A dark insert takes the place of a costly through-hole in every road tile.
    p.grad((18,75,123,123),'161a20','393839')
    for i in range(10):
        x=20+10.1*i
        p.fill((x,76,x+4.1,122),'434446')
        p.line([(x+.9,76),(x+.9,122)],'686254',1)
    m=Mesh(ao=.026,rough=.611,metal=.10,paint=p)
    if far:
        m.plane(V(0,.004,0),.664,.496,'ebdcc2',Y,X,uvbox(16,4,106,60))
        m.plane(V(0,.007,0),.562,.395,white,Y,X,uvbox(18,75,105,48))
        return m
    # Slightly battered paving collar. Bottom on the road plane, not inside it.
    d=.52
    for s in (-1,1):
        m.box((s*.308,.004,0),(.074,.008,d),'746253',skip='y',uvs={'Y':uvbox(19,8,10,57)},tones={'Y':white})
        m.box((0,.004,s*.224),(.542,.008,.072),'7f6853',skip='yxX',uvs={'Y':uvbox(16,14,104,15)},tones={'Y':white})
    m.plane(V(0,.001,0),.542,.376,'161820',Y,X)
    for s in (-1,1):
        m.box((0,.005,s*.165),(.542,.008,.045),'534943',skip='Xxy')
        for x in (-.225,.225):
            m.cylinder((x,.009,s*.169),(x,.012,s*.169),.012,iron,6,caps=(False,True))
    for j in range(10):
        m.box((-.24+j*.053333,.006,0),(.024,.008,.285),'454343',skip='zyZ',tones={'Y':'514e49'})
    return m

def rainhead(far=False):
    m=Mesh(ao=.08,rough=.68,metal=.26)
    path=[(0,.072,.297),(0,.167,.186),(0,.306,.195),(0,5.655,.195),(0,5.836,.353),(0,6.041,.362)]
    if not far:path.insert(2,(0,.215,.181))
    # 6.24 + .184 − .291 * .625 − .155. The funnel meets the half-round.
    path[-1]=(0,6.087125,.365)
    m.pipe(path,.055,'393f46',5 if far else 8,ref=X,smooth=True,caps=False)
    if far:return m
    ring=[(.059,0,'252932'),(.077,.071,'364044'),(.112,.091,'516268'),(.113,.103,'2e373b'),
          (.094,.117,'232c34'),(.069,.172,'494f50')]
    m.lathe(V(0,5.915125,.365),ring,8,iron,caps=False,smooth=True)
    for y in (.42,2.82,3.506,5.43):
        # Pipe sits forward of the 128 mm projecting cornice.
        m.box((0,y,.0915),(.057,.057,.183),iron,skip='z')
        m.lathe(V(0,y,.195),[(.073,-.027),(.073,.026)],7,'48524e',caps=False)
    m.cylinder((0,.067,.303),(0,.086,.282),.063,slate,8,caps=False)
    m.cylinder((0,.067,.301),(0,.07,.298),.046,'1e2027',7,caps=(True,False))
    return m
def make(add):
    add('iron-stump','Banded pavement bollard','Hardware','street furniture iron kerb post bollard pedestrian brass town curb',
        'Turned iron neck, rubbed brass band. The wide foot sits on top of the paving.',guard,(32,16),
        states=[('distant','Distant','Simplified neck with a six-sided profile.',lambda:guard(True))])
    add('storm-grate','Ten-bar storm grate','Architecture','rainstorm sewer gutter runoff drain grate street cast iron pavement ground',
        'A dark slot between ten iron bars in a stone collar. Place on the roadway. The opening is self-contained and requires no holes in the ground mesh.',
        grate,(24,44),states=[('distant','Distant','One set of painted slots with a granite surround.',lambda:grate(True))])
    add('zinc-run','Two-storey rainwater pipe','Hardware','eaves architecture house gutter downspout hopper water pipe terrace roof',
        'Floor to gutter for a 6.24 m wall. Set the back of the brackets on the wall face. The foot turns out towards the street.',
        rainhead,(56,13),states=[('distant','Distant','Five-sided pipe from gutter to pavement.',lambda:rainhead(True))])
    add('crossing','Bollards at a crossing','Architecture','pedestrian street post path crossing storm grate drain cobble rain',
        'A clear path between two pairs of posts, with a drain near the kerb. The pivot sits on the back edge of the footway.',
        placed('street-edge')+[part('iron-stump',x,0,1.209) for x in (-2.46,-1.08,1.08,2.46)]+[part('storm-grate',2.446,-.14,1.946)],(-31,32))
