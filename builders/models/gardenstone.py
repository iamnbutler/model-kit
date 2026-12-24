"""Freestanding wall and square end piers cut from warm limestone.
The wall is a continuous solid. A recessed joint at each capstone
keeps a flat seat and an uninterrupted bearing surface along the foot.
"""
from oolite import *
from random import Random
WALL='garden-seat-wall'
PIER='garden-pier'
CROWN=.844
CREAM='fffbf5'
PALE='f4f3eb'
STEP='e9e3d8'
ASH='e2dcd0'
FOOT='c9c4b9'
DARK='bab3a7'
CHIP='fffefa'
def sections(l):
    if l==2:return [(-LENGTH,0.),(LENGTH,0.)]
    xs=[]
    # At the butt joint leave half a reveal on either adjacent piece.
    for j in range(-2,3):
        t=.732*j
        if j>-2:xs.append((t-.014,0.))
        xs.append((t,.0061 if abs(j)!=2 else .0048))
        if j<2:xs.append((t+.014,0.))
    if l==0:
        for x in [-1.264,-1.223,-1.146,-.465,-.186,-.153,.081,.147,.171,.225,.943,.967,1.135,1.191]:
            xs.append((x,0.))
    return sorted(xs)
def profile(l,cut,r,j):
    if l==2:
        return [(.196,0.,FOOT),(.196,.351,STEP),(.226,.352,ASH),(.226,LEVEL,CREAM)]
    t=.226
    if not l:
        # Independent wear on the front and rear arrises. All chips stop
        # at least 200 mm from the centre line.
        chip=r.uniform(.003,.0134)if j in [2,4,9,16,18,22,23]and not cut else 0.
        rub=r.uniform(.001,.004)if not cut else .001
        return [(.191,0.,FOOT),(.191,.145,PALE),(.185,.162,STEP),
               (.191,.177,PALE),(.191,.318,PALE),(.191,FIELD,DARK),
               (.216,FIELD+.0013,ASH),(t-cut*.84,FIELD+.014,PALE),
               (t-cut*.84-rub*.415,.461-cut-rub-chip*.811,CREAM),
               (.212-cut*.36-rub-chip*.562,LEVEL-cut,CHIP)]
    return [(.191,0.,FOOT),(.191,.198,PALE),(.191,FIELD,DARK),
           (.226-.82*cut,FIELD+.006,PALE),(.226-.82*cut,.458-cut,CREAM),(.21,LEVEL-cut,CHIP)]
def xyz(x,k,l,r,h):
    right=profile(l,k,r,h)
    left=profile(l,k,r,h)
    return [[(V(x,y,sign*z),c)for z,y,c in spine]for spine,sign in [(right,1.),(left,-1.)]]
def face(m,items,out,axis,slot,offset=0.,vdir=Y):
    p=[v for v,c in items]
    uv=[V((q@axis+offset)/GRAIN,strip(slot,q@vdir))*m.tile for q in p]
    m.face(p,[c for v,c in items],out,uv)
def weave(m,a,b,sign):
    # Join two horizontal courses without propagating knots across the
    # broad planes below the cornice. Identical samples form a quad.
    i=j=0
    inf=1.e3
    while i<len(a)-1 or j<len(b)-1:
        left=a[i][0][0]
        right=b[j][0][0]
        x=a[i+1][0][0] if i+1<len(a) else inf
        u=b[j+1][0][0] if j+1<len(b) else inf
        if x==u and abs(left-right)<.000001:
            data=[a[i],a[i+1],b[j+1],b[j]]
            i+=1;j+=1
        elif abs(x-right)<abs(u-left):
            data=[a[i],a[i+1],b[j]]
            i+=1
        else:
            data=[a[i],b[j+1],b[j]]
            j+=1
        lo=data[0][0][1]
        centre=sum(v[0]for v,c in data)*sign
        slot=2 if lo>=FIELD-1.e-5 else int(centre>0.)
        face(m,data,sign*Z,sign*X,slot)
