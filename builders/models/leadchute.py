"""A little spill chute over a continuous eaves gutter.

Drop the rear low point against the tile edge. The underside can rest
on the front lip of the iron, 136 mm forward and 40.8 mm lower. The
last section turns down to send a thin flow into a rain barrel. The
profile is closed around the hem with no faces across the valley.
"""
from mesh import Mesh,V,O,X,Y,Z,tint,unit
from math import pi,tau,sin,cos,tan,atan,radians
import numpy as np

NAME='lb-rain-chute'
DIP=.3
RIM=.136
BACK=RIM*DIP
KNEE=.179
RADIUS=.076
ANGLE=radians(76.)
BEGIN=atan(DIP)
EXIT=.0226
SHELL=.00264
TIP=.021
def point(z):
    return V(.0,-z*DIP,z)
def bend(angle):
    return point(KNEE)+RADIUS*V(.0,cos(angle)-cos(BEGIN),sin(angle)-sin(BEGIN))
def tangent(angle=ANGLE):return V(.0,-sin(angle),cos(angle))
def up(angle=ANGLE):return V(.0,cos(angle),sin(angle))
def outlet():return bend(ANGLE)+EXIT*tangent()
def waterline():return outlet()+up()*SHELL

def trajectory(l=0):
    # Keep the four bearing heights, inlet and outlet through all
    # reductions. Straight spans need just a start and end.
    yield O,.086,.0
    if not l:yield point(.032),.082,.0
    if l<2:yield point(RIM),.058,.0
    yield point(KNEE),.048,BEGIN
    for a in np.linspace(BEGIN,ANGLE,[5,3,2][l])[1:]:
        u=(a-BEGIN)/(ANGLE-BEGIN)
        yield bend(a),.048*(1.-u)+TIP*u,a
    if not l:yield bend(ANGLE)+tangent()*(EXIT-.0051),TIP-.001,ANGLE
    yield outlet(),TIP,ANGLE

def ribbon(l=0):
    # Pairs of underside and inside samples along the blank.
    if l==0:
        half=[(.19,.0,.19,SHELL),
            (.56,.0019,.53,.00437),
            (.828,.00642,.796,.00862),
            (.937,.01381,.895,.01473),
            (.962,.02122,.928,.02338),
            (1.025,.02393,1.016,.02641),
            (1.086,.02287,1.117,.02492)]
    elif l==1:
        half=[(.29,.0,.29,SHELL),(.823,.00614,.762,.00814),
              (.938,.02235,.886,.02496),(1.077,.02393,1.087,.02622)]
    else:
        half=[(.421,.0,.421,SHELL),(.998,.02268,.91,.02461)]
    return [(-x,y,-s,t) for x,y,s,t in reversed(half)]+half
def edges(l):
    half=['5c665e','535d58','495051','4d6664','47706b','877f65','a2a68b']
    inner=['817262','69776c','626e6a','5d7670','587d76','709388','b5a168']
    indices=[[0,1,2,3,4,5,6],[0,2,4,6],[0,5]][l]
    return [([outer[k]for k in reversed(indices)]+[outer[k]for k in indices]) for outer in (half,inner)]
def section(step,level):
    o,w,a=step
    v=up(a)
    low=[];high=[]
    for x,y,u,t in ribbon(level):
        low.append(o+x*w*X+y*v)
        high.append(o+u*w*X+t*v)
    return np.stack([low,high])
def chute(level=0):
    form=Mesh(rough=.498,metal=.413)
    bands=list(trajectory(level))
    edge=edges(level)
    def tex(i,t,row):
        j=min(i,len(edge[0])-i-1)
        base=edge[t][i]
        f=(1.+.051*cos(3.1*t+4.331*row+i*.738))
        if row==0:f*=.701
        if row==len(bands)-1:f*=1.21
        if not level and j==0 and row in (2,4):base='968560'
        return tint(base,f)
    for j,w in enumerate(bands):
        q=section(w,level)
        n=q.shape[1]
        ca=np.array([[tex(i,k,j)for i in range(n)]for k in (0,1)])
        # The blank edges at each end close independently.
        if j in (0,len(bands)-1):
            for i in range(n-1):
                p=[q[0,i],q[0,i+1],q[1,i+1],q[1,i]]
                form.face(p,['998664','73674e','728781','576960'],
                          (Z*-1. if j==0 else tangent()))
        if j:
            for h in (0,1):
                for i in range(n-1):
                    p=[old[h,i],old[h,i+1],q[h,i+1],q[h,i]]
                    colors=[last[h,i],last[h,i+1],ca[h,i+1],ca[h,i]]
                    if h:p.reverse();colors.reverse()
                    form.face(p,colors,smooth=(h,i))
            for i in (0,n-1):
                coords=[old[0,i],old[1,i],q[1,i],q[0,i]]
                if i==0:coords.reverse()
                form.face(coords,['93836a','b88f5b','9d844e','806c54'])
        old=q;last=ca
    return form
def make(add):
    add('rain-chute','Folded rain chute','Hardware',
        'eaves gutter zinc spout catcher diverter roof rainwater weather collector garden metal',
        'An open folded chute for collecting runoff at a tiled eave. The rear low point is the pivot. Set it 40.8 mm above and 136 mm behind a gutter lip. The mouth turns down towards +Z.',
        chute,(36.,29.),summary='Rolled hems around a clear channel. A pitched bed and a swept, narrowing return carry water past a gutter without cutting into it.',
        states=[('room','Room','Narrowed return and folded edge.',lambda:chute(1)),
              ('distant','Distance','Simple straight lip on a four-station channel.',lambda:chute(2))])
