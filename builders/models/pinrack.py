"""A peg-fastened sideboard, narrow open sides and a small stock step.
Measurements in metres. Plinth to rear at the wall. The joins between
boards are always below the bearing plane of a pot."""
from pinework import *
from dataclasses import dataclass
LEVELS=(.153,.661,1.051,1.462,1.829,2.191)
THICK=(.058,.061,.041,.039,.041,.049)
DEPTHS=(.572,.613,.533,.497,.493,.554)
W=.882
POST=.076
BACK=.031
STILE=.492
TOP=LEVELS[-1]-THICK[-1]
SHIFT=.000004
TIMBER='8d7972'
OAK='948789'
WORN='c6b5b0'
PEG='b18a6c'
SOOT='796666'
DUST='e3cfc0'
def burnish(l=0):
    m=stock(aged(),bool(l),.832) if l!=2 else Mesh(rough=.749)
    m.ao=(.187,.133,.103)[l]
    return m
def dark(col):return tint(col,V(.648,.485,.363))
def face(m,l,c,size,color=TIMBER,d=0,r=.00231,p=0,skip='',R=None):
    if l==2:
        skips=['xXyYzZ','yYXxzZ','zZyYXx']
        names=skips[d]
        omit=''.join(names['xXyYzZ'.index(k)]for k in skip)
        m.box(c,size,dark(color),skip=omit,R=R)
    else:plank(m,np.asarray(c),size,axis=d,color=color,phase=(.114*p+.067,.238*p-.612),
            R=R,skip=skip,radius=r if not l else 0.)
def ledge(m,l,u,a,b,y,t,s=0,lip=0,cap=False):
    # The raised fillet catches the light. The upper edge feathers
    # into the level plane over the last 3 mm. No strips laid on top.
    if l==2:
        face(m,l,V(0,y-.5*t,(a+b)*.5),V(2*u,t,b-a),OAK,skip='' if cap else 'z')
        return
    n=(3 if t>.056 else 2)if not l else 1
    pitch=m.tile/PITCH
    for k in range(n):
        low=a+(b-a)*k/n
        high=a+(b-a)*(k+1)/n
        c=tint([TIMBER,OAK,OAK][k],1.064-.066*sin(s+2*k))
        co=high-low
        # clockwise around plank starting at bottom rear (+z then +y)
        if k<n-1:
            p=[(0,0,SOOT),(co,0,TIMBER),(co,t-.0019,SOOT),
               (co-.0021,t,OAK),(.0019,t,c),(0,t-.0017,TIMBER)]
        elif l:
            p=[(0,0,SOOT),(co,0,OAK),(co,t,WORN),(0,t,c)]
        else:
            p=[(0,0,SOOT),(co-.00325,0,SOOT),(co,.00307,TIMBER)]
            if lip:
                p.extend([(co,.0082,OAK),(co-.00192,.0107,SOOT),
                          (co-.00162,.01292,TIMBER),(co,.0146,OAK)])
            p.extend([(co,t-.0063,OAK),(co-.00124,t-.0027,WORN),(co-.00477,t,DUST),
                      (.0015,t,c),(0,t-.00161,TIMBER)])
        vertices=[[V(x,y-t+v,low+z)for z,v,_ in p]for x in (-u,u)]
        ptr=(.232*k-.378*s)*pitch
        uu=(.391*s-.117*k)*pitch
        for i,(z,h,cs) in enumerate(p):
            h2=(i+1)%len(p)
            q,g,ce=p[h2]
            if (z==q==0 and (a!=0 or k))or(z==q==co and k<n-1):continue
            side=V(0,z-q,g-h)
            length=np.hypot(z-q,h-g)*pitch
            m.face([vertices[0][i],vertices[1][i],vertices[1][h2],vertices[0][h2]],
                [cs,cs,ce,ce],side,uvbox(uu,ptr,2*u*pitch,length))
            ptr+=length
        # Ends are cut into the supports, except where the shelf projects.
        for j,sg in enumerate((-1,1)):
            if not cap and (high<=BACK+POST or low>STILE-POST*.5 and high<STILE+POST*.5):continue
            # Use triangle strips from a point on the inner side of
            # the moulding to avoid a fan across the small rebate.
            for i in range(1,len(p)-1):
                ids=(0,i,i+1)
                m.face([vertices[j][h]for h in ids],tint(TIMBER,.904),sg*X,
                    uv=[(uu+p[h][0]*pitch,(p[h][1]+.478)*pitch)for h in ids])
