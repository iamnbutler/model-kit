"""A single sink base for a 934 × 660 mm butler's basin. Separate
ribbed draining board. +Z front. Rear edge against the wall. Units of
the wear atlas stay fixed when shelf lengths or bay widths change.
"""
from oldpaint import *
from metalpress import pressing
from build import part
from layout import placed
from welsh import pull

SINK=V(0.,.544,.464)
BIB=V(0.,.854,.174)
LEFT=-.582
RIGHT=1.174
RIM=.854
SEAT=.544
BRINE='386968';JADE='578882';FOAM='70a098';GOLD='dda369';OAK='ad734b';PINE='deb579'
INK='344646';COPPER='ae632d';TRIM='442e21';IVORY='fef1ca'
def leaf(m,x,y,w,h,z):
    l=m.lod
    if l==2:
        timber(m,(x,y,z),(w,h,18),JADE)
        return
    timber(m,(x,y,z-5),(w,h,14),JADE,b=1.87)
    timber(m,(x,y,z+3.5),(w-88,h-95,3),BRINE,skip='z')
    for k in [-1,1]:
        timber(m,(x+k*(w*.5-39),y,z+7),(18,h-58,10),FOAM,b=1.83,skip='z')
        timber(m,(x,y+k*(h*.5-38),z+7),(w-96,17,10),FOAM,b=1.42,skip='z')
    timber(m,(x,y,z+6),(w-111,h-121,2),JADE,skip='z')
def base(level=0):
    m=painted(level)
    # The two ends clear the toes and the fronts overhang slightly.
    timber(m,(296,54.,363),(1666,108,678),BRINE,skip='Y')
    if not level:timber(m,(296,19.,706),(1666,25,8),JADE,b=2.68)
    timber(m,(296,123.,377),(1720,30,736),JADE,b=2.2)
    timber(m,(296,324.,372),(1720,372,726),BRINE,skip='y')
    timber(m,(-531,665,370),(66,310,722),JADE,skip='yY')
    timber(m,(820,665,372),(672,310,726),BRINE,skip='yY')
    # Seat and reveal. The counter has no surface under the basin mouth.
    timber(m,(-7,527,397),(982,34,738),PINE,b=2.473)
    timber(m,(-7,682,22),(982,276,26),BRINE,skip='Yy')
    timber(m,(0,837,65.5),(964,34,131),GOLD,b=2.6)
    timber(m,(-532,837,383),(100,34,766),GOLD,b=2.36)
    timber(m,(828,837,383),(692,34,766),GOLD,b=2.36)
    if level!=2:
        # Cream strip below the water lip. Dark strip under the bullnose.
        timber(m,(823.,815.,743.),(662,10,14),PINE,b=1.)
        timber(m,(823.,799.,743.),(662,22,14),JADE,b=1.94)
        timber(m,(-532.,665.,745.),(59,310,28),JADE,b=3.)
        timber(m,(296,887,11),(1756,66,22),OAK,b=2.31)
        timber(m,(296,921.5,14),(1756,3,28),PINE)
    for k in [-1.,1.]:
        leaf(m,k*242.,324.,474,358,747 if level<2 else 744)
        pull(m,k*179.,457.,749. if not level else 749. if level==1 else 753.)
    leaf(m,820,391.,601,487,747 if level<2 else 744)
    pull(m,575.,513.,749. if level<2 else 753.)
    if level!=2:
        timber(m,(820.,715,746),(601,135,22),FOAM,b=2.54)
        timber(m,(820.,715,760),(555,96,6),BRINE,skip='z',b=1.36)
        pull(m,820,715.,763)
        if not level:
            for x in [-465.,465.,1106.]:
                for y in [197.,416.]:
                    timber(m,(x,y,755),(17,48,12),BRINE)
                    m.cylinder(V(x,y-19,763)*.001,V(x,y+19,763)*.001,.004,'ba7432',6)
    return m
