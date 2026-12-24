"""Street side and back entrance. 2.00 × 2.80 bays, exterior faces +Z."""
from mesh import *
from colors import *
from mortar import yardstone,stone,white
from build import part
from projectors import rebate

def bay(m,w,b,t):
    # Preserve 18 cm backset for replacing these bays with detailed interiors.
    def plaster(x,y,r,h,skip):
        uv=uvbox(14+(x-r*.5+1)*120,14+(2.8-y-.5*h)*236/2.8,r*120,236*h/2.8)
        back=uvbox(14+(1-x-.5*r)*120,14+(2.8-y-.5*h)*236/2.8,120*r,236*h/2.8)
        m.box((x,y,-.09),(r,h,.18),'927257',skip=skip,uvs={'Z':uv,'z':back},tones={'Z':white,'z':'fbe6ce'})
    for k in (-1,1):
        plaster(k*(.5+w*.25),1.4,1-.5*w,2.8,'yY'+('X' if k==1 else 'x'))
    if b:plaster(0,b*.5,w,b,'Xxy')
    plaster(0,1.4+t*.5,w,2.8-t,'XxY')

def passage():
    m=Mesh(ao=.164,paint=yardstone(),rough=.786)
    bay(m,1.194,0,2.294)
    for s in (-1,1):
        m.box((s*.551,1.105,-.065),(.092,2.21,.209),spruce,skip='Yy')
        m.box((s*.598,1.167,.021),(.079,2.334,.051),'345145',skip='zy')
    m.box((0,2.252,-.066),(1.194,.084,.205),'234744',skip='Y')
    stone(m,(0,2.353,.055),(1.374,.118,.11),'ecdac2',skip='z')
    stone(m,(0,.023,.009),(1.02,.046,.226),'ecdac2',skip='y')
    wood='425549'
    m.box((0,1.13,-.094),(1.01,2.16,.068),wood,skip='XxyY')
    for x in (-.437,.437):m.box((x,1.13,-.044),(.136,2.16,.035),spruce,skip='zYy')
    for y,h in [(.152,.204),(.924,.128),(2.126,.168)]:
        m.box((0,y,-.043),(.738,h,.036),'2a4740',skip='zXxyY')
    m.box((0,1.132,-.048),(.087,1.8,.029),spruce,skip='zyY')
    for x in (-.204,.204):
        for y,h in [(.554,.55),(1.514,.983)]:
            m.box((x,y,-.056),(.282,h,.021),'385049',skip='z')
    m.box((-.435,1.006,-.023),(.059,.183,.017),bronze)
    m.cylinder((-.435,1.024,-.016),(-.435,1.024,.04),(.019,.037),brass,6,caps=(False,True))
    m.box((0,.935,-.014),(.298,.053,.025),brass,skip='z')
    return m
def worklight(closed=False):
    m=Mesh(ao=.11,paint=yardstone(),rough=.733)
    bay(m,1.596,1.021,2.512)
    stone(m,(0,1.014,.009),(1.79,.101,.339),'fcead8')
    stone(m,(0,2.533,.012),(1.718,.147,.298),'fceedb')
    for x in (-.758,.758):m.box((x,1.767,-.06),(.08,1.409,.187),bottle,skip='yY')
    for y in [1.099,2.425]:
        m.box((0,y,-.062),(1.462,.069,.165),spruce,skip='xX')
    for x in (-.36,0,.36):
        m.box((x,1.764,-.018),(.031,1.26,.046),bottle,skip='yY')
    for y in (1.55,1.97):
        m.box((0,y,-.026),(1.439,.036,.073),'324639',skip='xX')
    if closed:
        m.box((0,1.746,-.109),(1.44,1.367,.061),'465155',skip='YyxX',tones={'Z':['424450','383949','7e989f','728291']})
    return m

def distant(source):
    return rebate(source(),(-1,0,1,2.8),[(-1,0),(-.638,0),(-.581,-.03),(.581,-.03),(.638,0),(1,0)],(96,128))
def make(add):
    add('entry-bay','Passage entrance','Architecture','street door external yard service stone frame panel shop rear stair narrow 2m wall',
        'A slim panelled door for service alleys. Set the outer plaster face at Z zero on the 2 m opening, level with the shop floor.',passage,(29,14),states=[
            ('distant','Distant','Painted joinery over a shallow recess.',lambda:distant(passage))])
    add('high-panes','High workroom panes','Architecture','window shop street light atelier clear workshop facade daylight panel wall 2m stone',
        'Twelve open panes and a projecting stone sill. The external plaster faces +Z. Set the inside face 18 cm behind the wall line.',worklight,(28,12),
        base=('clear','Clear lights'),states=[('closed','Reflections','Blue-grey reflections screen off an empty room.',lambda:worklight(True)),
        ('distant','Distant','A shallow projected reflection panel.',lambda:distant(lambda:worklight(True)))])
