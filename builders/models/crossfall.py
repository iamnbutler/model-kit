"""A lane on a hill. Fit the rain channels and lay
stone flags between them. Treads drain into two shallow gutters. The traversable
width and the street elevations are independent of rendering detail.

The top line is at the origin. Walking uphill follows +Z.
Add another run at (0, −1.264, −2.928). The open back and underside
are for embedding in the terrain between two retaining walls.
"""
from freestone import stone
from mesh import V,Y,X,Z,rgb,tint
from stepsquare import RISE
import random
import numpy as np
COUNT=8
SPAN=.976
TREAD=.366
RUN=TREAD*COUNT
FALL=COUNT*RISE
SLOPE=RISE/TREAD
WALK=.798
LIP=.013
BEVEL=.010
JOINT=.0041
# Transverse profile, mirrored about the centre. Stone heights above
# the average gradient. The central low line is open at both ends.
PIPE=[(.798,.041,'a68b62'),(.808,.059,'c2aa87'),(.827,.06,'e2c59e'),
      (.839,.051,'b19670'),(.853,.009,'897363'),(.867,-.009,'675749'),
      (.881,-.016,'67553f'),(.909,-.016,'69583f'),(.923,-.009,'73644d'),
      (.937,.015,'8b7461'),(.952,.053,'bd9b75'),(.961,.06,'d5b991'),(.976,.06,'e5c89b')]
def gutter(l):
    return [PIPE[i]for i in [list(range(len(PIPE))),[0,2,5,7,10,12],[0,7,12]][l]]
def line(m,p,normal,c,u,v,o=.0):
    uv=[V(q@u+o,q@v-.273)*getattr(m,'tile',1.)for q in p]
    m.face(p,c,normal,uv=uv)
def drain(m,l,side):
    k=side*X
    path=gutter(l)
    # Adjacent channels share the section stations even when their
    # subdivisions differ. A long straight edge only needs two points.
    counts=[[8,4,4,4,2,1,1,1,1,2,2,4,4],[8,3,1,1,2,2],[8,1,1]][l]
    for j,(a,b)in enumerate(zip(path,path[1:])):
        x,y,c=a;u,v,d=b
        across=k*(u-x)+Y*(v-y)
        norm=Y*(u-x)-k*(v-y)
        basis=across/np.linalg.norm(across)
        forward=-Z-SLOPE*Y
        along=forward/np.linalg.norm(forward)
        def pt(s,t):return t[0]*k+t[1]*Y+forward*s
        na,nb=counts[j:j+2]
        left=np.linspace(.0,RUN,na+1)
        right=np.linspace(.0,RUN,nb+1)
        ia=ib=0
        while ia<na or ib<nb:
            p=pt(left[ia],a);q=pt(right[ib],b)
            s=.922+.057*((ia+ib+side)%3)*.5
            if ib==nb or (ia<na and left[ia+1]-right[ib]<right[ib+1]-left[ia]):
                ia+=1;r=pt(left[ia],a);h=c
            else:ib+=1;r=pt(right[ib],b);h=d
            line(m,[p,q,r],norm,[tint(f,s)for f in (c,d,h)],along,basis,.193*j)
def cheeks(m,l,side):
    k=side*X
    x0=gutter(l)[0][1]
    def q(s,y):return WALK*k-Z*s+Y*y
    for i in range(COUNT):
        u=i*TREAD;v=(i+1)*TREAD
        y=-i*RISE;h=y-RISE
        h0=BEVEL if i and l<2 else .0
        bev=BEVEL if i<COUNT-1 and l<2 else .0
        inset=LIP if bev else .0
        top=q(u,y+x0);end=q(v,h+x0)
        low=q(u,h);edge=q(v-inset,h)
        corner=q(v,h-bev)
        a=q(u,y-h0)
        def face(p,c):line(m,p,-k,c,Z,-Y,.461*i)
        face([a,low,edge],['876f59','5a493b','886f54'])
        face([top,a,edge],['b99872','896e54','93785c'])
        face([top,edge,end],['b89c79','8f775d','b89a72'])
        if bev:face([edge,corner,end],['83694e','907758','b19472'])
