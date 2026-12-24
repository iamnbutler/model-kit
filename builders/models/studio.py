"""Working tables, a shallow drawer and a shop counter."""
from mesh import *
from colors import *
from build import part
from joinery import grain,timber,strut
from surfaces import shop_top,arc
import random
white='ffffff'

def handle(m,x,y,z,far=False):
    if far:
        m.box((x,y,z+.019),(.136,.032,.041),brass,skip='z')
        return
    for s in [-1,1]:
        m.cylinder((x+s*.068,y,z-.003),(x+s*.068,y,z+.009),.017,bronze,7,caps=(False,True))
        m.cylinder((x+s*.068,y,z+.008),(x+s*.068,y,z+.012),.009,gold,6,caps=(False,True))
    arc(m,[(x+a,y+b,z+d) for a,b,d in [(-.068,0,.006),(-.068,-.012,.036),(-.052,-.022,.048),
        (.052,-.022,.048),(.068,-.012,.036),(.068,0,.006)]],gold,.006,6,ref=X)

def bench(opened=False,far=False):
    m=Mesh(ao=.135,paint=shop_top(),rough=.78,metal=.02)
    # A clear, level working plane. The board ends extend just beyond the apron.
    timber(m,(0,.795,0),(1.68,.066,.676),plank,5)
    for ps,c,u,*_ in m.faces:
        if np.allclose(ps[:,1],.828):
            u[:]=uvbox(3,259,506,201)
            c[:]=255
        elif np.allclose(ps[:,2],.338):
            u[:]=uvbox(5,469,502,36)
            c[:]=255
    for s in [-1,1]:
        x=s*.704
        for r in [-1,1]:
            z=r*.252
            timber(m,(x,.382,z),(.096,.764,.09),oak,3+int(r*s),skip='Y')
            if not far:
                # A square boot protects the leg when the bench is dragged.
                m.box((x,.056,z),(.098,.068,.092),walnut)
                m.box((x,.078,z),(.1,.014,.095),bronze,skip='yY')
                if r>0:
                    for y in (.192,.658,.724):
                        m.cylinder((x,y,.29),(x,y,.303),.011,walnut,6,caps=(False,True))
        timber(m,(x,.184,0),(.077,.096,.435),walnut,1,skip='Zz')
        timber(m,(x,.686,0),(.071,.155,.435),'995e39',5,skip='Zz')
    for z in [-.184,.184]:
        timber(m,(0,.176,z),(1.445,.066,.056),walnut,0,skip='Xx')
    # Loose boards sit between the end rails.
    if far:
        timber(m,(0,.223,0),(1.351,.028,.459),oak,2)
    else:
        for i in range(4):
            timber(m,(0,.223,(i-1.5)*.115),(1.345,.028,.112),oak,i)
    timber(m,(0,.689,-.252),(1.353,.147,.045),walnut,4,skip='Xx')
    timber(m,(0,.619,.256),(1.347,.04,.068),walnut,2,skip='Xx',trim='Z')
    timber(m,(0,.691,.252),(.048,.142,.073),walnut,4,skip='Y')
    for s in [-1,1]:
        x=s*.34
        dz=.275 if opened and s==1 else 0
        z=.291+dz
        # Rails are inset far enough to clear the front of each drawer.
        if not far:
            for dr in [-1,1]:
                timber(m,(x+dr*.27,.632,0),(.047,.021,.45),walnut,1)
        m.box((x,.7,z-.016),(.618,.117,.032),spruce,uvs={'Z':uvbox(263,2,244,59)},tones={'Z':white})
        handle(m,x,.711,z,far)
        if dz:
            timber(m,(x,.65,z-.261),(.576,.013,.462),plank,3)
            for r in [-1,1]:
                timber(m,(x+r*.281,.695,z-.260),(.016,.096,.462),wood,5,skip='Zz')
            timber(m,(x,.695,z-.49),(.544,.096,.018),plank,2)
        elif not far:
            # Closed drawers only need visible undersides.
            timber(m,(x,.6965,z-.261),(.572,.106,.459),oak,1)
    return m
wood='b0784b'

