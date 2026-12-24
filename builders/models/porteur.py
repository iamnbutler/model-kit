"""The bicycle has a stationary rack fixed to the head, a low front
mudguard, oil lamp, upright bars, rod levers and a full chain case.
The spindle, not the pedal tread, turns with the cranks.
"""
from spokes import *
from smallpress import rim,band,cover
from revolving import accessor
C=V(0.,285.,-105.)
SEAT=V(0.,775.,-264.)
HL=V(0.,574.,424.)
HU=V(0.,814.,352.)
HT=unit(HU-HL)
AX=V(0.,933.,316.3)
RE=REAR*1000
FR=FRONT*1000
DECK=644.
PLATFORM=V(0.,DECK,682.)
STD=unit(SEAT-C)
SIDE=V(145.,0.,0.)+rot(36.,X)@V(0.,168.,0.)
GRIP=V(248.,1025.,225.)
SIT=V(0.,924.,-313.)
def bend(m,path,r,c,n=6,caps=False,mat=0,ref=None):
    i=len(m.faces)
    m.pipe(np.array(path)*.001,np.array(r)*.001,c,n,caps=caps,ref=ref)
    if mat:kind(m,i,mat)
def frame(m,l):
    n=[8,5,4][l]
    t=unit(HU-SEAT)
    # Joint stock. All straight beams penetrate the receiving tube
    # by one radius, with no internal end caps.
    rod(m,HL-HT*6,HU+HT*14,20.,PLUM,n,(False,True))
    rod(m,SEAT,HU,15.2,OX,n)
    rod(m,C,HL+HT*9.,17.4,OX,n)
    rod(m,C,SEAT+STD*31,15.8,OX,n,(False,True))
    rod(m,C-X*49,C+X*49,24.,PLUM,n,True)
    rod(m,SEAT+STD*28,SEAT+STD*133,12.4,NICKEL,n,mat=1)
    if l<2:
        for q,d,r,length in [(HU,HT,22.2,16),(HL,HT,22.2,16),(SEAT+STD*19,STD,17.4,23)]:
            rod(m,q-d*length*.5,q+d*length*.5,r,BRASS,n,True,1)
        if l==0:
            for q,v,r in [(SEAT,t,15.2),(HU,-t,15.2),(C,STD,15.8),(HL,-unit(HL-C),17.4)]:
                a=q+v*49.
                rod(m,a-v*11,a+v*11,r+1.12,PLUM,n,(True,False))
                rod(m,a+v*10.8,a+v*14,r+.91,BROAD,n,True,1)
            rod(m,SEAT-X*26+STD*21-Z*14,SEAT+X*26+STD*21-Z*14,5.8,NICKEL,6,True,1)
        rod(m,HL-HT*22,HL-HT*8,16.,NICKEL,7,mat=1)
    # Stay profiles leave the whole turning circle of the wire wheel
    # clear, with a short return above the mudguard.
    for s in (-1.,1.):
        a=RE+X*s*55.
        rod(m,a,C+X*s*39.,(8.7,11.1),PLUM,n-1)
        b=mix(RE,SEAT,.75)+X*s*36.
        if l<2:
            bend(m,[a,b,SEAT+X*s*9.],(8.5,7.,7.7),OX,n-1)
        else:rod(m,a,b,8.,OX,3)
        q=FR+X*43*s
        k=HL-HT*17.+X*s*37.
        if not l:
            bend(m,[q,q+Y*39.-Z*22.,q+Y*82.-Z*39.,k-HT*24.,k,HL-HT*14.],[7.,7.8,9.,13.,14.,16.],OX,n-2)
        elif l==1:
            bend(m,[q,q+Y*78.-Z*39.,k,HL-HT*14.],(7.,9.,13.,16.),OX,5)
        else:
            rod(m,q,k,(8.,14.),OX,4)
        if l<2:
            for e,u,w in [(RE,46.,64.),(FR,34.5,53.)]:
                rod(m,e+X*s*u,e+X*s*(w-1),15.3,PLUM,7,True)
                rod(m,e+X*s*(w-1),e+X*s*(w+8),10.5,NICKEL,6,True,1)
                if not l:rod(m,e+X*s*(w+6),e+X*s*(w+12),5.3,'8a8178',7,True,1)
    if l==2:
        rod(m,FR-X*46,FR+X*46,9.,NICKEL,3)
        rod(m,RE-X*57,RE+X*57,9.,NICKEL,3)
        rod(m,HL-HT*18-X*44,HL-HT*18+X*44,14.,PLUM,4,True)
        rod(m,SEAT,b-X*36,9.,OX,4)
        rod(m,b,b-X*72,8.,OX,4)
