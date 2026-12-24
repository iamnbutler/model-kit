"""Half pans in a hinged pocket tin. Roll the lid back to mix colour in two
pressed recesses. Keep the interior out of the static closed version.
"""
from coastprint import *
from build import part
from metalpress import pressing

AXIS=V(0,.01336,-.0337)
TRAVEL=157.
WIDTH=124.
DEPTH=62.6
BED=1.81
H=19.67
NICKEL='b9b5a7'
CHROME='c1b8a0'
DARK='1a2d3c'
CATCH='b99057'
PERIOD=3.374

def metal(m,fn):
    j=len(m.faces)
    fn()
    for p,c,u,*aa in m.faces[j:]:u[:]=(256,6)
def hinge(m,case=True,coarse=False,bored=False):
    def part():
        for side in [-1,1]:
            # Four millimetres of spring and a small daylight gap at the
            # knuckle. The eye is an integral part of the moving leaf.
            if case:
                for a,b in [(19,29.97),(45.93,55)]:
                    m.cylinder(AXIS+X*a*.001*side,AXIS+X*b*.001*side,.00153,NICKEL,8)
                    m.box(V((a+b)*.0005*side,.01239,-.03224),((b-a)*.0009,.00131,.00372),CHROME,skip='Z')
                # The pin is hidden inside the barrel except at the ends.
                pieces=[(29.97,45.93)] if bored else [(29.97,30.34),(45.57,45.93)]
                for a,b in [(18.32,19),(55,55.679)]+pieces:
                    m.cylinder(AXIS+X*a*.001*side,AXIS+X*b*.001*side,.000833,CATCH,6,caps=(a<19,b>55))
            else:
                if bored:
                    pressing(m,[(.985,30.34,DARK),(1.534,30.34,NICKEL),(1.534,45.57,NICKEL),
                              (.985,45.57,NICKEL),(.985,30.34,DARK)],10,at=AXIS,axis=X*side)
                else:m.cylinder(AXIS+X*.03034*side,AXIS+X*.04557*side,.001534,NICKEL,8)
                m.box(V(.037955*side,.01426,-.03164),(.01491,.00139,.00208),CHROME,skip='Z')
        if case:
            m.box(V(0,.01026,.03194),(.01912,.00423,.00167),NICKEL,b=.00054,skip='z')
            m.box(V(0,.01041,.03283),(.0121,.00179,.00058),CATCH,skip='z')
        else:
            m.box(V(0,.01438,.03211),(.01964,.0015,.00243),NICKEL,b=.00072,skip='z')
            m.box(V(0,.01391,.03383),(.021,.00139,.00221),CATCH,b=.00104)
            if not coarse:
                for x in [-.0039,0,.0039]:
                    m.box(V(x,.01464,.034),(.00093,.000121,.00112),'cfaa63',skip='y')
    metal(m,part)

def well_uv(p):
    return np.column_stack((256+p[:,0]*4.18e3,384-p[:,2]*4.18e3))
def lid(m,closed=False,mid=False,bored=False):
    uv=stamp_uv(117.32,55.95,14,13,484,230)
    outer=[(117.32,55.95,4.21,H,INK),(121.61,60.44,6.29,H-.84,'355467'),
           (123.74,62.41,6.76,17.32,INK),(124.21,62.84,6.82,14.99,INK),
           (124.99,63.42,6.83,14.4,'496172'),(124.76,63.31,6.89,13.61,INK)]
    inside=[(122.67,61.32,6.04,13.61,NICKEL),(120.51,59.18,5.32,14.19,CHINA),
            (118.93,57.59,5.27,15.41,'fffcf2')]
    if mid:outer=outer[0::2]+outer[-1:]
    if closed:
        # Dark recessed underside. Shallow depth keeps the lid seam open
        # to light without including wells or a solid false painted seam.
        shell(m,outer+[(121.54,59.41,6.2,13.609,'1d313f')],2,back=True,start=(WHITE,uv),end=(DARK,))
    else:
        _,border=shell(m,outer+inside,1 if mid else 2,back=True,start=(WHITE,uv))
        if mid:
            cover(m,border,WHITE,False,well_uv)
            m.box(V(0,.01485,0),(.004,.00112,.054),CHINA,skip='Y')
        else:
            holes=[]
            for sign in (-1,1):
                # Inverted return on the underside of the closed lid.
                start,_=shell(m,[(55.44,53.6,5.42,15.41,CHINA),(54.4,52.69,5.27,15.75,'f7f3df'),
                    (52.51,50.51,4.97,17.24,'e6dcc4'),(49.61,47.85,4.13,17.86,'eee8da')],
                    3,sign*29.44,back=True,end=(WHITE,well_uv))
                holes.append(start)
            punched(m,border,holes,WHITE,False,well_uv)
    hinge(m,False,mid or closed,bored)

def middle(j):
    return (j%5-2)*22.33,(-1 if j<5 else 1)*13.06
