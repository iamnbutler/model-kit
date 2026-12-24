"""Two pairs of folding outside shutters. The outer leaf rotates about the
wall hinge, the inner travels on the end of the outer while staying parallel.
All coordinates on the same sill mounting as the sash with a geranium.
"""
from mesh import *
from colors import *
from plaster import enamel_strip
from mortar import white
from projectors import panel
from build import part
import random

arm=.291
end=.583
stop=174.
bottom=.158
height=1.767
h=bottom+.5*height
zero=.187
strap=.045
pin=V(-end,0,zero)
min_z=.149

@lru_cache(None)
def enamel(sage):
    p=Paint(192,96)
    q=random.Random(174 if sage else 991)
    for i in range(4):
        tint0=['233c33','49745b','aaba7e'] if sage else ['263040','3a5963','89a2a1']
        enamel_strip(p,14,2+23*i,174,20,*tint0,q)
    return p

def wing(s,inner=False,sage=True):
    m=Mesh()
    base='365947' if sage else '2d4256'
    which=1 if inner else 0
    d=.029
    z=zero-.022
    a=pin[0]+arm*which
    def bar(x,y,w,l,j,skip):
        uv=uvbox(15,4+j*23,171,16)
        if l>w:uv=uv[1:]+uv[:1]
        m.box((a+x,y,z),(w,l,d),base,skip=skip,uvs={'Z':uv,'z':uv},tones={'Z':white,'z':'ddd5c6'})
    # Slats overlap a little in elevation. The spacing is a real opening.
    lo=.004;hi=arm-.004
    wid=.033
    for i,x in enumerate([lo+wid*.5,hi-wid*.5]):
        bar(x,h,wid,height,(i+which)%4,'')
    for i,y in enumerate([bottom+.031,h,bottom+height-.031]):
        bar(arm*.5,y,hi-lo-wid*2,.062,(i+2*which)%4,'Xx')
    n=10
    pitch=(height*.5-.093)/n
    for run in range(2):
        for j in range(n):
            u=V(a+arm*.5,bottom+.062+run*(height*.5-.031)+j*pitch,z+.012)
            v=u+Y*(pitch+(.006 if j<n-1 else 0))-Z*.024
            x=X*(hi-lo-wid*2)*.5
            uv=uvbox(15,4+23*((j+run*3+which)%4),171,16)
            m.face([u-x,u+x,v+x,v-x],['f1e9ce',white,'9bafa4','a6b3a6'],Z,uv=uv)

    # Centre hinge is behind the stiles. Two short tabs on each leaf.
    for y in [bottom+.252,bottom+height-.252]:
        b=a+(.019 if inner else arm-.019)
        v=V(pin[0]+arm,y,zero-strap)
        start,end0=(.0005,.035) if inner else (-.035,-.0005)
        m.box((b,y+(start+end0)*.5,-.039+zero),(.032,.027,.01),iron,skip='Z')
        m.cylinder(v+Y*start,v+Y*end0,.0082,iron,5,caps=False)
    if not inner:
        for y in [bottom+.223,bottom+height-.223]:
            m.cylinder(pin+Y*(y-.022),pin+Y*(y+.022),.011,brass,5,caps=False)
    out=Mesh()
    out.put(m,R=np.diag((s,1,1)))
    return out
def movement(u):
    t=np.clip(u,0,1)
    return float(stop*.5*(1-cos(t*pi)))
def offset(s,a):
    d=V(arm*s,0,-strap)
    return rot(-s*a)@d-d

def leaves(angle=stop,sage=True,animate=False):
    m=Mesh(ao=.042,rough=.721,paint=enamel(sage),both=True)
    for s in [-1,1]:
        # Strap into the wall. Offset pins sit just outboard of the frame.
        for y in [bottom+.223,bottom+height-.223]:
            m.box((-s*(end+.037),y,.059),(.053,.126,.118),iron,skip='z')
            m.box((-s*(end+.029),y-.031,.151),(.052,.016,.078),iron,skip='z')
            m.cylinder((-s*end,y-.044,zero),(-s*end,y-.023,zero),.008,brass,5,caps=(True,False))
    for s in [-1,1]:
        label='West' if s==1 else 'East'
        p=pin*V(s,1,1)
        delay=0 if s>0 else .38
        t=np.concatenate(([0],np.linspace(.27+delay,1.93+delay,69),np.linspace(4.04-delay,5.70-delay,69),[6]))
        track=[(k,movement(min((k-delay-.27)/1.66,(5.7-delay-k)/1.66))) for k in t]
        if animate:m.joint(len(m.faces),label+' pivot',p,[(k,-s*a,0,0) for k,a in track])
        R=rot(-s*angle)
        m.put(wing(s,False,sage),p-R@p,R)
        if animate:m.slide(len(m.faces),label+' folding leaf',p+V(arm*s,0,-strap),[(k,*offset(s,a)) for k,a in track])
        m.put(wing(s,True,sage),offset(s,angle))
    return m

def far(angle=stop,sage=True):
    a=leaves(angle,sage)
    # A thin projected screen with a restrained return, enough to read at
    # street distance. Keep the opening clear when deployed at the wall.
    if not angle:return panel(a,(-.589,bottom,.589,bottom+height),(64,92),'314a36',z=.169)
    left=panel(a,(-.879,bottom,-.581,bottom+height),(24,96),'314a36',z=.231)
    left.put(Mesh().put(left),R=np.diag([-1,1,1]))
    return left

def make(add):
    add('folding-shutters','Folding outside shutters','Architecture','shutter folding louvre venetian blinds slats articulated animated window casement shade house town leaf panel',
        'Pairs of louvred leaves for the sash with a geranium. Snap to its exact position. The second leaf travels parallel to the glass, folding to a 30 cm stack on each side.',
        leaves,(23,13),base=('open','Folded back'),states=[
            ('blue','Blue paint','Folded back, with a cool slate finish.',lambda:leaves(stop,False)),
            ('ajar','Partly open','Leaves resting at 118 degrees.',lambda:leaves(118)),
            ('closed','Shut','Louvres catch a little light between the boards.',lambda:leaves(0)),
            ('fold','Unfold and close','Each pair opens in turn during a six-second cycle.',lambda:leaves(0,True,True)),
            ('distant','Distant open','Two narrow folded leaves on cards.',far),
            ('distant-blue','Distant blue','Folded leaves with blue paint.',lambda:far(sage=False)),
            ('closed-far','Distant closed','A single painted screen.',lambda:far(0))])