def counter(far=False):
    m=Mesh(ao=.105,paint=shop_top(),rough=.68)
    # The right front foot comes up short. A shim carries its weight.
    for s in [-1,1]:
        for l in [-1,1]:
            x=s*.812
            z=l*.276
            h=.025 if l==1 and s==1 else 0
            timber(m,(x,(h+.895)*.5,z),(.098,.895-h,.091),walnut,3+int(l+s),skip='Y')
            if h:
                timber(m,(x+.013,.0125,z+.022),(.147,.025,.15),plank,5,R=rot(-7))
            if not far:
                for y in [.099,.86]:
                    m.box((x,y,z),(.105,.053,.1),dark)
                    m.box((x,y+.009,z),(.107,.012,.102),brass,skip='yY')
        m.box((s*.804,.486,0),(.092,.782,.501),spruce,
              uvs={'X':uvbox(263,137,244,113),'x':uvbox(263,137,244,113)},tones={'X':white,'x':white})
        if not far:
            for z in [-.216,.216]:
                timber(m,(s*.843,.482,z),(.028,.7,.044),walnut,4)
    m.box((0,.476,.253),(1.59,.732,.042),spruce,skip='Z')
    # Three inset panels framed by narrow full-height rails.
    for i,x in enumerate([-.51,0,.51]):
        m.box((x,.471,.277),(.499,.706,.04),bottle,uvs={'Z':uvbox(262,137,245,113)},tones={'Z':white})
        if not far:
            for y in (.166,.776):
                timber(m,(x,y,.301),(.463,.027,.02),walnut,3,trim='Z',skip='z')
    for x in [-.255,.255]:
        timber(m,(x,.477,.288),(.043,.666,.051),walnut,0,skip='yY')
    for y in [.118,.844]:
        timber(m,(0,y,.291),(1.556,.089,.053),walnut,4,trim='Z',skip='Xx')
    for y in [.126,.452]:
        timber(m,(0,y,-.025),(1.59,.031,.522),oak,1,skip='Xx')
        timber(m,(0,y,-.286),(1.575,.049,.045),walnut,4,skip='Xx')
    if not far:
        timber(m,(0,.29,-.018),(.036,.305,.5),walnut,5)
        for x in [-.502,0,.502]:
            # Staff side. Reuse the small drawer handles, turned through 180 degrees.
            d=Mesh()
            d.box((0,.803,.272),(.487,.139,.045),walnut,uvs={'Z':uvbox(263,67,244,62)},tones={'Z':white})
            handle(d,0,.813,.2945)
            timber(d,(0,.817,.013),(.473,.153,.475),cedar,0)
            m.put(d,(x,0,0),R=rot(180))
        timber(m,(0,.721,-.021),(1.566,.03,.559),walnut,0,skip='Xx')
    timber(m,(0,.904,0),(1.852,.051,.699),dark,1)
    timber(m,(0,.947,0),(1.882,.035,.72),'9f5b36',3)
    m.box((0,.928,0),(1.862,.011,.705),gold,skip='Yy')
    return m

dark='693831'

def make(add):
    add('window-bench','Two-drawer workbench','Furniture','bench workbench potter table kitchen craftsman wood studio workshop drawer glazed worn',
        'Pale slip rings and cut marks across a pegged six-board top. Set tools at 82.8 cm and supplies at 23.7 cm.',
        bench,(-27,24),base=('closed','Closed'),
        states=[('open','Drawer open','The right drawer is pulled out by 27.5 cm. The bottom of the well is at 65.65 cm.',lambda:bench(True)),
                ('distant','Distant','A simplified bench for a shop interior seen from outside.',lambda:bench(far=True))])
    add('panel-counter','Panelled shop counter','Furniture','shop wood register counter trim panel drawer pottery retail brass merchant',
        'Three recessed panels face customers. Shelves and pulls face the clerk. A loose wood block props up the short foot. The top is 96.45 cm high.',
        counter,(33,16),states=[('distant','Distant','With simpler feet, open rear shelves and fewer mouldings.',lambda:counter(True))])
    add('wedging-bench','Preparing clay','Equipment','pottery workshop wire wedging brush bench artisan clay ceramic',
        'Clay, cutters and a sponge, with an unfinished cylinder on the back of the bench and spare clay below.',
        [part('window-bench',state='open'),part('cut-clay',-.276,.828,.008,-12),part('cutting-wire',.088,.828,.116,15),
         part('turning-loop',.445,.6565,.454,-9),part('wash-brush',.461,.828,-.045,-64),
         part('boxwood-rib',.347,.828,.093,23),part('thrown-cylinder',-.653,.828,-.172),
         part('honeycomb-sponge',-.607,.828,.11,21),part('slip-bowl',.656,.828,-.133),
         part('cut-clay',-.378,.237,.01,-3),part('cut-clay',-.059,.237,.003,8)],(28,26))
    add('bell-counter','Pottery sales counter','Furniture','shop pottery store counter ceramic display bell shopkeeper retail merchant sales',
        'A brass bell, a pair of blue bells and glazed wares for sale. The pitcher faces the customer.',
        [part('panel-counter'),part('counter-bell',.671,.9645,.091),part('honey-jug',-.296,.9645,-.106,29),
         part('blue-handbell',-.644,.9645,.086,-19),part('blue-handbell',-.462,.9645,.117,8),
         part('moss-milk-jug',-.105,.9645,.061,-38),part('stem-vase',-.646,.9645,-.156,8)],
         (-30,17))