def guard(m,l,wheel,r,angles,steps,side):
    # An arched section rolled over the tyre. A dark separate return
    # on the underside keeps a thin silhouette even in the street mesh.
    grid=[]
    c=['522433',PLUM,'b54b44',OX,PLUM,'4e242c']
    profile=[(-29.,-8.),(-27.,3.),(-14.,8.),(14.,8.),(27.,3.),(29.,-8.)]
    if l:
        profile=[(-29.,-5.),(0.,8.),(29.,-5.)];c=['522433',RED,PLUM]
    for a in np.linspace(*angles,steps+1):
        normal=rot(a,X)@Y
        grid.append(np.array([wheel+x*X+(r+d)*normal for x,d in profile])*.001)
    group=object()
    for i,(old,new) in enumerate(zip(grid,grid[1:])):
        for j in range(len(profile)-1):
            u,v=j,j+1
            m.face([old[u],new[u],new[v],old[v]],[c[u],c[u],c[v],c[v]],smooth=group)
        m.face([old[-1],new[-1],new[0],old[0]],'442836')
    m.face(grid[0],PLUM,-rot(angles[0],X)@Z)
    m.face(grid[-1],PLUM,rot(angles[1],X)@Z)
    if l<2:
        for s in (-1.,1.):
            for a in (side if l==0 else side[:1]):
                target=wheel+s*28.1*X+rot(a,X)@(r*Y)
                b=wheel+s*X*(55. if r>300 else 44.)
                rod(m,b,target,2.91,NICKEL,4,mat=1)
    return grid
def fenders(m,l):
    if l==2:return
    guard(m,l,RE,351.,(-112.,67.),[19,12][l],[-92.,-47.])
    guard(m,l,FR,267.,(-116.,44.),[15,10][l],[-92.,32.])
    a=RE-Z*352.
    rod(m,a-Z*2.,a-Z*16.,(24.,18.),DARK,9,True,2)
    rod(m,a-Z*16.,a-Z*22.,(16.8,13.2),'f63221',9,True)
def saddle(m,l):
    i=len(m.faces)
    # Each row runs across the saddle. Cut away at the thighs, with
    # a shallow depression, rounded tail and a dipped narrow nose.
    rows=[(-124,48,-2),(-110,78,3),(-80,94,4),(-27,87,1),(18,58,-3),(66,27,-6),(126,24,-7),(138,13,-13)]
    if l:rows=[rows[i] for i in [0,2,4,5,7]]
    top=[];low=[]
    for z,w,y in rows:
        factors=[-1.,-.66,0.,.66,1.] if not l else [-1.,0.,1.]
        top.append(np.array([SIT+X*q*w+Y*(y-abs(q)**4*10)+Z*z for q in factors])*.001)
        low.append(np.array([SIT+X*q*(w-2)+Y*(y-28)+Z*z for q in [-1.,1.]])*.001)
    for k in range(1,len(rows)):
        a,b=top[k-1],top[k]
        u,v=low[k-1],low[k]
        for j in range(1,len(a)):
            m.face([a[j-1],b[j-1],b[j],a[j]],HIDE,Y,smooth='saddle')
        for s,z in [(-1.,0),(1.,-1)]:
            m.face([a[z],b[z],v[z],u[z]],['a9542d','9c4c26',CORDOVAN,CORDOVAN],X*s)
        m.face([u[0],u[1],v[1],v[0]],CORDOVAN,-Y)
    for k,s in [(0,-1),(-1,1)]:
        a,b=top[k],low[k]
        for j in range(1,len(a)):m.face([b[0],a[j-1],a[j]],HIDE,s*Z)
        m.face([a[-1],b[1],b[0]],HIDE,s*Z)
    kind(m,i,3)
    if l==2:return
    for s in (-1.,1.):
        q=SEAT+STD*114.
        bend(m,[SIT+V(s*52.,-22.,-82.),SIT+V(s*52.,-65.,-82.),q+X*s*9.,SIT+V(s*15.,-29.,87.)],5.8,WIRE,5,mat=1)
        if not l:
            p=SIT+V(s*52.,-26.,-82.)
            for k in range(3):
                a=p-Y*(11.3*k)
                rod(m,a,a-7.5*Y,(14.,17.),'867261',8,True,1)
            for k in (1,2,3):
                a=top[k][0 if s<0 else -1] *1000 -Y*7
                rod(m,a-X*s*4.,a+X*s*2.1,(4.76,3.46),BROAD,6,(False,True),1)
