"""A fitted pad for the room chaise. Its three-quarter welt and the
curved recess in the bend are part of the actual seat profile.
"""
from lounging import *
from flax import cloth
import shapely
HALF=.342
FOLD=.089
PADTOP=.116
CONTACT=.01915
END=TOE+.027
FRONT=END-KNEE
BACKREST=RISE+.034
SEAM=.068

def along(s):
    # Increasing s from the head to the foot. Smoothly bent around a
    # virtual inside corner. Keep the cushion thickness along the normal.
    if s<-FOLD:return HIP-s*UP,-UP,PAD
    if s>FOLD:return HIP+s*X,X,Y
    k=(s+FOLD)/(2*FOLD)
    p=HIP+(1.-k)**2*UP*FOLD+k*k*X*FOLD
    t=unit(-(1-k)*UP+k*X)
    return p,t,unit(np.cross(Z,t))

def side(t,w,top,lev):
    # Section from the outer edge along the top and back beneath. Compress
    # two very small folds into one turned welt. Profile values in metres.
    a=abs(t)
    cap=1.-ramp(min(FRONT-t,BACKREST+t),.0,.048)
    swell=.00377*sin(16*t)+.0023*cos(22*t)+.0023*cos(4*t)
    width=w-.0106*cap
    edge=top-.0128-.006*cap+swell
    seam=edge-.016-.0011*sin(t*9)
    # Held under the top lip, never below the bearing plane.
    profile=[
        (.00,top+.0018*sin(t*13),1.),
        (width*.497,top+.00087*cos(t*14),1.),
        (width-.051,top-.005+.46*swell,.992),
        (width-.021,edge+.006,1.),
        (width-.007,edge,.983),
        (width-.002,seam+.006,.926),
        (width-.004,seam+.004,.74),
        (width+.001,seam+.004,.94),
        (width+.002,seam-.001,.995),
        (width-.0028,seam-.004,.778),
        (width+.002,.046,.906),
        (width-.006,CONTACT+.011,.977),
        (width-.026,CONTACT,.845),
        (.0,CONTACT,.837)]
    if lev==1:profile=[profile[i] for i in [0,2,4,5,8,10,12,13]]
    elif lev>1:profile=[profile[i] for i in [0,3,8,12,13]]
    return np.array(profile)
def sections(lev):
    pts=[-BACKREST,-BACKREST+.008,-BACKREST+.023,-BACKREST+.055,
        -.565,-.389,-.261,-.137,-FOLD,-.055,-.029,0,.029,.055,FOLD,.148,.258,.406,.59,
        .755,.919,1.151,FRONT-.054,FRONT-.024,FRONT-.008,FRONT]
    if lev==1:pts=[pts[i] for i in [0,2,4,6,8,9,11,13,14,16,18,20,22,23,25]]
    if lev==2:pts=[pts[i] for i in [0,4,8,11,14,20,25]]
    return np.array(pts)
def support(s,level):
    # The terminal rails are slightly proud of the woven deck. The denser
    # frame also has three light battens beneath the settled cushion.
    if level==2:
        return .017001 if s>.24 else .01725
    if s<0:
        edge=(.02135371,.01813121)[level]
        t=ramp(-s,.451,.599)
    else:
        edge=(.01715921,.01673901)[level]
        t=ramp(s,1.152,1.281)
    return mix((.00162443,.00053)[level],edge,t)

def pad(level=0):
    m=cloth(level,'ticking','dbcaad')

    rows=[]
    # The broad upper plane seats the linen throw. Mid-width vertices
    # hold a crown. Keep underneath rings free of the chair battens.
    for s in sections(level):
        p,t,n=along(s)
        corner=1.-ramp(abs(s),.01,.198)
        turn=ramp(min(FRONT-s,BACKREST+s),-.006,.047)
        top=PADTOP-.015*corner-.021*(1.-turn)
        ring=side(s,HALF,top,level)
        v=[]
        for sign,j in [(1,i) for i in range(len(ring))]+[(-1,i) for i in range(len(ring)-2,0,-1)]:
            z,y,k=ring[j]
            x=sign*z
            # Relax the seam in the direction of the weft.
            x+=.00187*cos(10.8*s)+.00129*sin(17.5*s)
            y+=.0014*sin(10*x+s*15)*ramp(y,CONTACT,.065)
            y+=(support(s,level)-CONTACT)*(1-ramp(y,CONTACT,.051))
            # Centre the actual deck bearing where the pad is broad.
            v.append((p+n*y+Z*x,tint(m.base,k)))
        rows.append(v)
    widths=np.linalg.norm(np.diff(np.array([q for q,c in rows[-4]]+[rows[-4][0][0]]),axis=0),axis=1)
    rises=np.r_[0,np.cumsum(widths)]
    group=object()
    ss=sections(level)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(a)):
            k=(j+1)%len(a)
            pts,cols=map(list,zip(a[j],a[k],b[k],b[j]))
            u,v=ss[i:i+2]*m.density
            y,h=rises[j:j+2]*m.density
            m.face(pts,cols,uv=[[u,y],[u,h],[v,h],[v,y]],smooth=group)
    for idx,d in [(0,-1),(-1,1)]:
        v=rows[idx]
        p,t,n=along(ss[idx])
        # The welt turns back on itself. A centre fan would fold a
        # triangle at the lip, so use a constrained closure.
        q=np.array([a for a,c in v])
        uv=(q-p)@np.stack([n,Z],axis=1)
        profile=shapely.Polygon(uv)
        assert profile.is_valid,shapely.is_valid_reason(profile)
        ids={tuple(pt):j for j,pt in enumerate(uv)}
        for g in shapely.constrained_delaunay_triangles(profile).geoms:
            order=[ids[u] for u in list(g.exterior.coords)[:3]]
            m.face(q[order],[v[j][1] for j in order],d*t,uv=uv[order]*m.density)
    return m
def make(add):
    add('ticking-pad','Striped chaise pad','Textiles','cushion pillow chaise seat daybed lounge cream ticking cotton welt',
        'Fitted cushion with dark warp threads, turned welt and a gentle bend behind the knee. Shares the floor pivot of the rolled-arm chaise.',pad,(44,26),
        states=[('room','Room','A reduced section through the upholstery.',lambda:pad(1)),
                ('distant','Distant','Solid ticking for distant shots.',lambda:pad(2))])
