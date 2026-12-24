"""A cream envelope with an inset patterned lining. All measurements
are those of the physical cavity. The 148 mm folded sheet can be
removed over the open flap. The glue line travels with the flap.
"""
from notelet import *
from wove import pulp
from build import part
COVER=.000177
LIP=.00151
INNER=.0775
WIDTH=.162
DEPTH=.082
NECK_WIDTH=.001708
LINE=.000144
TIME=4.12
MOSS='43746a';TAN='dbae69'
@lru_cache
def lined():
    p=Paint(384,384,ss=3,bg='fcf2dc')
    p.fill((0,0,384,184),'759087')
    for y in range(0,185,12):
        for x in range((y//12%2)*6,390,12):
            p.poly([(x-5,y),(x,y-5),(x+5,y),(x,y+5)],MOSS)
            p.oval((x-1,y-1,x+1,y+1),'b5c3ac')
    p.fill((0,182,384,211),'f0e2c4')
    p.line([(0,185),(384,185)],TAN,2.7)
    a=pulp(384,384,8205)
    im=np.asarray(p.image().convert('RGB'))*(1+.731*a[:,:,None])
    im[:16,:16]=255.
    return Pixels(Image.fromarray(np.clip(np.rint(im),0,255).astype('u1')).quantize(74,dither=Image.Dither.NONE))
def box(m):
    h=COVER
    # Main sheet and three gussets, open towards -Z.
    m.box(.5*h*Y,(WIDTH,h,DEPTH),'fffdf2',skip='z',uvs={'Y':uvbox(12,219,360,148),'y':uvbox(12,219,360,148)})
    for s in (-1,1):
        m.box(V(s*.07925,(LIP+h)/2,-.0015),(.0035,LIP-h,.079),'d2b996',skip='Yy')
    m.box(V(0.,(LIP+h)/2,.0395),(WIDTH,LIP-h,.003),'c9ae86',skip='Yy')
    # On the upper face the two corner pieces fold under the large
    # triangle. The paper domains share only their boundary.
    points=[(-81,-41),(-2.,-6.7),(2.,-6.7),(81,-41),(81,41),(-81,41)]
    p=np.array([V(x*.001,LIP,z*.001)for x,z in points])
    q=p+COVER*Y
    def paper(a):return (192.+a[0]*2220.,295.+a[2]*1960.)
    for i,indices in enumerate([[0,1,5],[1,2,4,5],[2,3,4]]):
        m.face(q[indices],['fcf0d5','fffdf7','f2e4cc'][i],Y,uv=[paper(q[k])for k in indices])
        m.face(p[indices],'d5bd93',-Y)
    for i in range(6):
        j=(i+1)%6
        m.face([p[i],p[j],q[j],q[i]],'d4b990',np.cross(Y,p[j]-p[i]))
def cover(theta=0.):
    m=Mesh(rough=.829,paint=lined())
    box(m)
    normal=lambda t:cos(t)*Y+sin(t)*Z
    direction=lambda t:-cos(t)*Z+sin(t)*Y
    root=V(0.,.5*COVER,-.5*DEPTH)
    hinge=root+direction(0.)*LINE+direction(theta*.5)*NECK_WIDTH
    lip=hinge+direction(theta)*LINE
    arr=[(root,normal(0.),.081,0.),
         (root+direction(0.)*LINE+direction(theta*.5)*NECK_WIDTH*.5,normal(.5*theta),.081,.001),
         (lip,normal(theta),.081,.002)]
    for w,k in [(.077,.004),(.076,.007),(.011,.05),(.006,.052),(.002,.0527)]:
        arr.append((lip+direction(theta)*k,normal(theta),w,.002+k))
    def point(q):
        a,n,w,k=q
        return np.array([a+w*s*X+h*COVER*.5*n for s,h in [(-1,1),(1,1),(1,-1),(-1,-1)]])
    def tex(q,j):
        x,n,w,k=q
        u=192.+w*2200.*(1 if j in (1,2)else -1)
        v=21.+3275.*k if j<2 else 216.+2901.*k
        return (u,v)
    for i,(a,b) in enumerate(zip(arr,arr[1:])):
        u,v=map(point,(a,b))
        for j,s in [(0,1),(2,-1)]:
            n=j+1
            ns=np.array([a[1],a[1],b[1],b[1]])*s
            m.face([u[j],u[n],v[n],v[j]],'f6efda' if s<0 else 'fffef9',ns.mean(0),norm=ns,
                uv=[tex(a,j),tex(a,n),tex(b,n),tex(b,j)])
        for j,k,s in [(1,2,1),(3,0,-1)]:
            m.face([u[j],u[k],v[k],v[j]],'b69760',s*X,norm=s*X)
    d=direction(theta)
    m.face(point(arr[-1]),'dfc78c',d,norm=d)
    return m
def opening(t):
    return float(1.-ramp(t,.236,1.413)+ramp(t,2.746,3.931))*pi
class Seal:
    def glb(self,name):
        base=cover(pi)
        p,n,c,uv,f=base.arrays()
        examples=[];rows=[]
        for x in np.linspace(0.,pi,5,endpoint=False):
            a,b,d,v,g=cover(x).arrays()
            assert np.array_equal(g,f) and np.array_equal(uv,v)
            examples.append([a.astype(float)-p,b.astype(float)-n])
            rows.append(coefficients(x)-coefficients(pi))
        targets=(np.linalg.pinv(rows)@np.array(examples).reshape(len(rows),-1)).reshape(4,2,len(p),3)
        frames=[dict(POSITION=a,NORMAL=b)for a,b in targets]
        times=np.linspace(0.,TIME,209)
        w=np.array([coefficients(opening(t))-coefficients(pi)for t in times])
        return add_targets(base.glb(name),frames,times,w,'Open the envelope')
def inwards(state=None):
    return [part('lined-envelope',state=state),part('three-panel-letter',0.,COVER,state='folded')]
def make(add):
    add('lined-envelope','Envelope with a diamond lining','Stationery',
     'envelope paper handwriting letter post lining folded parcel mail postage stationery flap moving',
     'A cream envelope with a diamond print along the inner flap. Place a folded A5 letter at Y 0.177 mm. Address down. Draw the letter towards −Z over the open flap.',
     lambda:cover(pi),(19,39),base=('closed','Closed'),states=[
      ('open','Open','One end open, the flap lying on the table.',cover),
      ('unseal','Lift flap','Lift, leave open and close again.',Seal)],
     summary='155 mm clear width. A 1.333 mm pocket between the paper faces. The four shape keys drive only the flap.')
    add('by-post', 'By post', 'Stationery',
        'envelope letter mail stationery paper post arrival low-poly',
        'A three-panel letter in its envelope. Both are separate pieces.',
        inwards(None), (18, 51),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('sealed', 'Sealed', 'A three-panel letter in its envelope. Both are separate pieces.'),
            ('unseal', 'Opening', 'Incoming letter.', inwards('unseal')),
            ('open', 'Open', 'An open envelope.', inwards('open')),
        ])
