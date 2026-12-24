"""A jettied upper floor and two low-cost infills for a framed street.
Front is +Z. The large gable follows the street grid of the stone terraces.
"""
from mesh import *
from colors import *
from mortar import paste,render,white,grit
from surfaces import board
from build import part
from finish import Pixels
from projectors import project
import random

front=.282
rear=-8.476
half=3.216
eaves=3.
mill='553632'
@lru_cache(None)
def wattle():
    p=Paint(512,256)
    q=random.Random(706)
    paste(p,render(237,236,157),14,11)
    # Distinct runs of weathered oak with checking, knots and square pegs.
    for j in range(6):
        x=259
        y=4+j*41
        c=q.choice(['50332d','54352e','4c302a','603929','55332d'])
        board(p,(x,y,251,39),c,q,knots=1+(j%3),ends=True)
        for i in range(28):
            a=q.uniform(x,x+224);b=q.uniform(y+1,y+37)
            p.line([(a,b),(a+q.uniform(5,22),b-.34)],tint(c,q.uniform(.61,1.342)),q.uniform(.49,1.63))
        if j%2:
            for u in (x+11,x+239):
                p.oval((u-4.7,y+14.1,u+4.4,y+23.6),'2b2224')
                p.oval((u-3.6,y+14.6,u+3.9,y+22.5),'84533b')
                p.line([(u-3,y+16),(u+2.71,y+15.35)],'ac7951',.8)
        p.line([(x+1,y+2),(x+246,y+2)],'754532',.6)
        p.line([(x+1,y+35),(x+235,y+35)],'231e25',.79)
    return p

def post(m,at,w,h,d,grain=0,skip='z',tone=1):
    # The painted pegs stay circular on both ties and upright members.
    t=uvbox(261,5.5+grain%6*41,246,35)
    if h>w:t=t[1:]+t[:1]
    m.box(at,(w,h,d),'442e27',uvs={'Z':t},tones={'Z':tint(white,tone),'Y':'845138'},skip=skip)

def strut(m,a,b,z,r=.142,d=.081,grain=1,tone=1):
    u=V(*a,z);v=V(*b,z)
    unitv=unit(v-u)
    up=unit(np.cross(Z,unitv))
    R=np.column_stack((unitv,up,Z))
    m.box(mix(u,v,.5),(np.linalg.norm(v-u),r,d),'412829',R=R,skip='xXz',
          uvs={'Z':uvbox(260,6+grain%6*41,248,34)},tones={'Z':tint(white,tone),'Y':'704638'})

