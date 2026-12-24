"""A deep wall rack for the heavy things in a shop. The rack is a separate
object from the ware. The rear edge is on Z=0 and the feet are at Y=0.
Only the front arris of a work shelf is eased, leaving a flat bed for props.
"""
from pinework import *

LEVELS=(.161,.511,.927,1.343,1.709,2.087)
BACK=.023
IN=.886
POST=.076
FORE=.506
FACE=FORE+POST/2
CAP=.047
UPPER=LEVELS[-1]-CAP
DARK='856b60'
SMOKE='967567'
STILE='b69883'
TOP='c2a486'
WORN='e9d7b9'
DUST='d7c0ac'
def depth(k):return [.523,.533,.612,.504,.49,.558][k]
def gauge(k):return [.047,.041,.061,.042,.039,CAP][k]
def place_board(m,far,k):
    hi=LEVELS[k];lo=hi-gauge(k);d=depth(k)
    w=(IN+POST+.017 if k==5 else IN)
    a=(d-BACK)
    # Boards are jointed along the grain. The front board has a worn
    # arris and a lighter strip along the line where hands rub the wood.
    if far:
        plank(m,V(0,(lo+hi)/2,(d+BACK)/2),V(2*w,hi-lo,a),phase=(.04*k,.147*k),
            color=STILE,skip=('z' if k<5 else ''))
        return
    n=3 if k in (0,1,2) else 2
    for j in range(n):
        y0=lo;y1=hi
        z0=BACK+a*j/n;z1=BACK+a*(j+1)/n
        c=tint([STILE,TOP,WORN][j],1.-k*.014)
        if j==n-1:c='d4b092' if k==2 else TOP
        if k==5 and j==0:z0=0
        R=.003 if k==2 else .0021
        pts=[(z0,y0,SMOKE),(z1,y0,STILE),(z1,y1,STILE),(z0,y1,c)]
        if j==n-1:
            pts=[(z0,y0,DARK),(z1-R,y0,SMOKE),(z1,y0+R,STILE),(z1,y1-.0065,TOP),
                 (z1-.0005,y1-R,WORN),(z1-R,y1,WORN),(z0+.0011,y1,c),(z0,y1-.00127,SMOKE)]
        else:pts=[(z0,y0,SMOKE),(z1,y0,DARK),(z1,y1-.00155,SMOKE),
                 (z1-.00145,y1,c),(z0+.0013,y1,c),(z0,y1-.00146,SMOKE)]
        # Individual boards have end grain only where it can show.
        tex=m.tile/PITCH
        u=(.27*k+.1162*j)*tex
        v=(.1632*k+.0701*j)*tex
        pairs=[[V(x,y,z) for z,y,_ in pts] for x in (-w,w)]
        for i,(z,y,ca) in enumerate(pts):
            q=(i+1)%len(pts)
            z2,y2,cb=pts[q]
            if z==z2 and z2!=d and (z2!=0 or k!=5):continue
            side=V(0,z-z2,y2-y)
            width=tex*np.hypot(z2-z,y2-y)
            m.face([pairs[0][i],pairs[1][i],pairs[1][q],pairs[0][q]],[ca,ca,cb,cb],side,uvbox(u,v,2*w*tex,width))
            v+=width
        if k==5 or (j==n-1 and d>FACE) or (z1>BACK+POST and z0<FORE-POST/2):
            for e,sg in enumerate([-1,1]):
                m.face(pairs[e],tint(c,.823),sg*X,uv=[(u+z*tex,v+y*tex) for z,y,c in pts])

def shelves(lev=0):
    far=bool(lev)
    m=stock(aged(),far,.683) if lev!=2 else Mesh(rough=.687)
    m.ao=[.21,.179,.113][lev]
    def board(a,b,c,axis=0,radius=0,skip='',p=0):
        s=(p*.134+1.934,p*.174+.268)
        plank(m,np.array(a),b,axis=axis,color=c,phase=s,skip=skip,radius=radius if not far else 0)
    total=2*(IN+POST)
    # Recessed planked back and two ladder ends under an overhanging cap.
    base=LEVELS[0]-gauge(0)
    if lev==2:
        m.box(V(0,(UPPER+base)/2,BACK/2),V(total,UPPER-base,BACK),'483027',skip='Y')
        for s in (-1,1):
            for z in [BACK+.5*POST,FORE]:
                m.box(V(s*(IN+.5*POST),UPPER/2,z),V(POST,UPPER,POST),'654431',skip='Y')
        for k in range(6):
            d=depth(k);a=TOP if k in (2,5) else STILE
            thin=gauge(k)
            t=0 if k==5 else BACK
            m.box(V(0,LEVELS[k]-thin*.5,(d+t)*.5),V(total+.034 if k==5 else IN*2,thin,d-t),
                '87634a' if k in (2,5) else '74503a',skip='' if k==5 else 'z')
        return m
    n=1 if far else 11
    for i in range(n):
        w=total/n
        x=(i-(n-1)/2)*w
        # Square tongue lines give readable vertical rhythm in candlelight.
        board((x,(UPPER+base)*.5,BACK*.5),(w,UPPER-base,BACK),tint(SMOKE,.954+.05*sin(i*2.9)),1,.00142,
              skip='X'+('Y' if i else '')+('y' if i<n-1 else ''),p=i+.214)
    for s in (-1,1):
        x=s*(IN+POST*.5)
        for k,z in enumerate([BACK+POST/2,FORE]):
            board((x,UPPER/2,z),(POST,UPPER,POST),STILE if k else SMOKE,1,.0029,'X',2+s+k*.479)
        start=BACK+POST
        end=FORE-POST/2
        for j in ([0,2,5] if far else range(6)):
            hi=LEVELS[j] if j<5 else UPPER
            board((x,hi-.033,(start+end)*.5),(POST-.012,.066,end-start),STILE,2,.0019,'xX',j+s*.11)
            if not far:
                r=.00731 if j in (0,2,5) else .00559
                p=V(x,hi-.033,FACE)
                m.cylinder(p-.0003*Z,p+.00161*Z,(r,r*.91),'613f2d',6,caps=(False,True),smooth=False)
        if not far:
            # Twin projecting tenons show under the lower pair of shelves.
            for j in (1,2):
                hi=LEVELS[j]-gauge(j)
                board((s*(IN-.027),hi-.016,.266),(.054,.032,.466),SMOKE,2,.00138,'',j+.13)
    for k in range(len(LEVELS)):place_board(m,far,k)
    return m

def make(add):
    add('drying-shelves','Deep drying shelves','Furniture','open rack shelf shop pottery unglazed kitchen wooden oak wall cupboard rack cottage jars shop fittings',
        'Six bearing levels with a deep work shelf, wedged side rails and a planked back. Stand the back edge at a wall. Surfaces are 161, 511, 927, 1343, 1709 and 2087 mm above the ground.',
        shelves,(23,15),states=[
            ('room','Room','The same shelves and side rails. Simplified profiles and shared grain.',lambda:shelves(1)),
            ('distant','Distant','Square posts and a flat back. Use for a high wall or across the street.',lambda:shelves(2))],
        summary='One material. The worn edge runs below the setting plane. Place heavy vessels on the broad centre shelf.')
