"""A small pottery stack with a bell cowl. Flashing is folded over the
rolled surface at the exact pitch, including the lighter street profile."""
from redcourse import *
from ridge import stacksheet
from metalpress import pressing
from pantiles import G

def flashtop(m,l=0):
    # Project each boundary down onto the clay. Keep the top a continuous
    # sheet with a folded-down edge that follows the raising of each roll.
    a=.244;b=.19
    A=a+.084;B=b+.078
    outer=[(x,h) for x,h in stations(-COL*2,4,l) if -A<x<A]
    def edge(x):
        s=(x%COL)/COL
        return float(np.interp(s,*zip(*profile(l))))
    def spot(x,z):return V(x,z*PITCH+.045,z)
    def metal(pt,x,z):
        # A slight lip, dark on the folded edge.
        return pt-Y*(.045-edge(x))
    def fold(q,r,hint):
        a,b=q[[0,2]]
        c,d=r[[0,2]]
        m.face([q,r,metal(r,c,d),metal(q,a,b)],['8e9392','737e80','47545c','484957'],hint)
    for s in [-1,1]:
        p,q=spot(-A,s*B),spot(A,s*B)
        u,v=spot(-a,b*s),spot(a,b*s)
        m.face([p,q,v,u],['7e858a','878996','55616c','475260'],Y)
        xs=[-A,*[x for x,_ in outer],A]
        for x,y in zip(xs,xs[1:]):fold(spot(x,s*B),spot(y,s*B),Z*s)
        p,q=spot(s*A,-B),spot(s*A,B)
        u,v=spot(s*a,-b),spot(s*a,b)
        m.face([p,q,v,u],['787e88','889590','515e62','454755'],Y)
        fold(p,q,X*s)
        for j,i,d in [(u,v,s*X),(spot(-a,s*b),spot(a,s*b),s*Z)]:
            def high(pt,h=.367):return pt+Y*(h-pt[1])
            m.face([j,i,high(i),high(j)],['475260','515965','878d8b','8d9694'],d)
            m.face([high(j),high(i),high(i*V(.231/a,1,.178/b)),high(j*V(.231/a,1,.178/b))],'82878e',Y)
def chimney(l=0):
    sheet=stacksheet()
    m=Mesh(ao=.084 if not l else .044,paint=sheet if l<2 else None,rough=.803)
    a=.231;b=.178
    for s in [-1,1]:
        for p,q,d in [(V(a*s,0,-b),V(a*s,0,b),X*s),(V(-a,0,b*s),V(a,0,b*s),Z*s)]:
            uv=uvbox(14,14,71 if abs(d[0])<.1 else 57,160)
            m.face([p-.144*Y,q-.144*Y,q+1.089*Y,p+1.089*Y],
                 ['855441','855441','ebddcb','e4d7c5'] if l<2 else ['583434','583434','ac5135','9b4c3c'],d,uv=uv)
    m.plane(V(0.,-.144,0.),a*2,b*2,'432b27',-Y)
    flashtop(m,l)
    if l<2:
        for h,w,d,c in [(.383,.484,.034,'8d342d'),(.933,.5,.062,'84402c'),(1.015,.518,.045,'b75d34')]:
            m.box((0.,h,0.),(w,d,w-.107),c,b=.015 if not l else 0)
    m.box((0,1.132,0),(.578,.086,.489),'b2784f',b=.027 if not l else 0)
    if l<2:
        m.box((0,1.17,0),(.523,.036,.435),'d9ad84',b=.013,skip='y')
    # Elliptic turnover of the crown, hollow down to the smoke falloff.
    base=1.188 if l<2 else 1.175
    if l==2:
        path=[(166,0,'873a24'),(122,366,'b45333'),(143,402,'94453a'),(0,402,'34252a')]
    else:
        path=[(170,0,'88422c'),(170,54,'c36141'),(140,76,'ab4e35'),(126,274,'ce6940'),
              (144,302,'a84c36'),(123,324,'be582e'),(121,367,'b75838'),(144,385,'984125'),
              (144,413,'843b27'),(94,413,'502826'),(95,266,'261e29'),(0,266,'211a23')]
        if l:path=[path[i] for i in [0,1,2,3,6,7,8,9,11]]
    pressing(m,path,[14,9,7][l],at=Y*base,crease=.9)
    h=base+(.397 if l==2 else .410)
    for u,v in circle(4 if l<2 else 3,.78):
        v0=V(.119*u,h,.119*v)
        m.cylinder(v0,v0+Y*.136,.013 if not l else .018,'4e4b4b',5 if not l else 4,caps=False)
    hat=[(0,114,'332b31'),(176,114,'4c4543'),(176,137,'6d7475'),(155,144,'455357'),(50,217,'5d7169'),
          (22,221,'68816c'),(0,221,'718276')]
    if l:hat=[hat[i]for i in [0,1,2,6]]
    pressing(m,hat,[14,10,7][l],at=Y*h)
    if l==1:
        m.paint=Pixels(sheet.image().convert('RGB').resize((72,72),Image.Resampling.LANCZOS).quantize(88))
        for _,_,uv,*_ in m.faces:uv[:]*=72/128
    return m
def make(add):
    add('spark-cowl','Workshop flue with a bell cowl','Architecture','chimney stack pot pottery kiln vent cap brick clay flashing lead tile cowl roof',
     'Warm brick shaft, rolled chimney pot and a little zinc cap on iron legs. Use with the pantile bay opening at (0, 0.7795, −0.950) m.',
     chimney,(26,16),states=[('room','Street','Folded apron matched to the street roof.',lambda:chimney(1)),
                              ('distant','Distant','Flat pitch, simple zinc cap.',lambda:chimney(2))],
     summary='The apron folds down onto the crest of every pantile. Match its state to the adjoining roof.')
