"""Small original paintings for the outside of a shop. All coordinates
in texture pixels. The baked light is masked at the frame and the canopy.
"""
from mesh import *
from colors import *
from mortar import white,paste
from surfaces import board,inset
from plaster import enamel_strip,field
from dresserlight import pitcher
import random
from PIL import ImageFilter

def leaf(p,x,y,ax,ay,w,c):
    t=unit(V(-ay,ax))[:2]
    a=V(x,y)
    b=a+V(ax,ay)
    ps=[a,mix(a,b,.34)+w*t,mix(a,b,.71)+.73*w*t,b,mix(a,b,.59)-.83*w*t,mix(a,b,.31)-w*t]
    p.poly(ps,c)
    p.line([a,b],tint(c,.724),max(.43,.29*w))

def sheaf(p,x,y,s=1):
    # Painted wheat, picked out in two tones of gold. No text or insignia.
    for i in range(-2,3):
        a=i*.172
        v=V(sin(a),-cos(a))
        u=V(-v[1],v[0])
        foot=V(x,y+13*s)+u*i*1.1*s
        c=tint('d6ab64',.942+(.077 if i%2 else 0))
        p.line([foot-s*v*13,foot,foot+s*v*(32-abs(i))],c,.869*s)
        for sign in (-1,1):
            for j in range(4):
                pos=foot+v*(12+j*4-abs(i)+.779*sign)*s
                d=(u*sign*3.26+v*5.254)*s
                p.line([pos,pos+d+v*2.745*s],c,.51*s)
                leaf(p,*pos,*d,1.346*s,c)
        leaf(p,*(foot+v*28*s),*(v*7*s),1.37*s,c)
    for i in range(4):
        p.line([(x-4*s,y+s*(13+i)),(x+4*s,y+s*(11+i))],gilt if i%2 else brass,.82*s)
    for t in (-1,1):
        for j,(w,k) in enumerate([(23,15),(15,6)]):
            leaf(p,x,y+12*s,w*s*t,-k*s,1.97*s,gold)
        p.line([(x+t*5*s,y+s*13),(x+t*14*s,y+s*13),(x+t*19*s,y+s*21)],'e1c178',1.8*s)

def boule(p,x,y,w,c,q,roll=False):
    r=q.uniform
    h=w*r(.43,.58)
    d=h*r(.88,1.07)
    p.oval((x-.593*w,y-d*.19,x+w*.61,y+2.6),'422728')
    p.oval((x-w*.5,y-h*.91,x+w*.5,y),tint(c,.641))
    for j in range(8):
        k=((j+1)/9)
        p.oval((x-w*(.51-k*.192),y-h-.49*k,x+w*(.497-k*.381),y-h*(.15+.558*k)),tint(c,.98+.21*k))
    for j in range(int(w*1.08)):
        a=r(.2,pi-.18)
        y0=r(.3,.928)
        u=x+w*.48*y0*cos(a)
        v=y-.47*h-h*.49*y0*sin(a)
        p.line([(u,v),(u+r(.32,.96),v+r(-.54,.26))],tint(c,r(.661,1.481)),r(.44,1.34))
    if not roll:
        for j in [-.223,0,.211]:
            u=x+w*j
            pts=[(u+w*(-.1+.143*t**.6),y+h*(-.965+.611*t+abs(j)*.26)) for t in np.linspace(0,1,10)]
            p.line(pts,tint(c,.593),w*.056)
            p.line([(u-.034*w,v-.38) for u,v in pts[:-1]],tint('fee3a9',r(.93,1.08)),.032*w)
        p.line([(x-w*.35,y-h*.33),(x-w*.16,y-h*.26),(x+w*.18,y-h*.24)],'e89b44',.6)
    else:
        for i in range(9):
            dy=r(.49,.876)
            u=x+r(-.36,.36)*w
            v=y-dy*h
            p.oval((u-.72,v-.79,u+.81,v+.66),q.choice([cream,'542829','7a3126']))
        for sign in [-1,1]:
            pts=[(x+t*w*.303,y-h*(.832-.154*t*sign)+.19*sin(7*t)) for t in np.linspace(-1,1,9)]
            p.line(pts,cream,1.161)

