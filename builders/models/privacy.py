"""A three drop changing screen. Right wing folds to the front and the
left behind. Centre rail is fixed. Both sides can be recoloured in the
same atlas and all rigid poses share one draw. No transparency.
"""
from meadowart import *
from build import part
WIDTH=.594
GAP=.0058
STEP=WIDTH+GAP
D=.032
STILE=.044
L=WIDTH/2.-STILE
BOTTOM=.111
BELT=BOTTOM+.069
TOP=1.594
KNEE=1.642
SHAFT=.0226
ANGLE=[36.,43.]
BANDS=(.234,1.397)
PERIOD=7.18
PAT=V(27.,9.)
NUT='8f6952'
HONEY='e8c08a'
DARK='694636'
SHOULDER='ba9160'
ANTIQUE='c79146'
TARNISH='89582e'

def pivot(which):
    return V(STEP*.5*which,0,SHAFT*which)
def peg(m,n,surface,axis,radius=.004,depth=.0018,paint=ANTIQUE):
    d=surface+axis*depth
    j=len(m.faces)
    m.cylinder(surface,d,radius,paint,n,caps=(False,True))
    for f in m.faces[j:]:f[2][:]=PAT
def timber(m,x,y,w,h,d,c,phase,*,edge=.0021,vertical=False,z=0.,ends=True):
    # Construct the section with its axis initially along Y. Clockwise
    # around the wood, so even the return chamfers have continuous grain.
    pts=rect(w,d,edge)
    R=np.eye(3) if vertical else rot(-90,Z)
    center=V(x,y,z)
    foot=np.array([center+R@V(a,-h*.5,b) for a,b in pts])
    head=foot+np.outer(np.ones(len(foot)),R@Y*h)
    t=54.+phase%17
    for i,p in enumerate(foot):
        k=(i+1)%len(foot)
        face=[p,foot[k],head[k],head[i]]
        u=min(153.,t+norm2(foot[k]-p)*511.)
        if i and u>=152.:t=54.;u=t+norm2(foot[k]-p)*511.
        low=4+phase%17
        high=min(818.,low+h*479)
        m.face(face,tint(c,.826 if edge and i%2 else 1.),(p+head[k])*.5-center,uv=uvbox(t,low,u-t,high-low))
        t=u
    if ends:
        for points,q in [(foot,-1),(head,1)]:
            if ends=="top" and q<0:continue
            uv=62.+np.asarray(pts)*483.+V(19.,11.+phase%680)
            m.face(points,tint(c,.946),side=q*R[:,1],uv=uv)
def norm2(a):return float(np.linalg.norm(a))
def crest(m,index,level):
    # Low shallow arch along the grain, taken down to a flat shoulder.
    n=[10,6,4][level]
    h=.068 if index==0 else .046
    xs=np.linspace(-L,L,n+1)
    def crown(x):
        s=x/L
        return KNEE+h*(1.-s*s)**1.63 if abs(s)<1. else KNEE
    # The centre rises twenty-two millimetres above the side wings.
    if level==2:
        # The far arch is convex. Fill it as a fan from the foot at
        # one side, retaining the top silhouette and bevel underside.
        front=[V(-L,TOP,D*.5),V(L,TOP,D*.5),*[V(x,crown(x),D*.5) for x in xs[::-1]]]
        for sign,color in [(1,SHOULDER),(-1,NUT)]:
            bar=np.asarray(front)*V(1,1,sign)
            grid=V(55.,120.+index*104)+np.c_[(bar[:,1]-TOP)*695.,(bar[:,0]+L)*677.]
            m.face(bar,color,sign*Z,uv=grid)
    for i,(x,t) in enumerate(zip(xs,xs[1:])):
        y=crown(x);v=crown(t)
        a=V(x,TOP,D/2);b=V(t,TOP,D/2);c=V(t,v,D/2);d=V(x,y,D/2)
        q=np.array([a,b,c,d])
        uv=V(55.,120.+index*104)+np.c_[(q[:,1]-TOP)*695.,(q[:,0]+L)*677.]
        for sign,color in [(1,SHOULDER),(-1,NUT)]:
            if level==2:continue
            if level:
                m.face(q*V(1,1,sign),color,sign*Z,uv=uv)
                continue
            # Inlay is flush with the walnut, including the rear return.
            breaks=[(a,b),(d-.0147*Y,c-.0147*Y),(d-.0094*Y,c-.0094*Y),(d,c)]
            for j,((a1,b1),(a2,b2)) in enumerate(zip(breaks,breaks[1:])):
                bar=np.array([a1,b1,b2,a2])*V(1,1,sign)
                grid=V(55.,120.+index*104)+np.c_[(bar[:,1]-TOP)*695.,(bar[:,0]+L)*677.]
                m.face(bar,'c08b42' if j==1 else color,sign*Z,uv=[PAT]*4 if j==1 else grid)
        m.face([d,c,c-D*Z,d-D*Z],HONEY,Y,
            uv=uvbox(91.,(x+L)*491+198.,14.,(t-x)*491))
    # The lower face of the arched lintel remains visible from a low
    # camera, between the printed cloth and the edges of the moulding.
    m.plane(Y*TOP,2*L,D,NUT,-Y,X,uv=uvbox(68.,623.,62.,11.))
    if level:return
    # Inlaid bronze medallion above the glazing line.
    peg(m,12,V(0,TOP+.037,D/2),Z,.0195,.00152,TARNISH)
    peg(m,10,V(0,TOP+.037,D/2+.00152),Z,.0146,.00085,'e3b569')

