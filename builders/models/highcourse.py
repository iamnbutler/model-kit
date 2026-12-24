"""A raised doorstep that follows the standard three treads.
All dimensions lie on the 244 mm wall and 158 mm rise systems. Wall
and pier use the same freestone and bedding coordinates as the stair.
Omit buried faces. Keep a level, usable bearing under the pots."""
from stepsquare import stone,block,RISE,THICK,SPAN,HEIGHT,BASE,LIGHT,TOE,BED
from mesh import V,X,Y,Z,tint
import numpy as np
import random
LENGTH=.964
TOP=.484
WIDTH=1.958
NECK=1.918
FULL=RISE*5
# Dimensions at the outside edge of a reveal, not the joints in the bed.
def panel(m,p,x,w,b,h,l,rng,offset=.0,plain=False):
    # p is the lower left corner in the wall plane. Block the facings
    # on a half-module bond, except on the short ends of returns.
    n=np.cross(x,Y)
    pieces=[0.]
    if not plain and w>.48:
        first=.488-offset
        while first<w-.116:
            pieces.append(first)
            first+=.488
    pieces.append(w)
    for a,c in zip(pieces,pieces[1:]):
        warm=rng.uniform(.861,.993)
        colour=tint(LIGHT,warm)
        low=tint(BASE,warm*.901)
        if l==2:
            m.face([p+x*u+Y*v for u,v in [(a,b),(c,b),(c,h),(a,h)]],[low,low,colour,colour],n)
            continue
        u0=rng.uniform(-.831,2.113);v0=rng.uniform(-1.32,3.62)
        def facing(pts,tones):
            m.face([p+u*x+v*Y+r*n for u,v,r in pts],tones,n,uv=[V(u0+u,v0-v)*m.tile for u,v,_ in pts])
        if l or plain:
            facing([(a,b,.0),(c,b,.0),(c,h,.0),(a,h,.0)],[low,low,colour,colour])
        else:
            # The outer row is sunk 4 mm. Meet the flat side closures
            # on this plane, keeping the arris inside each module.
            e=.0058;d=-.004
            edge=[(a,b,d),(c,b,d),(c,h,d),(a,h,d)]
            r=[(a+e,b+e,0.),(c-e,b+e,0.),(c-e,h-e,0.),(a+e,h-e,0.)]
            for j in range(4):facing([edge[j-1],edge[j],r[j],r[j-1]],[TOE,TOE,colour,colour])
            facing(r,[low,low,colour,colour])

def stoneface(m,p,u,v,normal,col,l):
    uv=None if l==2 else [V(.373+i*sum(abs(u)),.146+j*sum(abs(v)))*m.tile for i,j in [(0,0),(1,0),(1,1),(0,1)]]
    m.face([p,p+u,p+u+v,p+v],col,normal,uv)
def plinth(l=0):
    m=stone(l)
    if l==2:
        m.box((0,FULL/2,-THICK/2),(SPAN,FULL,THICK),'947458',tones={'Y':'c8ad83'},skip='y')
        return m
    rng=random.Random(918)
    a=X*(-SPAN*.5);b=a+X*SPAN
    for i in range(5):
        panel(m,a,X,SPAN,i*RISE,(i+1)*RISE,l,rng,.244 if i%2 else .0)
    b0=.004 if not l else .0
    for end,s in [(a,-1),(b,1)]:
        stoneface(m,end-Z*b0,Y*FULL,-Z*(THICK-b0),X*s,BED,l)
    stoneface(m,a-Z*THICK,X*SPAN,Y*FULL,-Z,BASE,l)
    stoneface(m,a-Z*b0+Y*FULL,X*SPAN,-Z*(THICK-b0),Y,LIGHT,l)
    return m