def course(l=0):
    m=masonry(l)
    r=Random(681113)
    runs=sections(l)
    body=[xyz(x,k,l,r,j)for j,(x,k) in enumerate(runs)]
    def take(point,row):
        if l==2 or row>=len(body[0][0])-2:return True
        x,rise=runs[point]
        if abs(x)in (LENGTH,0.):return True
        if l==1 or row<6:return False
        if row==6:return rise!=0.
        return abs(x-round(x/.732)*.732)<.016
    for k,sign in [(0,1.),(1,-1.)]:
        bands=[[q[k][row]for i,q in enumerate(body)if take(i,row)]for row in range(len(body[0][0]))]
        for a,b in zip(bands,bands[1:]):weave(m,a,b,sign)
    for a,b in zip(body,body[1:]):
        face(m,[a[0][-1],b[0][-1],b[1][-1],a[1][-1]],Y,X,3,0.,Z)
    foot=[q for i,q in enumerate(body)if take(i,0)]
    for a,b in zip(foot,foot[1:]):
        face(m,[a[0][0],b[0][0],b[1][0],a[1][0]],-Y,-X,3,.156,Z)
    for (a,b),s in [(body[0],-1.),(body[-1],1.)]:
        for i in range(len(a)-1):
            slot=2 if a[i][0][1]>=FIELD-.0012 else int(s>0)
            face(m,[a[i],b[i],b[i+1],a[i+1]],X*s,Z*(-s),slot,.358)
    return m
def pier(l=0):
    m=masonry(l)
    c=DEPTH*.5
    edge=.259
    steps=[
        (0.,c,FOOT),(.145,c,STEP),(.168,c-.004,STEP),(.181,c,PALE),(.34,c,STEP),
        (.352,c,DARK),(.365,c,CREAM),(.495,c,PALE),(.511,c-.005,STEP),(.524,c,PALE),
        (.686,c,STEP),(.704,c,DARK),(.705,.24,ASH),(.724,edge,PALE),(.815,edge,CREAM),(CROWN,.237,CHIP)]
    if l==1:steps=[steps[i]for i in [0,4,5,6,11,13,14,15]]
    if l==2:steps=[steps[i]for i in [0,5,11,13,15]]
    def ring(y,h,colour):
        b=.0092 if not l else 0.
        return [(V(x,y,z),colour)for x,z in rect(h*2,h*2,b)]
    loops=[ring(*args)for args in steps]
    for a,b in zip(loops,loops[1:]):
        for j in range(len(a)):
            k=(j+1)%len(a)
            front=a[j][0]
            miny=front[1]
            right=unit(a[k][0]-front)
            side=np.cross(Y,right)
            mid=(front+a[k][0])*.5
            if side@mid<0.:side=-side
            slot=2 if miny>=.704-1.e-6 else int((miny>=.352-1.e-6)!=(((j//2)if not l else j)%2==0))
            lo=.704 if slot==2 else (.352 if miny>=.352-1.e-6 else 0.)
            side0=(j//2 if not l else j)
            base=.366 if slot==2 else [.272,1.137,.614,.805][side0]+(.116 if lo>.2 else 0.)
            pts=[a[j],a[k],b[k],b[j]]
            uv=[V((q@right+base)/GRAIN,strip(slot,.352+(.122/.14)*(q[1]-lo)if slot==2 else q[1]-lo))*m.tile for q,_ in pts]
            m.face([q for q,_ in pts],[t for _,t in pts],side,uv)
    for ring0,side in [(loops[0],-Y),(loops[-1],Y)]:
        p=[q for q,_ in ring0]
        uv=[V(.366/GRAIN+q[0]*.827/GRAIN,strip(3,q[2]*.852))*m.tile for q in p]
        m.face(p,ring0[0][1],side,uv)
    return m
def make(add):
    for name,title,fn,tags,detail in [
      (WALL,'Limestone garden seat',course,'wall bench capstone terrace parapet coping courtyard',
       'Freestanding wall with four worn coping stones. The 2.928 m span meets its neighbour end to end. The seat is 474 mm high and 452 mm deep. Centre at ground level.'),
      (PIER,'Capped garden pier',pier,'pillar end corner square plant pedestal post gate',
       'A square end pier with a warm stone cap. The 452 mm shaft meets the garden seat on any face. Place a pot or lamp at 844 mm. Pivot in the centre of the footprint.')]:
        add(name,title,'Architecture','garden limestone stone masonry outdoor lichen '+tags,detail,
            fn,(32,22),states=[
             ('room','Across a courtyard','Reduced profile and a 256 pixel colour map.',lambda f=fn:f(1)),
             ('distant','Distant','A 128 pixel map on the essential silhouette.',lambda f=fn:f(2))],
             summary='Both faces and the coping share one trim sheet. Two different bonds with lime joints, tool marks and a little lichen. One opaque draw.')