def hinge(m,anchor,toward,room,center):
    sign=np.sign(anchor[2])
    v=sign*Z
    a=V(anchor[0],0.,sign*D*.5)
    for y in BANDS:
        mid=anchor+y*Y
        start=a+Y*y
        # Separate leaves on opposite sides of a shared brass bearing.
        # Two capping knuckles remain on the central frame. The pin is
        # inside and does not consume any triangles.
        limits=[(-.045,-.0223),(.0223,.045)] if center else [(-.0218,.0218)]
        for lo,hi in limits:
            j=len(m.faces)
            m.cylinder(mid+Y*lo,mid+Y*hi,.0047,'c8934f',5 if room else 7,smooth=True,caps=(lo<-.04,hi>.04))
            m.box(start+.0045*X*toward+.00365*v+Y*(lo+hi)/2,(.0062,hi-lo-.003,.0055),TARNISH,skip='Zz')
            for f in m.faces[j:]:f[2][:]=PAT
        if room:continue
        # Hammered hinge plates beneath each saddle and two rivets.
        j=len(m.faces)
        m.box(start+X*toward*.019+v*.00094,(.029,.085,.00188),TARNISH,skip='z' if sign==1 else 'Z')
        for f in m.faces[j:]:f[2][:]=PAT
        for h in (-.0285,.0285):
            peg(m,5,start+X*toward*.0192+v*.00188+Y*h,v,.00314,.0011,'e7be7a')

def cloth(m,index,level):
    p=V(0,(BOTTOM+.069+TOP)/2,0)
    x=LEFT+CELL*(index+1)
    h=TOP-BELT
    for s in [1,-1]:
        uv=uvbox(x+2,2,CELL-4,H-4) if s>0 else uvbox(5,39,33,761)
        m.plane(p+s*.0033*Z,2.*L,h,'ffffff' if s==1 else 'ccad8a',s*Z,X*s,uv)
    if level:return
    # A narrow rebate picked out with beeswax and thin oiled oak beads.
    for s in [-1,1]:
        for x in (-1,1):
            timber(m,x*(L-.0055),p[1],.011,h,.011,'d5a96e',83.+49*x,
                vertical=True,z=s*.0088,ends=False,edge=0)
        for y in (BELT+.00545,TOP-.00545):
            timber(m,0,y,.0109,2*L-.022,.011,'c7a068',83.+49*s,z=s*.0088,ends=False,edge=0)
def panel(index,level):
    m=Mesh()
    polish=[.00214,.00158,0.][level]
    height=KNEE+.0084
    for s in [-1,1]:
        x=s*(WIDTH-STILE)*.5
        timber(m,x,height*.5,STILE,height,D,NUT,180.+81*s+index*52,edge=polish,vertical=True,ends="top" if level==2 else True)
        if level==0:
            # Raise a finial out of each end grain. Brass pins tie the
            # rails into the uprights a finger's width from the shoulder.
            m.lathe(V(x,height,0),[(.011,0,DARK),(.013,.005,SHOULDER),(.009,.009,HONEY),(.004,.011,NUT)],8,
                    NUT,axis=Y,caps=(False,True),smooth=True)
            for y in (BOTTOM+.0345,TOP+.023):
                peg(m,6,V(x,y,D*.5),Z,.0046,.00164,'daaf69')
    timber(m,0.,(BOTTOM+BELT)*.5,BELT-BOTTOM,2*L,D,NUT,167.+37*index,edge=polish,ends=False)
    crest(m,index,level)
    cloth(m,index,level)
    if level!=2:
        for j in ([index] if index else [-1,1]):
            hinge(m,pivot(j)-STEP*index*X,j if index else -j,level,index==0)
    return m
def angles(index):
    return ANGLE[0 if index<0 else 1]
def times(index):
    # Fold one side and catch the second wing as the first approaches
    # the stops. On the way back the overlap is reversed.
    low,span=(.21,1.477) if index==-1 else (1.592,1.347)
    rest=angles(index)-180.
    out=[[0.,0,0,0],*[[low+t*span,rest*(t**3)*(10.-15*t+6*t*t),0,0] for t in np.linspace(0,1,23)]]
    return out+[[PERIOD-t,a,0,0] for t,a,_,__ in out[::-1]]
def privacy(level=0,pose='stand'):
    atlas,orm=panels(level)
    m=Alloy(atlas,orm,rough=.584,ao=[.024,.018,0][level])
    m.put(panel(0,level))
    for i in (-1,1):
        a=pivot(i)
        turn=180. if pose=='folded' else (0. if pose=='flat' else angles(i))
        r=rot(-turn)
        if pose=='fold':m.joint(len(m.faces),'Left wing' if i<0 else 'Right wing',a,times(i))
        m.put(panel(i,level),a+r@(STEP*i*X-a),r)
    factor=V(*atlas.image().size)/V(LEFT+W,H)
    for f in m.faces:f[2][:]*=factor
    return m

def make(add):
    add('meadow-screen','Water meadow folding screen','Furniture',
        'screen divider partition privacy changing oak linen brass folding hinge animation nature water marsh bird swallow iris flowers',
        'Three painted drops on an oak clothes screen. The centre leaf stands on the origin with the painting towards +Z. Clearance under the rail is 111 mm.',
        privacy,(9,5),base=('standing','Standing'),states=[
            ('fold','Folding','Two hinge axes. The left leaf closes behind the centre, the right across the printed face.',lambda:privacy(0,'fold')),
            ('folded','Packed','Three leaves together, resting on the same floor.',lambda:privacy(0,'folded')),
            ('flat','Extended','Both wings straight. Support the full width against a wall.',lambda:privacy(0,'flat')),
            ('room','Room','No applied beads and a smaller print. Same standing shape.',lambda:privacy(1)),
            ('distant','Distant','A plain frame, simplified crest and a small colour print.',lambda:privacy(2))],
        summary='An original print of evening swallows over flag irises and reeds. Plain lining on the reverse. All three wings share a material, with one draw in every static pose.')
