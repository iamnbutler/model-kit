"""Three panels cut from a single A5 leaf. At each crease a narrow
strip takes half the turn. Two distinct crease widths let the lower
panel fold over the other two. Sines and cosines are stored as glTF
weights, keeping both long panels rigid even at mid turn.
"""
from mesh import *
from wove import W,D,stock,Pixels
from breeze import add_targets
from pavers import ramp
from build import part
LEAF=.000151
HALF=.0356
REACH=.105-HALF
NECK=(.000356,.000696)
RUNTIME=8.4

def profile(angles):
    result=[]
    for j,sg in enumerate((-1,1)):
        arc=NECK[j]
        th=angles[j]
        def point(t):return V(0.,sin(t),sg*cos(t))
        def normal(t):return V(0.,cos(t),-sg*sin(t))
        def add(s,p,t,c=1.):
            here.append((sg*(HALF+s),p,normal(t),c))
        here=[]
        # Two bevels define a short folded paper spine. The normal
        # at each boundary is shared by its two faces.
        o=V(0.,LEAF*.5,HALF*sg)
        add(0.,o,0.,.984)
        # Extend both bevels in the adjacent leaf directions. This
        # gives the inner edge its own turning radius at full fold.
        bevel=.000135
        travel=arc+bevel*2.
        mid=o+point(th*.5)*arc*.5+point(0.)*bevel
        add(travel*.5,mid,th*.5,.914)
        o1=o+point(th*.5)*arc+(point(0.)+point(th))*bevel
        add(travel,o1,th,.962)
        add(travel+.0021,o1+point(th)*.0021,th)
        add(REACH,o1+point(th)*(REACH-travel),th)
        result.extend(here[::-1] if sg==-1 else here)
    return result

def printpair(a=None,b=None):
    if a is None:a=stock(128,180,ink='f5eedc')
    if b is None:b=a
    assert a.size==b.size
    w,h=a.size
    cloth=Image.new('RGB',(2*w,h))
    cloth.paste(a,(0,0));cloth.paste(b,(w,0))
    return Pixels(cloth.quantize(187,dither=Image.Dither.NONE))

def leaf(angles=(0.,0.),paper=None,detail=True):
    m=Mesh(rough=.843,paint=paper)
    w,h=paper.image().size if paper else (2.,1.)
    w*=.5
    def row(y):
        a,p,n,c=y
        return np.array([p+x*X*W*.5+s*LEAF*n*.5 for x,s in [(-1.,1.),(1.,1.),(1.,-1.),(-1.,-1.)]])
    def uv(i,b):
        v=.86+(h-1.72)*(b[0]/D+.5)
        x1,x2=.86,w-.86
        return V([x1,x2,w+x1,w+x2][i],v)
    points=profile(angles)
    if not detail:points=[points[j]for j in (0,2,4,5,7,9)]
    ribs=[row(y)for y in points]
    for k,(p,q)in enumerate(zip(ribs,ribs[1:])):
        a,b=points[k:k+2]
        for i,j,side in [(0,1,1),(2,3,-1)]:
            normals=np.array([a[2],a[2],b[2],b[2]])*side
            tex=[uv(i,a),uv(j,a),uv(j,b),uv(i,b)]
            shade=rgb('ffffff' if paper else 'f8efd4')
            m.face([p[i],p[j],q[j],q[i]],np.array([a[3],a[3],b[3],b[3]])[:,None]*shade,
                     normals.mean(0),uv=tex,norm=normals)
        for i,j,s in [(1,2,1),(3,0,-1)]:
            m.face([p[i],p[j],q[j],q[i]],'d0b797',s*X,norm=s*X)
    for i,sg in [(0,-1),(-1,1)]:
        v=unit(points[i][1]-points[i-sg][1])
        m.face(ribs[i],'dbc9a2',v,norm=v)
    return m
def schedule(t):
    def dose(a,b):return float(ramp(t,a,b))
    return np.array([1.-dose(1.58,2.58)+dose(5.6,6.65),1.-dose(.514,1.493)+dose(6.682,7.752)])*pi
def coefficients(theta):
    return np.array([.5*(1.-cos(theta)),sin(theta),1.-cos(theta*.5),sin(theta*.5)])
class PaperTurn:
    def __init__(self,paper):self.paper=paper
    def glb(self,name):
        def at(angles):return leaf(angles,self.paper)
        base=at((pi,pi))
        p,n,c,uv,f=base.arrays()
        raw=base.glb(name)
        t=np.linspace(0.,RUNTIME,337)
        targets=[];allweights=[]
        # Solve for four independent sine and cosine coefficients of
        # the two angles. Test all the way between sampled key times.
        for j in range(2):
            samples=np.linspace(0.,pi,5,endpoint=False)
            matrix=np.array([coefficients(q)-coefficients(pi) for q in samples])
            poses=[]
            for v in samples:
                ang=[pi,pi];ang[j]=v
                a,b,c1,u1,f1=at(ang).arrays()
                assert np.array_equal(f,f1) and np.array_equal(uv,u1)
                poses.append(np.stack([a.astype(float)-p,b.astype(float)-n],0))
            deltas=(np.linalg.pinv(matrix)@np.array(poses).reshape(len(poses),-1)).reshape(4,2,len(p),3)
            for x,y in deltas:targets.append(dict(POSITION=x,NORMAL=y))
            allweights.append([coefficients(schedule(i)[j])-coefficients(pi)for i in t])
        weights=np.column_stack(allweights)
        return add_targets(raw,targets,t,weights,'Read and fold')
def note(mode='open',paper=None):
    if mode=='turn':return PaperTurn(paper or printpair())
    if mode=='distant':return leaf(paper=None,detail=False)
    return leaf((pi,pi) if mode=='folded' else (0.,0.),paper or printpair())
def make(add):
    add('three-panel-letter','Three-panel letter','Stationery',
        'paper letter post note page open trifold folded mail correspondence fold unfold crease morph',
        'Ivory writing paper, 148 × 210 mm. The top is at −Z. Folds into thirds with the lower panel over the upper panel. The underside remains at Y zero.',
        note,(15,49),base=('open','Open'),states=[
        ('folded','Folded','Pocket size, 148 × 71.63 mm.',lambda:note('folded')),
        ('turn','Unfold','Open, pause and return the two folds in order.',lambda:note('turn')),
        ('distant','Distant','An unprinted note for a desk.',lambda:note('distant'))],
        summary='The narrow creases take half the opening angle, using eight shape keys in the moving version.')