def sticks(p,x,y,w,q):
    # A group of sticks in a blue earthen crock.
    r=q.uniform
    for i in [-2,2,-1,1,0]:
        a=i*r(.099,.17)
        ht=w*r(.89,1.327)
        v=V(sin(a),-cos(a))
        t=V(-v[1],v[0])
        A=V(x+i*w*.133,y-w*.27)
        B=A+v*ht
        for dx,c,radius in [(0,'673624',.215),(-.025,'b36429',.172),(-.063,'d98b3f',.112)]:
            p.line([A+t*dx*w,B+t*dx*w],c,radius*w)
            b=B+t*dx*w
            p.oval((*[k-radius*w*.499 for k in b],*[k+radius*w*.499 for k in b]),c)
        for t0 in np.arange(.42,.981,.186):
            a=mix(A,B,t0)
            pts=[a-.083*w*t,a+.033*v*w,a+.056*w*(v+t)]
            p.line(pts,'824129',.05*w)
            p.line([k+v*.026*w for k in pts],cream,.029*w)
    p.oval((x-w*.42,y-3,x+w*.49,y+2),'6f3d27')
    p.poly([(x-w*.418,y-w*.56),(x+w*.418,y-w*.56),(x+w*.298,y),(x-w*.31,y)],'404146')
    p.poly([(x-w*.392,y-w*.525),(x+w*.284,y-w*.525),(x+w*.16,y),(x-w*.278,y)],'658080')
    p.line([(x-w*.425,y-w*.574),(x+w*.421,y-w*.574)],sand,w*.072)
    for i in (-1,0,1):leaf(p,x+i*w*.155,y-w*.137,w*.077,-.227*w,w*.037,'c5a96d')
    p.line([(x-w*.273,y-w*.476),(x-w*.229,y-w*.239)],'e6d99b',1.47)

def cake(p,x,y,w,q):
    # Raised porcelain stands with dark rims and little claret topped buns.
    p.oval((x-w*.256,y-5,x+w*.245,y+1),ivory)
    p.poly([(x-5,y-19),(x+5,y-19),(x+3,y-5),(x+10,y-2),(x-11,y-2),(x-3,y-7)],'d7ac79')
    p.oval((x-w*.5,y-23,x+w*.5,y-12),'784227')
    p.oval((x-w*.48,y-23,x+w*.48,y-14),'e7c493')
    for j in [-1,1,0]:
        a=x+w*.27*j
        boule(p,a,y-19,w*.283,'ca7a34',q,True)
        p.oval((a-4,y-32,a+4,y-27),ivory)
        p.oval((a-1.9,y-34,a+1.8,y-30),red)