def bars(m,l):
    n=[7,5,4][l]
    rod(m,HU,AX,13.1,NICKEL,n,mat=1)
    B=V(0.,971.,387.)
    bend(m,[AX-HT*17.,AX,B],[14.,14.,14.],NICKEL,n,mat=1,ref=X)
    rod(m,B-X*26,B+X*26,17.,PLUM,n,True)
    for s in (-1.,1.):
        a=GRIP*V(s,1.,1.)
        u=unit(V(s*.067,0.,-1.))
        w=a-u*58.
        if l==2:line=[B,V(186*s,1006,392),w]
        else:line=[B+X*18*s,V(124*s,971.,387.),V(198*s,1007.,376.),V(236*s,1025.,329.),w]
        bend(m,line,11.,NICKEL,n,mat=1,ref=Y)
        rod(m,w-u*3,a+u*58,16.,HIDE,n,True,3)
        if l<2:
            rod(m,w-u*6,w+u*4,17.6,BRASS,n,True,1)
            rod(m,a+u*54,a+u*62,17.6,BRASS,n,True,1)
            h=V(226*s,1019.,339.)
            bend(m,[h,h-36*Y,u*149.+h-45*Y],5.,BAND,5,(False,True),1)
            if not l:
                rod(m,h-X*13.*s,h+X*s*20.,7.9,BRASS,6,True,1)
                # Close to the back side of each swept bar.
                bend(m,[h-34*Y,V(132*s,938.,359.),V(18*s,937.,364.),V(16*s,815.,355.)],2.8,NICKEL,4,mat=1)
                for j in range(3):
                    start=w+u*(17.+j*20.)
                    rod(m,start,start+u*4.,(15.63,17.5),CORDOVAN,n,(False,True),3)
    if not l:
        # Thumb bell. The moving tab is integral to the static part.
        a=V(115.,972.,387.)
        rod(m,a,a+Y*22,7.,DARK,5)
        i=len(m.faces)
        pressing(m,[(0,18,PLUM),(30,18,BRASS),(31,22,BRASS),(29,31,BRASS),
                    (22,42,BROAD),(5,46,BROAD),(5,51,INK),(0,51,INK)],10,at=a*.001)
        kind(m,i,1)
        rod(m,a+V(6,17,0),a+V(18.,19.,-53.),4.5,INK,5,True)