def cake_uv(j,x,z):
    u,v=56+100*(j%5),576+128*(j//5)
    def uv(p):
        return np.column_stack((u+(p[:,0]-.001*x)*4.91e3,v+(p[:,2]-.001*z)*4.89e3))
    return uv
def colours(m,mid):
    for i,c in enumerate(COLOURS):
        x,z=middle(i)
        uv=cake_uv(i,x,z)
        wet=i==6
        if mid:
            m.box(V(x*.001,(.01274+BED*.001)*.5,z*.001),(.0211,.01274-BED*.001,.0248),
                  'eadfc5',skip='y',tones={'Y':WHITE},uvs={'Y':uv(np.array([V(x+u,12,z+v)*.001 for u,v in rect(21.1,24.8)]))[[3,2,1,0]]})
            continue
        # Press the cake directly into a cream container. Its chipped inner
        # edge is part of the same continuous section. The spent blue is low.
        height=11.26 if wet else 12.1+(i%3-1)*.12
        body=[(20.8,24.31,1.51,BED,'d5cbb9'),(21.2,24.74,1.49,12.36,'e2dfd5'),
              (20.74,24.26,1.33,12.76,'f6efdb'),(18.25,21.86,1.09,12.76,CHINA),
              (17.98,21.55,1.08,height,'b5a88c')]
        _,a=shell(m,body,1,x,z)
        b=rim(15.87,19.3,2.54,height-(1.01 if wet else .24),x+.34,z-.32,1)
        band(m,a,b,WHITE,uv=uv)
        v=V(x+1.07,height-(2.18 if wet else .88),z-.86)*.001
        for j,p in enumerate(b):
            cover(m,[b[j-1],p,v],WHITE,True,uv)

def base(m,closed=False,mid=False,bored=False):
    outer=[(116.71,56.33,4.46,0.,INK),(121.31,60.41,5.86,1.03,'355566'),
           (123.55,62.31,6.35,3.05,INK),(124,62.62,6.54,11.77,INK),
           (124.62,63.13,6.75,12.18,'3f5d6e'),(124.53,63.11,6.51,13.17,INK)]
    inner=[(122.36,61.04,5.73,13.17,NICKEL),(121.54,60.44,5.36,12.51,'f9f4e1'),
           (120.7,59.51,5.16,4.17,'ede6db'),(117.4,56.2,4.1,BED,CHINA)]
    if mid:outer=outer[0::2]+outer[-1:]
    if closed:shell(m,outer+[(119.,58.,4.78,13.17,DARK)],2,start=(DARK,),end=(DARK,))
    else:
        shell(m,outer+inner,1 if mid else 2,start=(DARK,),end=('c0baac',))
        # Turned clips spring against the edges of the pans.
        for i in [-1,1]:
            m.box(V(.05793*i,.00662,0),(.00312,.00962,.04929),'b3b5ae',skip='y')
            if not mid:
                for z in (-.013,.013):
                    m.box(V(.05627*i,.01084,z),(.00177,.00092,.0165),'dcc490',skip='y')
        colours(m,mid)
    hinge(m,True,mid or closed,bored)
def keys():
    out=[]
    for u in np.linspace(0,1,18):
        out.append([.17+.893*u,0,-TRAVEL*u*u*(3.-2.*u),0])
    return [[0,0,0,0],*out,*[[PERIOD-t,0,x,0] for t,_,x,z in out[::-1]],[PERIOD,0,0,0]]
def paintbox(state='closed'):
    if state=='distant':
        m=Mesh(rough=.44)
        shell(m,[(122,60,4.,0,INK),(124,62,4.,4.,INK),(124,62,4.,14.,INK),
                 (124,62,4.,17.,'657078'),(117,56,3.,H,INK)],1,start=(DARK,),end=(INK,))
        m.box(V(0,.013,.032),(.022,.004,.004),CATCH)
        return m
    closed=state=='closed'
    mid=state=='table'
    m=Alloy(*finish(closed),rough=.422)
    base(m,closed,mid,state=='action')
    if state=='action':
        m.joint(len(m.faces),'Enamel lid',AXIS,keys())
        lid(m,bored=True)
    else:
        second=Mesh()
        lid(second,closed,mid)
        R=rot(0 if closed else -TRAVEL,X)
        m.put(second,AXIS-R@AXIS,R)
    return m

def make(add):
    add('pocket-colours','Pocket watercolours','Tools','art paint artist pocket paintbox paint tin watercolour watercolor palette travel supplies hinged metal holiday painting enamel',
        'A blue pocket tin with an enamel sailing boat and a sprung clasp. Packed away, without the hidden paints. Pivot below centre.',
        paintbox,(18,43),base=('closed','Closed'),states=[
           ('open','Ready to paint','Ten used cakes, two mixing wells and a fresh pool of blue. Lid back by 157 degrees.',lambda:paintbox('open')),
           ('action','Open and close','The hinge turns about the centre of the nickel barrel.',lambda:paintbox('action')),
           ('table','Table','The open tin with simplified pans, for wider views.',lambda:paintbox('table')),
           ('distant','Distant','Shut, with a small brass catch and no textures.',lambda:paintbox('distant'))],
        summary='One indexed material for the case, artwork, cakes and enamel. The moving version separates the lid for two draws. Closed and distant states omit all ten cakes.')