def corner(l=0,beds=5):
    # A short square return could show either cheek or both. Recess
    # only the horizontal joints to keep the outer edges unbroken.
    m=stone(l)
    w=THICK
    if l==2:
        m.box((0,beds*RISE*.5,-w*.5),(w,beds*RISE,w),'947458',tones={'Y':'c8ad83'},skip='y')
        return m
    rng=random.Random(745)
    core=Z*(-.5*w)
    for j in range(beds):
        b=j*RISE;h=b+RISE
        q=rng.uniform(.891,1.)
        if not l:
            levels=[(b,.004,TOE),(b+.006,.0,tint(BASE,q)),(h-.006,.0,tint(LIGHT,q)),(h,.004,BASE)]
        else:levels=[(b,.0,tint(BASE,q*.876)),(h,.0,tint(LIGHT,q))]
        for x,n in [(X,Z),(-X,-Z),(Z,-X),(-Z,X)]:
            for (lo,a,c),(hi,b0,d)in zip(levels,levels[1:]):
                def pt(y,s,t):return core+Y*y+(n+t*x)*(.5*w-s)
                p=[pt(lo,a,-1.),pt(lo,a,1.),pt(hi,b0,1.),pt(hi,b0,-1.)]
                m.face(p,[c,c,d,d],n,uv=[V(t*w+.123,-y)*m.tile for t,y in [(0,lo),(1,lo),(1,hi),(0,hi)]])
    e=.004 if not l else .0
    stoneface(m,core+Y*(beds*RISE)-(X+Z)*(.5*w-e),X*(w-2.*e),Z*(w-2.*e),Y,LIGHT,l)
    return m
def upper(l=0):
    m=stone(l)
    # Two broad return courses on the plinth. Keep a full front
    # below the nosing so the upper flight can meet an open-backed
    # stair, a solid terrace, or a single high pavement.
    rng=random.Random(6127)
    w=WIDTH*.5
    if l==2:
        for b,h,d,dx in [(0.,4*RISE,LENGTH,WIDTH),(4*RISE,5*RISE,TOP,NECK)]:
            m.box((0,.5*(h+b),d*.5),(dx,h-b,d),'8e725b',tones={'Y':'c8ad83'},skip='yz')
        return m
    # The front is covered by most steps. A single planar face is
    # enough. The worn short ends remain visible along both returns.
    d=.004 if not l else .0
    stoneface(m,-X*(w-d)+Z*LENGTH,X*(WIDTH-2*d),Y*HEIGHT,Z,BASE,l)
    for s in (-1,1):
        k=Z*(-s)
        for j in range(3):
            p=X*s*w+Z*(LENGTH if s==1 else 0.)
            panel(m,p,k,LENGTH,j*RISE,(j+1)*RISE,l,rng,.244 if j==1 else .0)
        if d:stoneface(m,X*s*(w-d)+Y*HEIGHT,X*s*d,Z*LENGTH,-Y,TOE,l)
    for j,(depth,width,seams)in enumerate([(LENGTH,WIDTH,[-.267,.546]),(TOP,NECK,[-.554,.284])]):
        xs=[-width*.5,*([] if l else seams),width*.5]
        for i,(a,b)in enumerate(zip(xs,xs[1:])):
            block(m,a,b,(3+j)*RISE,(4+j)*RISE,depth,3+j,l,rng,i==0,i==len(xs)-2)
    return m
def make(add):
    for key,name,builder,tags,desc in [
        ('upper-landing','Two steps above a terrace',upper,'entrance steps landing stoop stair',
           'Add behind a three-step stoop or meet a high pavement. The front meets a terrace 474 mm up, the rear meets a floor at 790 mm. Ground pivot at the rear. The next three steps start 964 mm towards +Z.'),
        ('high-plinth','Five-course limestone plinth',plinth,'tall wall terrace foundation masonry',
           'Stretcher bond beneath a 2.928 m wall. The plinth is 790 mm high and 244 mm deep. Centre the pivot at ground level on the outer face, with the wall behind it.'),
        ('high-return','Five-course stone return',corner,'foundation corner plinth post pier',
           'A 244 mm square return under a corner pier. Ground pivot centred on the outer face. All four sides are finished. The top meets the five-course plinth at 790 mm.')]:
        add(key,name,'Architecture','limestone street town stone ashlar modular '+tags,desc,builder,(28,23),
            states=[('room','Room','Smaller stone maps and simplified joints.',lambda f=builder:f(1)),
               ('distant','Distant','Plain stone. Retains the height, width and landing surfaces.',lambda f=builder:f(2))],
            summary='One opaque material. Fine sediment, bedding, flints and shell traces share the limestone finish of the lower steps.')
