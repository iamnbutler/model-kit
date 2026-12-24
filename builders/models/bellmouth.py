"""A matching end stone and two small gulley traps.
The two sections of a run never need an end stone between them.
Set the same piece at the top and, turned through 180°, at the bottom.
"""
from crossfall import *
LENGTH=.244
LEAD=.044
HEEL=.173
CHERRY=.85
CUSP=.94
def grill(l):
    # Stations for the dark slot and the ridges cast across it.
    if l==2:return [(LEAD,-.013,'534634'),(HEEL,-.013,'504234')]
    def edge(z):return (z,-.02,'352d2a')
    stations=[edge(LEAD)]
    for i in range(4 if l==0 else 2):
        p=LEAD+.011+i*(.031 if not l else .061)
        if l==1:stations.append((p+.005,-.01,'675f4d'))
        else:stations.extend([(p,-.004,'584f41'),(p+.011,-.004,'8d7b59')])
        stations.append(edge(p+.013 if not l else p+.029))
    return stations+[edge(HEEL)]
def cap(m,l,s):
    K=X*s
    def trace(x,y,z,c):return (K*x+Y*y+Z*z,c)
    def side(x,z):return trace(x,.0,z,'967959')
    def deck(*pts):
        p,c=zip(*pts)
        line(m,list(p),Y,list(c),K,-Z,.376)
    def blind(a,b,n):
        va,ca=a;vb,cb=b
        pa=va*V(1.,.0,1.);pb=vb*V(1.,.0,1.)
        ps=[pa,va,vb];col=['786246',ca,cb]
        # The upper edge meets grade only at the last station.
        if vb[1]>.000001:
            ps.append(pb);col.append('78614c')
        line(m,ps,n,col,Z,-Y,.151)
    def across(a,b):
        # Monotone zipper over two courses with unequal subdivisions.
        i=j=0
        while i<len(a)-1 or j<len(b)-1:
            if j==len(b)-1 or (i<len(a)-1 and abs(a[i+1][0][0]-b[j][0][0])<abs(a[i][0][0]-b[j+1][0][0])):
                deck(a[i],b[j],a[i+1]);i+=1
            else:deck(a[i],b[j],b[j+1]);j+=1
    p=[trace(x,y,0.,c) for x,y,c in gutter(l)]
    if l==2:
        end=[side(x,LENGTH)for x in [WALK,SPAN]]
        across(p,end);blind(p[0],end[0],-K);blind(p[-1],end[-1],K)
        return
    a=[trace(CHERRY,y,z,c)for z,y,c in grill(l)]
    b=[trace(CUSP,y,z,c)for z,y,c in grill(l)]
    ext=(.823,.959)
    def profile(z,h,u,v,f):
        left=[trace(WALK,h,z,'c1a177')]
        right=[trace(SPAN,h+.004,z,'b99971')]
        if not l:
            left.append(trace(ext[0],f,z,'debd8b'))
            right.insert(0,trace(ext[1],f,z,'ceb288'))
        return [*left,u,v,*right]
    lead=profile(LEAD,.026,a[0],b[0],.02)
    heel=profile(HEEL,.008,a[-1],b[-1],.009)
    across(p,lead)
    across(heel,[side(x,LENGTH)for x in (WALK,SPAN)])
    for j in [0,-1]:
        n=-K if j==0 else K
        chain=[p[j],lead[j],heel[j],side(WALK if j==0 else SPAN,LENGTH)]
        for h,v in zip(chain,chain[1:]):blind(h,v,n)
    def surround(ring,k):
        first=lead[k];last=heel[k]
        stop=len(ring)//2
        for i in range(len(ring)-1):
            h=first if i<stop else last
            deck(ring[i],ring[i+1],h)
        deck(first,last,ring[stop])
    if not l:
        for j,k in [(0,1),(-1,-2)]:
            deck(lead[j],lead[k],heel[k],heel[j])
    surround(a,0 if l else 1);surround(b,-1 if l else -2)
    for j in range(len(a)-1):
        deck(a[j],b[j],b[j+1],a[j+1])
def end(l=0):
    m=stone(l)
    for s in [-1.,1.]:cap(m,l,s)
    seams=jointlines(l)[0]
    xs=sorted([-WALK,WALK,*[a+d for a in seams for d in (.0,JOINT)]])
    for j,(x,r)in enumerate(zip(xs,xs[1:])):
        p=[V(u,0.,z) for z in (0.,LENGTH)for u in (x,r)]
        tone=['c3a072','a8896b','d3b78c','af8e68']
        if j%2:tone=['80634c']*4
        if l==1:
            # A single flag has both long edges divided.
            z0=[0.,LEAD,HEEL,LENGTH]
            strip=[V(x,0.,u)for u in z0]+[V(r,0.,u)for u in reversed(z0)]
            for i,v in enumerate(strip):
                line(m,[strip[i-1],v,V(.0,.0,.12)],Y,['9c7958','af8d6a','d4b382'],X,-Z,.827)
        elif l==0 and (j==0 or j==len(xs)-2):
            k0,k1,u,v=(0,2,1,3)if j==0 else(1,3,0,2)
            a=p[k0]
            left=[a,a+Z*LEAD,a+Z*HEEL,p[k1]]
            for i in range(3):
                edge=p[u]if i<1 else p[v]
                line(m,[left[i],left[i+1],edge],Y,[tone[0],tone[1],tone[2]],X,-Z,.827+j*.26)
            line(m,[p[u],p[v],left[1]],Y,[tone[1],tone[3],tone[0]],X,-Z,.827+j*.26)
        else:line(m,[p[0],p[1],p[3],p[2]],Y,tone,X,-Z,.827+j*.26)
    return m
def make(add):
    add('rill-end','End flag with two gulley traps','Architecture',
        'stairs drain gully rain gutter trap grate stone flag street lane crossfall limestone end cap',
        'Match the straight edge of the eight steps at grade. Projects 244 mm towards +Z. Turn by 180° at the foot of the run. The inner 1.596 m remains flat.',
        end,(149.,33.),states=[
         ('room','Street','Simpler grating, same seat and width.',lambda:end(1)),
         ('distant','Distant','A single taper where each rill meets the street.',lambda:end(2))],
        summary='The same pair of slots closes the two ends of a stepped street. No second stone is needed at a joint between flights.')