def counter(m,l):
    # 500 wide, 410 deep. Central fork crown and rod lift stay below
    # the rack. Side ties attach to the frame behind the load.
    n=[6,4,3][l]
    y=DECK-7.
    if l==2:
        m.box(.001*(PLATFORM-Y*7.),(.502,.014,.412),PLUM)
    else:
        for s in [-1.,1.]:
            z=PLATFORM[2]+s*199.
            m.box(V(0.,y,z)*.001,(.501,.014,.014),PLUM)
        for x in [-244.,-152.,-61.,61.,152.,244.] if l==0 else [-244.,0.,244.]:
            a=V(x,y,490.)
            m.box((a+Z*192.)*.001,(.014,.014,.384),OX,skip='Zz')
        if not l:
            for x in (-244.,244.):
                for z in (483.,881.):
                    a=V(x,y,z)
                    rod(m,a-7.81*Y,a+6.99*Y,(4.8,5.3),BRASS,6,True,1)
    for s in (-1.,1.):
        a=HL+HT*28+X*s*7.
        p=V(s*164.,y-8.,881.)
        bend(m,[a,V(s*164.,556.,591.),p],8.4,PLUM,n,ref=X)
        b=V(s*163.,y-1.,483.)
        bend(m,[HL+HT*72,b,V(s*164.,556.,591.)],7.7,PLUM,n,ref=X)
        if l<2:bend(m,[HL+HT*181.,V(s*161.,y-2.,483.),p-Y*1.],6.,PLUM,n,ref=X)
    if l<2:
        # Forward lamp under the tray. The dome steps down to the
        # warm, lightly ribbed lens disc.
        q=V(0.,569.,873.)
        rod(m,q+V(0.,0.,-35.),PLATFORM-Y*7.+Z*199.,8.,PLUM,6,True)
        i=len(m.faces)
        profile=[(0,-69,INK),(28,-55,PLUM),(43,-28,OX),(45,0,PLUM),
            (45,5,BRASS),(42,11,BROAD),(37,11,BRASS),(29,16,'fff6d1'),(0,19,'ffffee')]
        pressing(m,profile if not l else [profile[j] for j in (0,3,5,8)],10 if not l else 6,at=q*.001,axis=Z)
        for p,c,st,*_ in m.faces[i:]:
            v=np.mean(p[:,2])
            if .874<v<=.884:st[:]=[18.,6.]
def guardchain(m,l):
    # A full metal case hides both chain runs. Its hollow cap tucks
    # between the stays and the right crank. Pivot opening at C.
    a=RE; b=C
    count=[9,6,3][l]
    arc=lambda p,r,phase:[p+rot(t,X)@Y*r for t in np.linspace(*phase,count+1)]
    shell=np.array([*arc(b,87.,(-8.,183.)),*arc(a,55.,(185.,354.))])
    mid=mix(a,b,.5)
    left=(shell-X*82.)*.001;right=(shell-X*68.7)*.001
    m.face(right,PLUM,X)
    for j in range(len(left)):
        q=[right[j-1],right[j],left[j],left[j-1]]
        m.face(q,PLUM,np.mean(q,axis=0)-mid*.001)
    if l==0:
        contour=[]
        for i,q in enumerate(shell):
            o=b if i<=count else a
            contour.append(o+(q-o)*(.914 if i<=count else .881))
        ins=(np.array(contour)-X*83.2)*.001
        for j in range(len(left)):
            m.face([left[j-1],left[j],ins[j],ins[j-1]],OX,-X)
        m.face(ins,PLUM,-X)
        i=len(m.faces)
        p=[(0,-85.3,OX),(64.,-85.3,OX),(68.,-85.3,BRASS),(71.,-83.1,BRASS)]
        pressing(m,p,16,axis=X,ref=Y,at=b*.001)
        kind(m,i,1)
        rod(m,a-X*85.,a-X*81.,10.,NICKEL,7,True,1)
    else:m.face(left,PLUM,-X)
    rod(m,C-X*95,C+X*95,10.,NICKEL,6 if l==0 else 4,True,1)
def chassis(l=0):
    m=finish(l)
    for func in [frame,bars,fenders,guardchain,saddle,counter]:func(m,l)
    return m
def crank(m,l):
    n=[6,5,3][l]
    for s in (-1.,1.):
        a=C+X*101*s
        b=C+SIDE*s
        v=b-X*44*s
        rod(m,a,v,(13.,10.8),NICKEL,n,mat=1)
        rod(m,a-X*9.*s,a+X*12.*s,16.4,NICKEL,n,True,1)
        rod(m,v-X*7.*s,b-X*30.*s,8.,NICKEL,n,(bool(l),False),1)
        if not l:
            rod(m,a+X*12.*s,a+X*16.*s,8.,BRASS,6,True,1)
            rod(m,v-X*9.*s,v+X*10.*s,11.,BRASS,6,True,1)
