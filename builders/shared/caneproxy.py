"""Very small silhouette for the back of a room. Bake the direction of
the grain at real size on the simple outline and colour the frame edges.
"""
from splitcane import *
def proxy():
    from lounging import BACK,ARM,TOE,EDGE,SKY,KNEE,DECK,BASE,HIP,UP,PAD
    m=Cane(2)
    # One block of woven cane. The change of plane on the seat lands on
    # the knee. Close in the underframe where it would project < 1 pixel.
    e=.398
    start=BASE-.016
    lip=DECK+.017
    u=.898
    head=SKY+.016*UP+.01*PAD
    outer=SKY+.016*UP-.023*PAD
    shoulder=V(BACK-.017,.727,0.)
    panel=[V(BACK-.017,start,0),V(u,start,0),V(u,lip,0),
           V(KNEE+.008,lip,0),head,outer,shoulder]
    def woven(a,b,c,d,n,tone='ffeedb',grain=False,h=135):
        if grain:
            uv=np.array([[353,0],[416,0],[416,512],[353,512]])
        else:uv=np.array([[25,0],[25,612],[299,612],[299,0]])
        m.face([a,b,c,d],tone,n,uv=uv)
    def rib(a,b,r=.021):
        d=unit(b-a)
        axis=np.cross(d,Z)
        rows=[a+v*r*axis+u*r*Z for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for i,x in enumerate(rows):
            c=rows[i-1]
            n=unit(x+c-a*2)
            h=(b-a)
            m.face([c,x,x+h,c+h],'fff2d7',n,uv=[[351,17],[397,17],[397,311],[351,311]])
        m.face(rows,'e7c5a1',-d,uv=[(374,214)]*4)
        m.face(rows+(b-a),'ffe3b3',d,uv=[(374,214)]*4)
    for i in range(7):
        a,b=panel[i-1],panel[i]
        z=e*Z
        v=unit(b-a)
        if i==1:continue
        n=np.cross(v,Z)
        # The top and foot rail impose a darker band at each terminal.
        woven(a-z,b-z,b+z,a+z,n,grain=i==5,tone='d8bcaa' if i in (0,6) else 'fff7ed')
    for s in [-1,1]:
        z=e*s*Z
        # Turned feet collapse to a square whose radius is their mean.
        for x in [BACK,ARM,TOE]:
            a=V(x,0,s*EDGE)
            rib(a,a+BASE*Y,.0195)
        a,b,c,d,t,h,q=panel
        w=V(a[0],lip,0)
        # Arm outline. Two triangles per interval, one continuous narrow
        # out-facing strip picked out against the woven uprights.
        woven(a+z,b+z,c+z,w+z,s*Z,tone='e6ba8b')
        path=np.array([q,V(-.653,.618,0),V(-.527,.535,0),V(-.364,.483,0),V(-.221,.496,0),V(-.148,.497,0)])+z
        for i in range(len(path)-1):
            l,r=path[i:i+2]
            la=l-.033*Y;ra=r-.033*Y
            bottom1=l+(lip-l[1])*Y
            bottom2=r+(lip-r[1])*Y
            woven(bottom1,bottom2,ra,la,s*Z)
            woven(la,ra,r,l,s*Z,grain=True)
            woven(l-.049*s*Z,l,r,r-.049*s*Z,Y,grain=True)
        rib(V(-.164,lip,s*EDGE),V(-.164,.49,s*EDGE),.018)
        # Strong upper corners.
        rib(d+z-.02*s*Z,t+z-.02*s*Z,.019)
    return m
