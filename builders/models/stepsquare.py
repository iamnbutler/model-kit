"""Three broad limestone treads. The centre rear of the footprint is
the origin. On every level the stone stays flat under a foot, a chair
or a pot. Only the front arris and the narrow joints recede."""
from freestone import *
from build import part
from reveals import SPAN,THICK
from math import cos,sin
import random
RISE=.158
FRONTS=[1.352,.946,.526]
WIDTHS=[2.032,1.996,1.958]
HEIGHT=RISE*3
PALE='fceaca'
LIGHT='fae1c4'
BED='d2c9bc'
BASE='c9bea9'
TOE='947c65'
def block(m,a,b,lo,hi,d,k,lev,rng,first,last):
    # Independent dressing at both returns. The visible outer corners
    # are blunted more than the abutments at a joint.
    q=rng.uniform
    top_margin=.0078 if lev else q(.0048,.0086)
    dx=.0149 if first else .0041
    ex=.0138 if last else .0036
    lip=.0325 if first else .016
    end=.0297 if last else .016
    n=1 if lev else max(4,int((b-a)/.117))
    # Order from the left return across the nose to the right return.
    # Each station has a position in the horizontal plane, top inset,
    # height of the chamfer and colour of the arris.
    spine=[(a,0.,dx,0.,.0121,BED),(a,d-lip,dx,0.,.0126,LIGHT)]
    for i in range(n+1):
        x=a+lip+(b-end-a-lip)*i/n
        wear=0 if lev else np.exp(-((x-.129*k+.059)/.462)**2)*q(.0027,.0061)
        chip=0 if lev or i in (0,n) else q(.0033,.0094) if rng.random()<.192 else 0
        z=d-wear
        spine.append((x,z,0.,top_margin+chip,.009+wear+chip*1.11,
                      tint('ffeacc',q(.913,1.023))))
    spine.extend([(b,d-end,-ex,0.,.0126,LIGHT),(b,0.,-ex,0.,.0121,BED)])
    lower=[];upper=[];rim=[]
    for x,z,rx,rz,bevel,c in spine:
        lower.append(V(x,lo,z))
        upper.append(V(x,hi-bevel,z))
        rim.append(V(x+rx,hi,z-rz))
    shade=tint('ffffff',q(.943,1.))
    centre=V(.5*(a+b),hi,.593*d)
    tx=m.tile
    v=q(-8.356,2.37);u=q(-4.41,2.72)
    uflat=u
    def face(w,c,p,uv):m.face(w,[rgb(a)*shade/255. for a in c],p,uv)
    for i in range(len(spine)):
        j=(i+1)%len(spine)
        A,B=lower[i],lower[j]
        p,q1=upper[i],upper[j]
        r,s=rim[i],rim[j]
        a1,a2=spine[i][-1],spine[j][-1]
        tr=[centre,r,s]
        face(tr,[PALE,a1,a2],Y,[V(uflat+w[0],v-w[2])*tx for w in tr])
        if j==0:continue
        if (i==0 and not first) or (i==len(spine)-2 and not last):
            # The side face is hidden by its neighbour. Retain both
            # chamfers of the joint to show a narrow shadow line.
            side=True
        else:side=False
        l=np.linalg.norm(B-A)
        out=unit(np.cross(B-A,Y))
        start,end=u,u+l
        if not side:
            face([A,B,q1,p],[TOE,TOE,tint(BASE,1.138),tint(BASE,1.138)],out,
                [V(c,v-e[1])*tx for e,c in [(A,start),(B,end),(q1,end),(p,start)]])
        face([p,q1,s,r],[BED,BED,a2,a1],out+Y,
            [V(c,v-e[1]-abs(e[2]-f[2])*.41)*tx for e,f,c in [(p,p,start),(q1,q1,end),(s,q1,end),(r,p,start)]])
        u=end

