"""A narrow shop rack for the jars kept as samples rather than stock.
Heights are bearing planes. The wall datum and both feet coincide with
those of the room and far meshes. Empty and loaded forms stay separate."""
from pinework import *
from math import sqrt

SHELVES=(.166,.544,.927,1.314,1.713)
HALF=.157
INNER=.136
BACK=.015
FACE=.284
CAP=.031
HIGH=SHELVES[-1]-CAP
BAY=.148
BRIGHT='d3b497'
DARK='967568'
BROWN='b7977f'

def lip(m,level,idx):
    # The edge moulding is part of the bearing board. It runs along
    # the grain and projects less than the proud ends of the uprights.
    y=SHELVES[idx]
    cap=idx==4
    gauge=CAP if cap else .025
    w=.17 if cap else INNER
    z0=.0 if cap else BACK
    z1=.296 if cap else FACE-.002
    if level==2:
        m.box(V(0.,y-gauge*.5,(z0+z1)*.5),V(2*w,gauge,z1-z0),'704c37'if cap else '64402c',
              skip=''if cap else 'xXz')
        return
    if level==1:
        plank(m,V(0.,y-gauge*.5,(z0+z1)*.5),V(2*w,gauge,z1-z0),
              color=BRIGHT if cap else BROWN,skip=''if cap else 'xXz',phase=(.317*idx,.143*idx))
        return
    if cap:
        line=[(z0,-gauge,DARK),(z1-.011,-gauge,DARK),(z1-.009,-.026,BROWN),
              (z1-.009,-.018,DARK),(z1-.006,-.014,BROWN),(z1-.001,-.012,BRIGHT),
              (z1,-.009,'dfc7a3'),(z1,-.002,BROWN),(z1-.002,.0,BRIGHT),(z0,.0,BRIGHT)]
    else:
        line=[(z0,-gauge,DARK),(z1-.002,-gauge,DARK),
              (z1,-.022,BROWN),(z1,-.016,BROWN),(z1-.0017,-.0147,'745748'),
              (z1,-.013,'debf9c'),(z1,-.0022,'c9a084'),(z1-.0028,.0,BRIGHT),(z0,.0,'b69276')]
    pts=[[(x,y+h,z)for z,h,v in line]for x in (-w,w)]
    tex=m.tile/PITCH
    u=(.12+.236*idx)*tex
    v=(.07+.194*idx)*tex
    for i,(z,h,c0)in enumerate(line):
        j=(i+1)%len(line)
        if j==0 and not cap:continue
        z2,h2,c1=line[j]
        distance=np.hypot(h2-h,z2-z)*tex
        normal=V(0.,z-z2,h2-h)
        m.face([pts[0][i],pts[1][i],pts[1][j],pts[0][j]],[c0,c0,c1,c1],
               side=normal,uv=uvbox(u,v,2*w*tex,distance))
        v+=distance
    if cap:
        # A fan from the rear lower edge would cross the shallow groove.
        # Split the end grain at each break in the ogee instead.
        for k,s in enumerate((-1,1)):
            for i in range(1,len(line)-2):
                z,h,t=line[i];z2,h2,r=line[i+1]
                if h2==h:continue
                a=[(z0,h),(z,h),(z2,h2),(z0,h2)]
                m.face([V(s*w,y+dy,d)for d,dy in a],DARK,s*X,[(u+d*tex,v+dy*tex)for d,dy in a])

def scallop(m,l):
    top=SHELVES[0]-.025
    path=[(.0,.091),(.043,.088),(.081,.078),(.099,.064),(.102,.047),
          (.106,.039),(.117,.034),(INNER,.034)] if l==0 else [(.0,.091),(.083,.076),(.111,.04),(INNER,.04)]
    path=[(-x,y)for x,y in reversed(path[1:])]+path
    z=FACE-.008
    tex=m.tile/PITCH
    for i,((x,y),(u,v))in enumerate(zip(path,path[1:])):
        for d,n,c in [(z,Z,'ad8b73'),(z-.018,-Z,'9b7860')]:
            m.face([V(x,y,d),V(u,v,d),V(u,top,d),V(x,top,d)],c,n,
                [(tex*(a+.791),tex*(b+.125))for a,b in [(x,y),(u,v),(u,top),(x,top)]])
        m.face([V(x,y,z),V(u,v,z),V(u,v,z-.018),V(x,y,z-.018)],DARK,-Y,
               uvbox(tex*(x+.791),tex*(y+.125),tex*(u-x),tex*.018))

def showcase(level=0):
    if level==2:
        m=Mesh(rough=.692)
        m.box(V(0.,(HIGH+.141)*.5,BACK*.5),V(2*HALF,HIGH-.141,BACK),'4a3329',skip='Y')
        for side in (-1.,1.):
            m.box(V(side*(HALF+INNER)*.5,HIGH*.5,(BACK+FACE)*.5),
                  V(HALF-INNER,HIGH,FACE-BACK),'674631',skip='Y')
        m.box(V(0,.104,FACE-.017),V(2*INNER,.074,.018),'5c402f',skip='YxX')
        for j in range(5):lip(m,level,j)
        return m
    m=stock(aged(),level==1,.704)
    m.ao=.177 if level else .161
    n=1 if level else 3
    w=2.*HALF/n
    for j in range(n):
        h=HIGH-.141
        plank(m,V((j-(n-1)*.5)*w,HIGH-h*.5,BACK*.5),V(w,h,BACK),axis=1,color='87695b'if j%2 else '8e7160',
            phase=(.307*j,.173*j),radius=.0 if level else .00155,skip='X'+('Y'if j else '')+('y'if j!=n-1 else ''))
    for s in (-1.,1.):
        x=s*(HALF+INNER)*.5
        plank(m,V(x,HIGH*.5,(FACE+BACK)*.5),V(HALF-INNER,HIGH,FACE-BACK),axis=1,
            color='b18c71',phase=(.593*s,.241*s),skip='X',radius=.0 if level else .00225)
        if not level:
            # Dark end grain on the exposed pins, one at each joint.
            for i,h in enumerate(SHELVES[:-1]):
                p=V(x,h-.0125,FACE)
                m.cylinder(p,p+.0013*Z,(.00448,.00414),'775343',6,caps=(False,True),smooth=False)
    for j in range(5):lip(m,level,j)
    scallop(m,level)
    return m

def make(add):
    add('sample-shelves','Narrow sample shelves','Furniture','oak wood sample shelf cupboard rack shop pottery library market display shelves',
          'An open rack for the strip of wall beside a door. A cut apron ties the front feet together. The back centre at floor height is the pivot. Shelves at 166, 544, 927, 1314 and 1713 mm.',
          showcase,(24,12),states=[
            ('room','Room','Square edges and a simplified apron on the same feet.',lambda:showcase(1)),
            ('distant','Distant','Five bearing surfaces, two ends, a back and a rail in flat colours.',lambda:showcase(2))],
          summary='One material. The opening is 272 mm wide. Place jars on the centreline at Z 148 mm.')