def pedal(m,b,l):
    i=len(m.faces)
    if l==2:m.box(b*.001,(.077,.021,.081),DARK)
    else:
        m.box(b*.001,(.075,.018,.067),BAND)
        for s in (-1,1):
            q=b+s*Z*35.
            m.box(q*.001,(.078,.024,.014),DARK)
            if not l:m.box((q+Z*7*s)*.001,(.052,.013,.003),'ff961a')
    kind(m,i,2)
def track(turns):
    count=abs(turns)*4
    return [(PERIOD*k/count,0.,(turns/count)*360.*k,0.) for k in range(count+1)]
def second_wheel(d,b):
    # Duplicate the wheel node, never the wheel geometry. Similarly,
    # both pedals are instances. Each is a child of the crank, with
    # exact counter-rotation to keep both treads level at every sample.
    nodes=d['nodes']
    root=nodes[0]['children']
    find=lambda name:next(i for i,r in enumerate(nodes) if r['name']==name)
    axle=find('Cranks')
    ped=find('Left pedal')
    root.remove(ped)
    nodes[ped]['translation']=(SIDE*.001).tolist()
    nodes[axle]['children']=[ped,len(nodes)]
    nodes.append(dict(nodes[ped],translation=(-SIDE*.001).tolist(),name='Right pedal'))
    clip=d['animations'][0]
    clip['name']='Delivery'
    ch=next(q for q in clip['channels'] if q['target']['node']==ped)
    clip['channels'].append(dict(sampler=ch['sampler'],target=dict(node=len(nodes)-1,path='rotation')))
    root.append(len(nodes))
    nodes.append(dict(nodes[find('Rear wheel')],name='Front wheel',translation=FRONT.tolist(),scale=[.75]*3))
    rows=np.array(track(4))
    t=accessor(d,b,rows[:,0],'SCALAR',min=[0.],max=[PERIOD])
    q=Rotation.from_euler('YXZ',rows[:,1:],degrees=True).as_quat()
    a=accessor(d,b,q,'VEC4')
    clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=len(nodes)-1,path='rotation')))
    clip['samplers'].append(dict(input=t,output=a,interpolation='LINEAR'))
class Chain:
    def __init__(self,m):
        self.m=m
    def glb(self,name):
        d,b=split(self.m.glb(name))
        second_wheel(d,b)
        return join(d,b)
def cycle(l=0,spin=False):
    m=chassis(l)
    turn=wheel(l)
    if spin:m.joint(len(m.faces),'Rear wheel',REAR,track(3))
    m.put(turn,REAR)
    if not spin:m.put(turn,FRONT,scale=.75)
    if spin:m.joint(len(m.faces),'Cranks',C*.001,track(2))
    crank(m,l)
    if spin:m.joint(len(m.faces),'Left pedal',(C+SIDE)*.001,track(-2))
    pedal(m,C+SIDE,l)
    if spin:return Chain(m)
    pedal(m,C-SIDE,l)
    return m
def make(add):
    add('carrier-cycle','Red carrier bicycle','Transport',
       'transport cycling bicycle salesman delivery bike rack tray cargo pedal wire wheel animation tradesman cycle',
       'A sprung saddle and rod brakes, curved guards and a deep red enamel chain case. Rack centred at (0, 0.644, 0.682) with 500 × 410 mm of level space. +Z forward. Ground pivot halfway between the axles.',
       cycle,(-62,13),base=('parked','Parked'),states=[
         ('ride','Riding','Advance at 2.78136 m/s along local +Z. Three rear turns, four front and two crank revolutions in 2.25 seconds.',lambda:cycle(0,True)),
         ('street','Street','Parked, lighter tubes and rim.',lambda:cycle(1)),
         ('coast','Riding · street','The same gear and pedal animation with simpler geometry.',lambda:cycle(1,True)),
         ('distant','Distant','Fixed silhouette, open wheels and fewer spokes.',lambda:cycle(2))])