def frame(m,width=6.432,depth=0,side=False,back=False):
    n=4 if side else 3
    # The glazing bays stay clear between lintel and sill. Braces are
    # individually cut to the outer studs, clear of the leaded lights.
    xs=np.linspace(-width*.5,width*.5,n+1)
    for j in range(n):
        x=(xs[j]+xs[j+1])*.5
        w=width/n
        uv=uvbox(14,11,237,236)
        m.plane(V(x,1.5,depth),w,3,'ffe8c8' if not side else 'eedbbc',Z,X,uv)
    if side:
        for j,x in enumerate([-width*.491,-2.191,0,2.191,width*.491]):
            post(m,V(x,1.5,depth+.034),.158,3,.068,1+2*j,skip='yYz')
        for y,h in [(.117,.234),(.68,.124),(2.446,.151),(2.914,.172)]:
            post(m,V(0,y,depth+.038),width,h,.076,2,skip='Xxz')
        for j,x in enumerate([-3.264,-1.09,1.09,3.264]):
            # Two casements and two braced infill panels.
            if j in (0,3):
                for k in (-1,1):post(m,(x+.687*k,1.552,depth+.026),.105,1.674,.052,j+1,skip='yYz')
            else:
                for k in (-1,1):
                    strut(m,(x-.966,1.55-.817*k),(x+.966,1.55+.817*k),depth+.028+(k+1)*.004,.148,.057,j+2)
        return
    for i,x in enumerate([-3.117,-2.195,-1.412,0,1.412,2.195,3.117]):
        post(m,(x,1.5,depth+.039),.176 if abs(x) in (0,3.117) else .143,3,.078,i%6,skip='Yyz')
    for j,(y,h) in enumerate([(.128,.256),(.685,.137),(2.44,.152),(2.909,.182)]):
        post(m,(0,y,depth+.0425),width,h,.085,j+2,skip='z')
    for k in [-1,1]:
        # One short and one tall rising brace at either outside corner.
        strut(m,(k*2.223,.704),(k*3.094,1.687),depth+.034,.156,.068,4)
        strut(m,(k*1.422,1.597),(k*2.179,2.436),depth+.033,.117,.066,3)
        for x in (.703,1.834,2.643):
            post(m,(k*x,.462,depth+.029),.082,.447,.058,3,skip='yYz')
    if back:return
    # An oversailing plate, dentils and corbels return the weight to the wall.
    post(m,(0,.055,depth+.082),width+.024,.099,.105,5,skip='z')
    for j,x in enumerate([-3.054,-2.192,-1.418,0,1.418,2.192,3.054]):
        points=[(.128,0),(.322,0),(.322,-.096),(.219,-.141),(.141,-.216),(.104,-.268),(.054,-.268),(.054,-.181),(.128,-.181)]
        parts=[[V(x+sg*.076,y,z) for z,y in points] for sg in (-1,1)]
        for i in (0,1):
            for tri in [(0,1,2),(0,2,3),(0,3,8),(3,4,8),(4,5,6),(4,6,7),(4,7,8)]:
                m.face([parts[i][t] for t in tri],'55342b',X*(i*2-1))
        for k in range(1,len(points)):
            j=(k+1)%len(points)
            m.face([parts[0][k],parts[1][k],parts[1][j],parts[0][j]],'533631',Z-Y*.48 if k<6 else -Z,
                   uv=uvbox(309,5+41*(k%5),41,31))

def storey():
    m=Mesh(ao=.194,rough=.874,paint=wattle())
    frame(m,depth=front)
    end=Mesh()
    frame(end,back=True)
    m.put(end,(0,0,rear),rot(180))
    for s in (-1,1):
        r=Mesh()
        frame(r,width=front-rear,side=True)
        # Flat party walls take priority over projecting the side cladding.
        m.put(r,(s*(half-.065),0,(front+rear)/2),rot(s*90),scale=(1,1,.93))
    for s,y in [(-1,0),(1,3)]:
        m.plane(V(0,y,(front+rear)/2),2*(half-.065),front-rear,'56392d',Y*s)
    return m

def distant():
    # Orthographic projection of each infill and timber layer onto a thinner
    # box at the same head heights. Preserve the sill line for every case.
    m=Mesh(rough=.823)
    images=[]
    for i,(w,side,back) in enumerate([(2*half,False,False),(front-rear,True,False),(2*half,False,True)]):
        a=Mesh(ao=.168,paint=wattle())
        frame(a,w,depth=front if not side and not back else 0,side=side,back=back)
        im=project(a,(-w/2,0,w/2,3),(238,106)).image().convert('RGB')
        images.append(im)
    p=Paint(256,384,ss=1)
    for j,img in enumerate(images):paste(p,img,12,5+126*j)
    m.paint=p
    for i,(centre,w,N) in enumerate([((0,1.5,front),half*2,Z),((half,1.5,(front+rear)/2),front-rear,X),
              ((0,1.5,rear),half*2,-Z),((-half,1.5,(front+rear)/2),front-rear,-X)]):
        m.plane(V(*centre),w,3,white,N,right=np.cross(Y,N),uv=uvbox(12,5+126*(i%2 if i==3 else i),238,106))
    for y,s in [(0,-1),(3,1)]:m.plane(V(0,y,(front+rear)/2),half*2,front-rear,'604437',s*Y)
    return m

def make(add):
    add('jettied-floor','Jettied timber floor','Architecture','half-timber framed timber plaster house shop jetty overhang oak structural brace terrace storey gable',
        'A three-metre floor with a 28 cm jetty and seven corbels. Set it at Y 3.24 on the stone shop. Fit two upper windows at X ±0.706, Y 0.76, Z 0.282.',
        storey,(-26,12),states=[('distant','Distant','The infill and oak framing painted down to six faces.',distant)])