def jointlines(l):
    cutter=random.Random(896)
    seams=[[-.291+cutter.uniform(-.117,.112),.247+cutter.uniform(-.08,.075)]if not l else []for i in range(COUNT)]
    # A symmetrical terminal lets the end stone fit either grade.
    if not l:seams[0]=[s*.278-.5*JOINT for s in (-1.,1.)]
    seams[-1]=seams[0][:]
    return seams
def run(m,l):
    # Slightly offset joints. The planar part behind each arris always
    # stays at the nominal elevation. A pair of borders catches light.
    # Stagger the joints but share the union of both edge sets
    # where the nosing meets the next vertical riser.
    seams=jointlines(l)
    def cuts(i):
        if i<0 or i>=COUNT:return []
        return [x+d for x in seams[i]for d in (.0,JOINT)]
    rng=random.Random(179)
    for i in range(COUNT):
        u=i*TREAD;v=(i+1)*TREAD
        b=-(i+1)*RISE;y=b+RISE
        h0=BEVEL if i and l<2 else .0
        edge=i<COUNT-1 and l<2
        s=LIP if edge else .0
        xs=[-WALK,*seams[i],WALK]
        for j,(x,r)in enumerate(zip(xs,xs[1:])):
            shade=rng.uniform(.868,.997)
            base=tint('a58e71',shade);tan=tint('e3cba5',shade)
            bright=tint('ffe4bb',shade)
            off=.771*i+.23*j
            # The principal joint is represented by a strip of
            # darker pointing. Neither foot can sink at the seam.
            ranges=[(x,r,False)]if j==0 else [(x,x+JOINT,True),(x+JOINT,r,False)]
            for a,c,seam in ranges:
                e=.66 if seam else 1.
                def band(d,z):return [V(t,z,-d)for t in (a,c)]
                def skin(p,q,n,col,d):
                    line(m,p+q[::-1],n,[tint(f,e)for f in col],X,d,off)
                A=band(u,y-h0);B=band(u,b);C=band(v-s,b)
                def splitstrip(top,bottom,marks,n,col,low,d):
                    if not marks:
                        skin(top,bottom,n,[col,col,low,low],d);return
                    line(m,[top[0],*bottom],n,[tint(c0,e)for c0 in (col,low,low)],X,d,off)
                    chain=[top[0],*[V(t,top[0][1],top[0][2]) for t in sorted(marks)],top[-1]]
                    for r0,t0 in zip(chain,chain[1:]):
                        line(m,[r0,t0,bottom[-1]],n,[tint(c0,e)for c0 in (col,col,low)],X,d,off)
                previous=[x0 for x0 in cuts(i-1)if a<x0<c]
                splitstrip(A,B,previous,-Z,base,'66513c',-Y)
                skin(B,C,Y,[base,base,tan,tan],-Z)
                if edge:
                    D=band(v,b-BEVEL)
                    following=[x0 for x0 in cuts(i+1)if a<x0<c]
                    splitstrip(D,C,following,Y-Z,base,bright,-.79*Z-.61*Y)
def steps(l=0):
    m=stone(l)
    run(m,l)
    for s in [-1.,1.]:cheeks(m,l,s);drain(m,l,s)
    return m
def make(add):
    add('lane-flight','Eight steps with rain channels','Architecture',
        'stone stair street stairs hillside stepped path alley lane drain run limestone gutter flume pavement footway',
        'Walk down towards −Z. Top pivot at the centre of the street. Each run drops 1.264 m over 2.928 m. Continue from the lower end. Width 1.952 m including the drains. Set into a slope against retaining walls.',
        steps,(151,26),states=[
          ('room','Street','One flag per tread, with the same worn nosing and a simpler rill.',lambda:steps(1)),
          ('distant','Distant','Straight treads and open V channels.',lambda:steps(2))],
        summary='An open terrain surface in a single draw. The inner 1.596 m stays level on every tread. Repeat without rotating.')