def three(lev=0):
    m=stone(lev)
    rng=random.Random(561)
    for k,(d,w) in enumerate(zip(FRONTS,WIDTHS)):
        lo=k*RISE;hi=lo+RISE
        if lev==2:
            m.box(V(0,(lo+hi)*.5,d*.5),V(w,RISE,d),'8e725b',tones={'Y':'c8ad83'},skip='yz')
            continue
        xs=[-w*.5,*[[-.471,.258],[-.304,.591],[-.598,.342]][k],w*.5] if not lev else [-w*.5,w*.5]
        for i,(a,b) in enumerate(zip(xs,xs[1:])):
            block(m,a,b,lo,hi,d,k,lev,rng,i==0,i==len(xs)-2)
    return m

def base(lev=0):
    # Stretcher bond without a projecting nosing so the threshold and
    # wall can sit on the full bed behind a set of steps.
    m=stone(lev)
    w=SPAN
    if lev==2:
        m.box(V(0,HEIGHT/2,-THICK/2),V(w,HEIGHT,THICK),'947458',tones={'Y':'bda777'},skip='y')
        return m
    rng=random.Random(738)
    tx=m.tile
    for i in range(3):
        lo=RISE*i;hi=lo+RISE
        xs=[-w*.5]+[j*.488-(.244 if i==1 else 0) for j in range(-2,4 if i==1 else 3)]+[w*.5]
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            tinting=rng.uniform(.867,1.)
            u,v=rng.uniform(-1.,2.),rng.uniform(-2.,1.)
            c=tint(LIGHT,tinting)

            if lev:
                m.face([V(a,lo,0),V(b,lo,0),V(b,hi,0),V(a,hi,0)],
                    [tint(BASE,.783),tint(BASE,.783),c,c],Z,uv=uvbox(u*tx,v*tx,(b-a)*tx,RISE*tx))
                continue
            outer=[(a,lo),(b,lo),(b,hi),(a,hi)]
            inset=.0063
            inner=[(a+inset,lo+inset),(b-inset,lo+inset),(b-inset,hi-inset),(a+inset,hi-inset)]
            def xy(p):return [V(u+x,v-y)*tx for x,y,z in p]
            p=[V(x,y,-.005) for x,y in outer]
            r=[V(x,y,0) for x,y in inner]
            for t in range(4):
                verts=[p[t-1],p[t],r[t],r[t-1]]
                m.face(verts,[TOE,TOE,c,c],Z,xy(verts))
            m.face(r,[tint(BASE,tinting),tint(BASE,tinting),c,c],Z,xy(r))
    s=.005 if not lev else 0
    m.box(V(0,HEIGHT/2,-(THICK+s)/2),V(w,HEIGHT,THICK-s),BASE,skip='Zy',
        uvs={'Y':uvbox(0,0,w*tx,(THICK-s)*tx),'z':uvbox(0,0,w*tx,HEIGHT*tx),
          'x':uvbox(0,0,(THICK-s)*tx,HEIGHT*tx),'X':uvbox(0,0,(THICK-s)*tx,HEIGHT*tx)})
    return m

def make(add):
    for slug,name,builder,word,desc in [
        ('limestone-steps','Three limestone steps',three,'stair seat stoop step threshold stairs doorway porch',
          'Three rises of 158 mm. The top landing is 526 mm deep, with two 41 cm treads. Place the rear edge against the wall at ground level. The top meets a floor 474 mm up.'),
        ('limestone-base','Dressed limestone base',base,'ashlar foot wall base plinth course terrace street',
          'Three courses under a 2.928 m wall. Full bed 244 mm deep. Origin at ground level in the middle of the street face, which looks towards +Z.')]:
        add(slug,name,'Architecture','stone building entrance limestone rough shop street rustic '+word,
            desc,builder,(28,25),states=[
             ('room','Room','Simplified outer profile and a small colour map.',lambda f=builder:f(1)),
             ('distant','Distant','Solid colours, same rise, run and bearing surfaces.',lambda f=builder:f(2))],
            summary='One stone material. Fine sand, seams in the bedding and tiny shells come from the same repeating relief field.')