def bakery(lit=True,rye=False):
    w,h=478,327
    p=Paint(w,h,ss=3,bg='4f2b23')
    q=random.Random(4293 if not rye else 23);r=q.uniform
    for j in range(22):
        board(p,(0,j*15,w,15),q.choice(['643229','753b27','693627','654131']),q,knots=1)
    for i in range(0,w+1,117):p.line([(i,0),(i,h)],'442328',6)
    # Bright rear room and a narrow panelled door to the bakehouse.
    for i,j in enumerate([0,121,204,276,358,478]):
        p.grad((j-10,14,j+7,328),'432525','221e26')
        for k in [0,3]:p.line([(j-8+k,13),(j-8+k,328)],'a86936',.8)
    for i,y in enumerate([141,221,314]):
        x=1
        while x<w:
            length=r(58,73)
            if i==0 and int(x//55)%2==0:
                pitcher(p,x+length*.51,y,r(43,65),q.choice(['7a9080','e9b96d','8a4934','cb7f33']),q,1)
            elif (i==1 and 129<x<200) or (i==2 and (x<53 or 280<x<377)):
                sticks(p,x+length*.51,y,length*.726,q)
            elif i==2 and x<280 and (x<164 or x>225):
                cake(p,x+length*.55,y,length*.94,q)
            elif i==1 and x>335 and x<410:
                cake(p,x+length*.52,y,length*.99,q)
            else:
                c=q.choice(['b96c36','c97936','b46d39','d08942'])
                if i==1 and int(x//62)%2==0 or i==2 and x>190:
                    for j in [2,1,0]:
                        for a in range(3-j):
                            u=x+(a+.5+.5*j)*length/3
                            boule(p,u,y-j*length*.14,length*.333,c,q,True)
                else:
                    boule(p,x+length*.496,y-length*.262,length*.778,c,q,True)
                    boule(p,x+length*.535,y,length*.931,c,q)
            x+=length+2
        board(p,(0,y,w,10),'975b34',q)
        p.line([(0,y+9.6),(w,y+9.6)],'3a2324',2.1)
        p.line([(0,y+1),(w,y+1)],'f7b857',.88)
        for u in [38,161,276,374]:
            p.fill((u-7,y-4,u+7,y+3),'e6bd72')
            for j in range(5):
                v=u-5+j*2
                p.line([(v,y-2),(v+r(.866,1.64),y-1)],'7b4023',.56)
    for x in [161,323]:
        p.line([(x,0),(x,68)],'43281f',1.6)
        p.fill((x-5,57,x+5,64),brass)
        p.poly([(x-5,60),(x+5,60),(x+17,71),(x-17,71)],'945031')
        p.oval((x-17,69,x+17,75),'ffbd57')
        p.oval((x-6,71,x+6,84),ivory)
    # Small scallops follow the pitch of the upper lights.
    for i in range(18):
        left=i*w/18
        width=w/18
        c='932e2f' if i%2 else 'dfb66e'
        p.grad((left,0,left+width+1,40),'512529' if i%2 else 'a47142',c)
        p.oval((left,25,left+width,51),c)
        pts=[(left+.5*width*(1-cos(t)),38+12.67*sin(t)) for t in np.linspace(0,pi,16)]
        p.line(pts,cream,1.1)
        p.line([(left+1,1),(left+1,39)],tint(c,.79),1.19)
        p.line([(left+3,4),(left+3,35)],tint(c,1.32),1)
    # Painted edge attenuation and warm pools on the two lowest shelves.
    a=np.array(p.image().convert('RGB'),dtype=float)
    v,u=np.mgrid[0:h,0:w]
    light=0
    for x in [161,323]:
        light+=np.exp(-((u-x)/34)**2-((v-78)/28)**2)
        light+=.54*np.exp(-((u-x)/88)**2-((v-159)/132)**2)
        light+=.38*np.exp(-((u-x)/110)**2-((v-284)/73)**2)
    a+=light[:,:,None]*rgb('6b3918')
    a*=np.clip(1.03-.24*(u*2/w-1)**4-.29*(v*2/h-1)**6+.033*field(h,w,np.random.default_rng(58)),.46,1.23)[:,:,None]
    emit=np.clip((a-22)*1.3,0,255)
    noise=field(h,w,np.random.default_rng(91))
    # Reflections change angle at the canted arrises.
    bend=np.maximum(0,117-u)-np.maximum(0,u-361)
    line=(u+.47*v+noise*1.1+.45*bend)%137
    gloss=.049+noise*.013+.087*(line<15)+.023*(line<29)
    if not lit:
        gloss+=.14+.094*abs(bend)/117
        a*=.753
    a+=(rgb('b3cfdb')-a)*gloss[:,:,None]
    rgb8=lambda f:Image.fromarray(np.rint(f).clip(0,255).astype('uint8'))
    return rgb8(a),rgb8(emit).filter(ImageFilter.GaussianBlur(.533))

def lowerpanel(w,h,seed=8):
    p=Paint(w,h,ss=3)
    inset(p,(0,0,w,h),'712931','d59146',1)
    s=h*.012
    x=w*.5;y=h*.49
    sheaf(p,x,y,s)
    for t in [-1,1]:
        k=w*.42
        if k>39*s:
            for a in [-1,1]:
                u=x+.71*k*t;v=y+8*a
                leaf(p,u,v,-18*t,9*a,1.94,gold)
                leaf(p,u-11*t,v+4*a,-11*t,-5*a,1.27,brass)
        p.oval((x+t*k-2,y-2,x+t*k+2,y+2),brass)
    return p.image().convert('RGB')

@lru_cache(None)
def oven(lit=True):
    p=Paint(512,512)
    glass,light=bakery(lit)
    paste(p,glass,16,8,pad=4)
    if lit:
        p.light=Paint(512,512,ss=1,bg='000000')
        paste(p.light,light,16,8,pad=4)
    paste(p,lowerpanel(174,146),6,350)
    paste(p,lowerpanel(124,142),187,351)
    q=random.Random(729)
    for j,(a,b,c) in enumerate([('331e28','67222d','a74d39'),('4a2d25','724331','cd9c61'),
        ('663825','ac7844','eac98c'),('151c27','35212a','91503a')]):
        enamel_strip(p,324,350+38*j,182,32,a,b,c,q)
    return p
