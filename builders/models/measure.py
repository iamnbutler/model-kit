"""One formed sheet, nested seam, spun grip with a turned boxwood end."""
from mesh import *
from colors import *
from build import part
from support import seat,surface
from surfaces import board
from mortar import white,grit
import random
from scipy.ndimage import gaussian_filter

def zincwash():
    p=Paint(192,128,ss=2)
    board(p,(9,76,177,48),'ad713e',random.Random(311),knots=2)
    grit(p,(14,4,175,66),('858584','b8bdbc'),981,.112)
    q=random.Random(71)
    for k in range(66):
        u=q.uniform(14,174);v=q.uniform(5,69)
        p.line([(u,v),(u+q.uniform(1,13),v+.25)],q.choice(['b8c6c6','717a7f','d6d6d1']),.44)
    return p

def scoop():
    m=Mesh(paint=zincwash(),rough=.423,metal=.323,ao=.017)
    # Inclined mouth with a flared lip. +Z is the cutting edge.
    def arc(t,k):
        return V((.058-.0025*k)*sin(t),.0515746-(.052-.0025*k)*cos(t),0)
    def point(a,d,k):
        v=arc(a,k)
        z=-.084+k*.0025+d*(.189-.067*(1-cos(a))-.005*k)
        return v+Z*z
    rows=[-1.887,-1.52,-1.119,-.793,-.422,-.128,.128,.422,.793,1.119,1.52,1.887]
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in [0,1]:
            u,v,x,z=point(a,0,k),point(a,1,k),point(b,0,k),point(b,1,k)
            m.face([u,v,z,x],white,(v-V(0,.052,v[2]))*(1-2*k),
              uv=[(17,7+j*5),(171,7+j*5),(171,12+j*5),(17,12+j*5)],smooth='inside' if k else 'rolled zinc')
        a0=point(a,1,0);b0=point(b,1,0);a1=point(a,1,1);b1=point(b,1,1)
        m.face([a0,a1,b1,b0],'ece9ce',Z+Y)
        m.face([a0-Z*(a0[2]+.084),b0-Z*(b0[2]+.084),V(0,.044,-.084)],'72767b',-Z)
        m.face([point(a,0,1),point(b,0,1),V(0,.044,-.0815)],'b9beb6',Z)
    for t in [rows[0],rows[-1]]:
        a=point(t,0,0);b=point(t,1,0)
        m.face([a,b,point(t,1,1),point(t,0,1)],'bdbab3',Y)
        m.cylinder(a-.001*Z,b,(.0036,.0026),'a8b5b5',5)
    # Folded back, lined with a bright return at the open edge.
    q=[point(k,0,0) for k in (rows[0],rows[-1])]
    m.face([q[0],q[1],V(0,.044,-.084)],'767e85',-Z)
    m.face([point(rows[0],0,1),point(rows[-1],0,1),V(0,.044,-.0815)],'b8b8b1',Z)
    m.face([q[0],q[1],point(rows[-1],0,1),point(rows[0],0,1)],zinc,Y)
    axis=unit(-Z+Y*.31)
    p=V(0,.043,-.098)
    # Loft the angled socket into the flat backplate without a butt joint.
    u=V(0,.043,-.084)+circle(8)@basis(-Z)[:,:2].T*.0245
    v=p+circle(8)@basis(axis)[:,:2].T*.021
    for j in range(8):
        m.face([u[j-1],u[j],v[j],v[j-1]],'9ba4a3',smooth='neck')
    m.cylinder((0,.043,-.0815),(0,.043,-.0775),(.013,.008),brass,8,caps=(False,True),smooth=True)
    m.lathe(p,[(.021,0,'b8b9a7'),(.02,.008,'828687'),(.012,.025,'9c9f99'),(.014,.042,'444549'),
             (.015,.048,'b7843e')],8,zinc,axis=axis,smooth=True,caps=(False,True))
    first=len(m.faces)
    m.lathe(p,[(.011,.048,white,12),(.016,.057,white,23),(.013,.068,white,32),(.018,.129,white,144),
              (.019,.152,white,161),(.015,.167,white,174),(.01,.17,white,182)],8,cedar,axis=axis,
              smooth=True,uv=(78,121),caps=(False,True))
    for rec in m.faces[first:-1]:rec[2][:]=rec[2][:,::-1]
    m.faces[-1][1][:]=rgb(leather)
    return m

def make(add):
    add('grain-dipper','Zinc grain scoop','Tools','kitchen metal grain measure scoop flour sugar coffee food store bakery mill provisions dipper wooden handle',
        'Drawn zinc, a boxwood grip and a brass ferrule. The handle runs towards −Z. Place the underside of the mouth on a board.',scoop,(32,23))
    rest=surface('mill-sack:flour')
    add('scooped-flour','Scoop in a flour sack','Food','measure sack flour mill bakery kitchen food linen cereals grain dipper',
        'A little flour dug from a mill sack. The scoop is set into the surface, handle lifted clear of the cuff.',
        [part('mill-sack',state='flour'),seat(rest,'grain-dipper',.017,.017,angles=(-38,34,3),sink=.017)],(24,37))
