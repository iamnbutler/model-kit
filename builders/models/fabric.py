"""Small cloth studies in metres. Resolve collisions and stretch offline.
Only the settled low-poly surface and its UVs travel with a prop.
"""
from mesh import *
from colors import *
from build import part
from layout import placed
import random
from scipy.ndimage import gaussian_filter
from scipy.spatial import Delaunay

class Cloth:
    def __init__(self,w,h,cols,rows,seed=47):
        self.w=w
        self.h=h
        self.cols=cols
        self.rows=rows
        y,x=np.mgrid[:rows+1,:cols+1]
        self.uv=np.stack((x/cols,y/rows),-1).reshape(-1,2)
        self.flat=(self.uv-.5)*[w,h]
        self.index=np.arange(self.uv.shape[0]).reshape(rows+1,cols+1)
        self.rng=np.random.default_rng(seed)
        self.mass=np.ones((len(self.uv),1))
        self.constraints=[]
        self.p=None
        self.v=None

    def reset(self,pins=None):
        self.v=np.zeros_like(self.p)
        self.mass[:]=1
        if pins is not None:self.mass[pins]=0
        self.constraints=[]
        for x,y,k in [(0,1,.99),(1,0,.99),(1,1,.61),(-1,1,.61),(2,0,.24),(0,2,.24)]:
            first=self.index[0:self.rows+1-y,max(0,-x):self.cols+1-max(0,x)]
            other=first+x+y*(self.cols+1)
            rest=math.hypot(x*self.w/self.cols,y*self.h/self.rows)
            ix=(first//(self.cols+1)//y if y else first%(self.cols+1)//x)%2
            for parity in [0,1]:
                a=first[ix==parity]
                b=other[ix==parity]
                den=np.maximum(self.mass[a]+self.mass[b],1)
                self.constraints.append((a,b,np.linalg.norm(self.flat[b]-self.flat[a],axis=1),k*self.mass[a]/den,k*self.mass[b]/den))

    def step(self,dt,collider,nit=7,drag=.96,extra=None,t=0):
        v=self.v
        old=self.p
        q=old+v*(drag*dt)
        q[:,1]-=self.mass[:,0]*(9.81*dt*dt)
        if extra is not None:q+=self.mass*extra(old,t)*dt**2
        # Gauss-Seidel with an alternating checkerboard order on disjoint edges.
        for it in range(nit):
            for a,b,d,u,w in (self.constraints if it%2 else reversed(self.constraints)):
                delta=q[b]-q[a]
                l=np.sqrt((delta*delta).sum(axis=1))
                corr=delta*(1-d/np.maximum(l,1e-6))[:,None]
                q[a]+=u*corr
                q[b]-=w*corr
            collider(q,old,t)
        self.p=q
        self.v=(q-old)/dt

    def settle_normals(self):
        v,u=np.gradient(self.p[self.index],axis=(0,1))
        q=np.cross(v,u)
        return (q/np.maximum(np.linalg.norm(q,axis=2,keepdims=True),1e-9)).reshape(-1,3)

    def fair(self,sigma=.697):
        # Preserve the hem. Extrapolate its derivatives instead of clamping the border.
        q=self.p[self.index]
        q=np.pad(q,((3,3),(3,3),(0,0)),mode='reflect',reflect_type='odd')
        self.p=gaussian_filter(q,(sigma,sigma,0))[3:-3,3:-3].reshape(-1,3)

    def adapt(self,count):
        # Refine in rest space where the current low mesh misses a fold in 3D.
        # Insert border and corner samples first so the silhouette survives.
        index=self.index
        y,x=np.mgrid[:self.rows+1,:self.cols+1]
        edge=((y==0)|(x==0)|(x==self.cols)|(y==self.rows)).ravel()
        chosen=list(dict.fromkeys(index[np.ix_([0,self.rows//2,-1],[0,self.cols//2,-1])].ravel()))
        q=self.uv*[self.w,self.h]
        norms=self.settle_normals()
        while True:
            tri=Delaunay(q[chosen])
            faces=np.array(chosen)[tri.simplices]
            if len(faces)>=count:return faces
            f=tri.find_simplex(q)
            assert np.all(f>=0)
            transform=tri.transform[f]
            a=np.einsum('ijk,ik->ij',transform[:,:2],q-transform[:,2])
            bary=np.column_stack((a,1-a.sum(axis=1)))
            def project(u):return np.einsum('ijk,ij->ik',u[faces[f]],bary)
            error=np.linalg.norm(self.p-project(self.p),axis=1)
            lighting=np.linalg.norm(norms-project(norms),axis=1)
            metric=(error+.003*lighting)*(1+.45*edge)
            metric[chosen]=0
            chosen.append(int(np.argmax(metric)))

    def emit(self,m,uvs,faces,c='ffffff'):
        norms=self.settle_normals()
        for f in self.adapt(faces):
            k=f[::-1]
            m.face(self.p[k],c,uv=uvs[k],norm=norms[k])
        return m

@lru_cache(None)
def weave():
    p=Paint(256,256,ss=3)
    rng=random.Random(245)
    # Two small linen cuts. Indigo for a work apron, oatmeal for a pot cloth.
    for x,(base,g,d,r) in enumerate([('e6d2aa','a6bbc2','48677b','fff3cf'),('495464','b1aa94','dfd4b9','91a1a3')]):
        a=128*x
        p.fill((a,0,a+127,256),base)
        for i in range(240):
            y=rng.uniform(0,256)
            u=rng.uniform(1,126)
            p.line([(a,y),(a+127,y+rng.uniform(-.41,.41))],tint(base,rng.uniform(.93,1.064)),rng.uniform(.2,.63))
            p.line([(a+u,0),(a+u+.11,256)],tint(base,rng.uniform(.955,1.04)),.43)
        for edge in [0,255]:
            s=1 if edge==0 else -1
            for y,c,w in [(2,r,1.3),(4,tint(base,.824),1),(6,r,.7),(12,g,1.12),(16,d,3),(21,d,1.3),(23,g,.63)]:
                pts=[(a+i,edge+s*y+sin(i*.07)*.32) for i in range(0,128,3)]
                p.line(pts,c,w)
            for i in range(1,127,4):
                y=edge+7*s
                p.line([(a+i,y),(a+i+1.6,y)],tint(base,.81),.79)
        for u in [a+2,a+125]:
            p.line([(u,0),(u,256)],tint(base,.81),.87)
            for j in range(1,247,5):
                p.line([(u,j),(u,j+2.4)],r,.76)
    # An indigo binding, two patched pockets and the marks left by wet fingers.
    for y in (75,82):
        p.line([(128,y),(255,y)],'272d39',2.4)
        p.line([(128,y-1.2),(255,y-1.2)],'b9ae8f',.67)
    for k in range(2):
        a,b=139+46*k,108+k*2
        p.fill((a-.6,b-.1,a+44,b+52),'2d3440')
        p.grad((a,b,a+43,b+49),'3c4757','566879')
        for j in range(1,43,3):
            p.line([(a+j,b+2),(a+j+2,b+2)],'ad9e84',.84)
            p.line([(a+j,b+48),(a+j+2,b+48)],'ad9e84',.84)
        for j in range(4,48,3):
            for u in [a+2,a+41]:
                p.line([(u,b+j),(u,b+j+2)],'ad9e84',.65)
        p.line([(a,b),(a+43,b)],'233547',1.38)
    for y,x,r in [(69,211,8),(126,206,19),(168,165,9),(188,178,12),(206,158,19)]:
        for j in range(37):
            a,b=x+rng.gauss(0,r*.63),y+rng.gauss(0,r*.52)
            k=rng.random()**2*1.44+.17
            if a>134 and a<248:
                p.oval((a-k,b-k,a+k,b+k*1.3),rng.choice(['8b8174','ae937b','81736c','877a72','d8b688']))
    return p

@lru_cache(None)
def settling():
    f=Cloth(.354,.347,20,20)
    x,z=f.flat.T
    f.p=np.stack((x+.012,.119+.003*np.cos(137*x+18*z)+f.rng.uniform(-.002,.002,len(z)),z-.014),1)
    def mould(q,old,t):
        # The clay underneath is a low mound. The skirt rests freely on the table.
        a,b,c=q.T
        ry=.106
        radius=np.sqrt((a/.094)**2+(c/.089)**2+(b/ry)**2)
        touch=radius<1
        q[touch]/=radius[touch,None]
        q[touch]+=np.minimum(1,t*1.7)*.10*(old[touch]-q[touch])
        floor=b<0
        q[floor,1]=0
        q[floor,::2]+=np.minimum(1,t*3)*.42*(old[floor,::2]-q[floor,::2])
    f.reset()
    for i in range(108):f.step(.008,mould,nit=4,drag=.967 if i<65 else .79,t=i*.008)
    f.fair(.797)
    mould(f.p,f.p.copy(),0)
    f.p[:,1]=np.maximum(0,f.p[:,1])
    return f

def covered(far=False):
    m=Mesh(rough=.968,ao=.034,both=True,paint=weave())
    f=settling()
    return f.emit(m,f.uv*[125,252]+[1,2],128 if far else 426)

@lru_cache(None)
def apronstrain():
    f=Cloth(.61,.859,22,32,seed=152)
    u,v=f.uv.T
    a=(u-.5)*(.243+.367*np.minimum(1,(v/.321)**1.74))
    b=v*.859
    f.flat=np.stack((a,b),-1)
    z=.011*np.cos(a*65+v*3)+.006*np.sin(a*91+v*7)
    x=a*(.937-.053*v)
    f.p=np.stack((x,-b-.171,z+f.rng.uniform(-.003,.003,len(z))),1)
    pins=f.index[0,[0,-1]]
    f.p[pins]=[[-.095,-.176,0],[.095,-.173,0]]
    def wall(q,old,t):
        q[:,2]=np.maximum(q[:,2],-.164)
    f.reset(pins)
    for i in range(176):
        f.step(.0054,wall,nit=7,drag=.984 if i<130 else .87)
    pinned=f.p[pins].copy()
    f.fair(.445)
    f.p[pins]=pinned
    return f

def tape(m,pts,c,w=.021,twist=0):
    pts=np.array(pts)
    section=[]
    for j,q in enumerate(pts):
        a=pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]
        b=rot(twist*sin(j*.74),a)@unit(np.cross(a,Z))
        section.append((q-.5*w*b,q+.5*w*b))
    for (a,b),(p,q) in zip(section,section[1:]):
        m.face([a,b,q,p],c,Z)

def apron(far=False):
    m=Mesh(rough=.929,ao=.041,both=True,paint=weave())
    f=apronstrain()
    f.emit(m,f.uv*[125,252]+[129.5,2],166 if far else 495)
    loop=[(-.091,-.181,.005),(-.077,-.122,-.009),(-.021,-.014,-.001),
         (-.008,-.002,.003),(.007,-.002,.004),(.022,-.019,.002),(.066,-.101,.009),(.093,-.184,.005)]
    tape(m,loop,'899aba',.017)
    for i in range(2):
        s=-1+2*i
        x,y,z=f.p[f.index[10,0 if i==0 else -1]]
        L=.494 if i==0 else .626
        ties=[]
        for j in range(11 if not far else 6):
            u=j/(10 if not far else 5)
            b=(.051*np.sin(u*2.53)+.019*sin(6.8*u)*(-1 if i else 1))
            dz=(.072 if i else .039)*np.sin(2.64*u)-.022*u*u
            ties.append((x+s*(b+.044*u-.005),y-L*u,z+dz))
        tape(m,ties,'7484a0',.025,59)
        if not far:
            pin=f.p[f.index[0,0 if i==0 else -1]]
            m.cylinder(pin+V(-.007*s,-.007,-.004),pin+V(-.007*s,-.007,.009),.009,brass,7)
    return m

def towel():
    # Draped over a 32 mm bar with the longer tail behind.
    m=Mesh(ao=.034,rough=.91,paint=weave(),both=True)
    rows=[]
    for d,y,z in [(0,-.483,-.047),(.19,-.307,-.032),(.37,-.147,-.026),
                  (.52,0,-.018),(.534,.014,-.013),(.554,.019,0),(.57,.013,.014),(.59,0,.018),
                  (.73,-.131,.025),(.84,-.23,.029),(1,-.385,.044)]:
        row=[]
        for i in range(11):
            x=(i-5)*.0374
            w=max(0,-y)
            row.append(V(x*(1-w*.102)+.028*w*sin(i*2.3),y+w*x*.114+.002*sin(16*x),z+w*(.042*sin(x*56+w*5)+.016*cos(81*x-w*2))))
        rows.append((d,row))
    for (d,a),(e,b) in zip(rows,rows[1:]):
        for i in range(10):
            pts=[a[i],a[i+1],b[i+1],b[i]]
            uv=[(1+(i+di)*12.45,2+t*252) for di,t in [(0,d),(1,d),(1,e),(0,e)]]
            m.face(pts[::-1],'ffffff',uv=uv[::-1],smooth='towel')
    return m

def rail():
    m=Mesh(ao=.055,rough=.485,metal=.29)
    for x in [-.312,.312]:
        m.cylinder((x,0,0),(x,0,.013),.048,bronze,10)
        m.cylinder((x,0,.011),(x,0,.086),.013,brass,7,caps=False)
        m.cylinder((x-.022,0,.087),(x+.022,0,.087),.027,gold,8)
        for y in [-.03,.03]:
            m.cylinder((x,y,.009),(x,y,.015),.0056,gold,6,caps=(False,True))
    m.cylinder((-.345,0,.087),(.345,0,.087),.016,oak,9)
    return m

def make(add):
    add('damp-linen','Clay under damp linen','Textiles','linen cloth cover kitchen baking dough damp clay fabric towel hem cloth drape',
        'A loose oatmeal cloth settled over a small mound, with two blue threads along each hem. The underside is open.',
        covered,(24,23),states=[('distant','Distant','A lighter version of the same drape for benches in the background.',lambda:covered(True))],
        summary='An offline cloth simulation with gravity, bending and contact. One rigid mesh in a scene.')
    add('potters-apron','Hanging work apron','Textiles','blue denim linen cloth apron clay uniform hanging fabric studio pottery coverall',
        'An indigo bib with two pockets, clay spots and loose ties. Hang the pivot from the inside of a hook.',apron,(33,5),
        states=[('distant','Distant','A lighter version without the brass studs.',lambda:apron(True))])
    add('roller-towel','Striped hand towel','Textiles','rolled hand towel cotton linen wash kitchen bathroom pottery roller cloth',
        'Two unequal dry ends draped around a 32 mm bar. The pivot lies on the bar centreline.',towel,(28,15))
    add('brass-rail','Turned towel rail','Hardware','rail bar roller wooden brass towel sink bathroom kitchen wall',
        'Two round brass rose plates and a beech roller. The axle is 87 mm from the wall.',rail,(29,19))
    add('wash-rail','Towel by the sink','Textiles','roller hand towel bathroom brass washroom kitchen cotton wall bar',
        'A striped cloth on a beech rail. Mount the back plates at the origin.',[part('brass-rail'),part('roller-towel',0,0,.087)],(33,13))
    add('off-duty','Apron on a hook','Furniture','shelf wall hooks apron pottery workshop clay studio counter pot',
        'A splashed apron on the middle hook of a wall shelf. A sponge, slip and glaze brushes sit above.',
        [part('hook-ledge'),part('potters-apron',0,-.15047,.209),part('honeycomb-sponge',.342,0,.143,42),
         part('slip-bowl',.098,0,.104),*placed('brushes',-.285,0,.108,14)],(27,16))