def pinrack(l=0):
    m=burnish(l)
    base=LEVELS[0]-THICK[0]
    width=2*(W+POST)
    # Rebated back, ends of the back boards flush with the top rail.
    n=(13,3,1)[l]
    for j in range(n):
        b=width/n
        face(m,l,V(b*(j-.5*(n-1)),(TOP+base)*.5,.5*BACK),V(b,TOP-base,BACK),
             tint(TIMBER,.779+.068*cos(j*2.41)),1,.00146,.29*j,'xX'+('Y'if j else '')+('y'if j<n-1 else ''))
    # A stretcher behind the lowest board and a proud head rail above.
    face(m,l,V(0,base-.027,STILE-.061),V(W*2,.054,.031),SOOT,0,.00321,1.489,'xXY')
    for side in (-1,1):
        x=side*(W+.5*POST)
        for z in (BACK+POST*.5,STILE):
            face(m,l,V(x,TOP*.5,z),V(POST,TOP,POST),OAK if z==STILE else TIMBER,1,.00363,side+z*3.7,'X')
        for i in (range(6)if l==0 else [0,1,3,5]if l==1 else [0,5]):
            # Face pegs finish just proud of the front stile.
            lo=BACK+POST
            hi=STILE-POST*.5
            y=min(TOP,LEVELS[i])
            face(m,l,V(x,y-.038,(lo+hi)*.5),V(.047,.076,hi-lo),TIMBER,2,.0026,side+i*.79,'xX')
            if l==0:
                r=.0089 if i in (0,1,5)else .00688
                a=V(x,y-.032,STILE+POST*.5)
                m.cylinder(a,a+Z*.00229,(r,r*.831),PEG,8,smooth=False,caps=(False,True))
                if i in (0,1,5):
                    k=V(side*(W+POST),y-.034,STILE)
                    m.cylinder(k,k+X*.00218*side,(r,r*.89),TIMBER,8,smooth=False,caps=(False,True))
        # One stop under the counter on each cheek.
        if l<2:
            x=side*(W-.021)
            y=LEVELS[1]-THICK[1]
            face(m,l,V(x,y-.021,.298),V(.042,.042,.482),TIMBER,2,.003,side+3.81)
            face(m,l,V(x,y-.100,.50),V(.042,.116,.054),OAK,1,.003,side+4.33,'X')
    for i,(y,t,z) in enumerate(zip(LEVELS,THICK,DEPTHS)):
        last=i==5
        ledge(m,l,W+POST+.02 if last else W,0. if last else BACK,z,y,t,i,i in (0,1,5),last)
    return m

def riser(l=0):
    # Flat 840 by 396 top. The wide rails make a low, stable stock step.
    m=burnish(l)
    ledge(m,l,.420,0.,.396,.096,.024,1.927,False,True)
    for s in (-1,1):
        face(m,l,V(s*.373,.036,.198),V(.038,.072,.357),TIMBER,2,.0024,s+.571,'Y')
        if l<2:face(m,l,V(0,.055,.198+s*.119),V(.708,.034,.023),OAK,0,.0015,s*2.76,'xXY')
        if not l:
            a=V(s*.392,.055,.198)
            for d in (-1,1):
                v=a+Z*.119*d
                m.cylinder(v,v+s*X*.00126,(.00511,.0048),PEG,7,smooth=False,caps=(False,True))
    return m
STATES=(None,'room','distant')
def make(add):
    for name,title,tags,desc,fun in [
        ('pin-rack','Pegged shop dresser','shelf store rack wall dresser storage shop pottery kitchen oak plank display',
         'Deep lower bay with a projecting counter. Working levels at 153, 661, 1051, 1462, 1829 and 2191 mm. Place against a wall at floor height.',pinrack),
        ('ware-step','Little stock step','step riser kitchen shop shelf plank ledge stall stand display',
         'Low oak display stand with four side pins and a full loading surface. The flat top is 96 mm high, 840 mm wide and 396 mm deep.',riser)]:
        add(name,title,'Furniture',tags+' peg timber wood joinery',desc+' The centre of the back lower edge is the origin.',
            lambda f=fun:f(),(21,19 if fun==pinrack else 26),base=('near','At hand'),states=[
              ('room','Room','Simplified grain and a lighter frame.',lambda f=fun:f(1)),
              ('distant','Distant','Square sections. Original bearing planes.',lambda f=fun:f(2))],
            summary='One material. Chamfered edges, short-range occlusion and turned pins.')