def drain(level=0):
    # Draining grooves in a separate board of scrubbed ash. The narrow
    # nosing overhangs the right end of the basin by 98 mm. Fall 16 mm.
    m=painted(level)
    x0=-.098;x1=.56;span=x1-x0
    width=.51
    def top(x):return .026+(x-x0)*.016/span
    def point(x,z,h):return V(x,h,z)
    def cut(t):return .0068*(1-ramp(t,.93,1.))
    samples=[(0.,0.)]
    if not level:
        for j in range(9):
            q=.047+.052*j
            samples.extend([(q-.011,0.),(q-.0068,1.),(q+.0068,1.),(q+.011,0.)])
    elif level==1:
        for j in range(7):
            q=.048+.069*j
            samples.extend([(q-.012,0.),(q,1.),(q+.012,0.)])
    samples.append((width,0.))
    start=len(m.faces)
    strips=[x0,.484,x1] if level<2 else [x0,x1]
    def depth(x):return cut((x-x0)/span)
    def v(x,z,d):return point(x,z,top(x)-d*depth(x))
    def face(q,c,side,dim):
        uv=np.array(q)[:,dim]*m.tile/PITCH
        m.face(q,c,side=side,uv=uv)
    for j,((z,d),(w,e)) in enumerate(zip(samples,samples[1:])):
        for a,b in zip(strips,strips[1:]):
            c=tint(PINE,1.-.149*(d+e)-.023*sin(1.41*j))
            face([v(a,z,d),v(b,z,d),v(b,w,e),v(a,w,e)],c,Y,[0,2])
        for x,s in [(x0,-1),(x1,1)]:
            face([point(x,z,0.),point(x,w,0.),v(x,w,e),v(x,z,d)],OAK,X*s,[2,1])
    for z,s in [(0.,-1),(width,1)]:
        for i,(a,b) in enumerate(zip(strips,strips[1:])):
            face([point(a,z,0.),point(b,z,0.),v(b,z,0),v(a,z,0)],GOLD,Z*s,[0,1])
    if level==2:face([point(x0,0,0),point(x0,width,0),point(x1,width,0),point(x1,0,0)],OAK,-Y,[0,2])
    else:
        # Close the section with one bottom triangle for every outer
        # edge, including the shallow ridges and the end board.
        border=[point(x0,z,0) for z,d in samples]+[point(strips[1],width,0.)]
        border+=[point(x1,z,0)for z,d in samples[::-1]]+[point(strips[1],0.,0.)]
        center=point(.231,.255,0.)
        for j in range(len(border)):
            face([center,border[j-1],border[j]],OAK,-Y,[0,2])
    retile(m,start)
    return m
def at_sink(level=0):
    state=[None,'room','distant'][level]
    return [part('sink-unit',state=state),part('ash-drainer',.482,RIM,.179,state=state)]
def make(add):
    add('sink-unit','Scullery base cabinet','Furniture',
        'cabinet sink base kitchen butler basin cupboard green oak ash pine doors utility',
        'A stand for a 934 × 660 mm Belfast sink. Seat the basin at (0, 544, 464) mm. The tap ledge and side counter are 854 mm high. Origin against the wall.',
        base,(36.,23.),base=('near','At hand'),states=[
        ('room','Room','Simpler panels, pulls and paint.',lambda:base(1)),
        ('distant','Distant','Colour-blocked case, with the same clear opening.',lambda:base(2))],
        summary='Place a bridge tap over the rear ledge at (0, 854, 174) mm. For the ribbed board use (482, 854, 179) mm.')
    add('ash-drainer','Ash draining board','Kitchen','wooden drainer dishes sink draining board ash kitchen grooves',
        'Nine wet channels cut into a scrubbed board. Water runs down a 16 mm fall towards −X. The origin marks the edge of the supporting counter.',
        drain,(-25.,31.),base=('near','Close'),states=[
        ('room','Room','Seven simple grooves.',lambda:drain(1)),('distant','Distant','The same slope and nosing.',lambda:drain(2))])
