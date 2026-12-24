"""A bath sheet gathered into the hand before being dropped on the
near arm of the steamer. Guide the tops of the folds as they slip
over the cane and draw the free end up into the pile on the boards."""
from armthrow import bolt,WIDTH,LENGTH
from porchrest import deck,chair
from fall import state
from mesh import *
from support import geometry
from pavers import ramp
from draping import CACHE
from dataclasses import dataclass
from scipy.interpolate import CubicSpline
from porch_check import meet,bounds,mm
def guide():
    p=np.array([[.334,.251],[.396,.253],[.458,.263],[.494,.297],
        [.504,.351],[.492,.4],[.449,.423],[.351,.431],
        [.212,.441],[.132,.451],[.069,.487],[.039,.544],
        [.027,.616],[.022,1.13]])
    d=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(d,p)
@dataclass(frozen=True)
class Gather:
    x:float=-.148
    half:float=.137
    turn:float=.086
    draw:float=.189
    extra:float=.021
    ahead:float=.0
    cols:int=51
    rows:int=110
    def cut(self):
        a=bolt(self.cols,self.rows)
        return a
    def pose(self,a):
        u=a.ref[:,0];v=a.ref[:,2]+LENGTH*.5
        knee=ramp(v,.518,.874)
        floor=ramp(v,.813,1.486)
        start=ramp(u,-.028,-.259)
        base=.014*np.cos(v*6.75+1.9*u)+.008*np.sin(14.51*v+11.1*u)
        width=self.half*2/WIDTH+.071*knee+.246*floor
        x=self.x+width*u+base-.018*knee+.014*np.cos(11*u-18*v)*floor-self.turn*floor
        x+=.014*np.sin(11*v-.2)
        free=ramp(v,1.014,1.39)
        # Push from the selvage. The bath sheet is cut from the same bolt
        # as its open and hanging placements, not trimmed to the chair.
        g=guide()
        t=v*.983+.021*np.sin(10.*u+2*v)+.008*np.sin(28.*u-.5*v)
        t+=self.ahead*(1.-knee)
        y,z=g(t).T
        dy,dz=g(t,1).T
        w=1.13*np.sin(2.9*v+u*9.3)+.46*np.cos(9.1*v+3*u)-.268*np.sin(11.3*v)
        fold=.0212*np.sin(56.9*u+1.32*v+w)+.0072*np.cos(80.17*u-v*2.1+1.36)
        fold+=.00481*np.sin(34.*u-.77*v)
        wobble=.013*np.cos(37*v-2*u+.21*np.sin(13*u))+.021*np.sin(18.*v-4*u)
        fold+=self.extra*(1.-floor)+wobble*floor
        fold*=1.-.523*np.exp(-((v-.732)/.092)**2)
        z+=.025*start*(1.-ramp(v,.088,.306))
        y+=fold*dz
        z-=fold*dy
        a.p=np.c_[x,np.maximum(.0065,y),z]
        return a
    def shape(self):
        a=self.pose(self.cut())
        u=a.ref[:,0];v=a.ref[:,2]+LENGTH*.5
        # Tuck one selvage inside the arm. With the stock facing the
        # chair, the first pair of fingers draw up the worn corner.
        a.pin((v<.121)&(abs(u)<.234),k=.0153)
        a.pin((v<.051),k=.006)
        a.pin((v>.19)&(v<.371),k=.00175)
        a.pin(v>.803,k=.00052)
        return a
    def pool(self,a):
        u=a.ref[:,0];v=a.ref[:,2]+LENGTH*.5
        a.pin(v<.483)
        t=ramp(v,.747,1.438)
        j=ramp(v,.732,.951)
        # Do not pull through the front post. Bring the two furthest
        # folds back to the chair unequally.
        a.p[:,2]-=t*(self.draw+.038*np.sin(11*u+1.64)+.107*u)
        a.p[:,0]+=j*(-.064-.058*u+.014*np.cos(16.05*v-4.1*u))
        a.p[:,1]+=j*(.033+.016*np.cos(28.*v+9.6*u)+.022*np.sin(35*v+5*u+.887*np.sin(6.*v))+.014*np.cos(48.*v+10*u))
        a.p[:,1]=np.maximum(.004,a.p[:,1])
        hem=(v>LENGTH-.021)
        q=a.p[hem].copy()
        q[:,1]=.004+.026*ramp(u[hem],.051,.271)
        a.pin(hem,q,k=.175)
        return a
def entry(tag):return CACHE/('bathtime-'+tag+'.npz')
def take(tag,plan=Gather()):
    a=plan.cut()
    with np.load(entry(tag))as q:
        assert np.array_equal(a.ref,q['ref'])and np.array_equal(a.f,q['f'])
        a.p=q['p']
    return a
def inspect(a,l=0):
    t=a.p[a.f]
    b,h=state(a,chair(l),'initial')
    for p in deck(l):
        g=meet(t,geometry(p))
        if len(g):print(p['id'],len(g),mm(bounds(g[:,None]),1).ravel())
    return len(b)+len(h)
def run(tag,plan=Gather(),release=True,pile=True,force=False):
    a=plan.shape()
    if inspect(a) and not force:return a
    for k,(n,dt,sub,drag)in enumerate([(48,.00277,9,.901),(69,.0031,9,.896),(128,.00243,11,.87),(81,.00165,12,.856)]):
        if k==2 and release:a.pull[:]=.0
        assert not entry(tag+'-'+str(k)).exists()
        a.relax(n,chair(0),step=dt,sub=sub,drag=drag,depth=.0069,
              floor=.00334,friction=.518,selfgap=.0091,skip=.0192,maximum=.00267,verbose=True)
        a.save(entry(tag+'-'+str(k)))
        if inspect(a) and not force:return a
    if not pile:return a
    return fold(tag,tag+'-3',plan,force)
def fold(tag,src,plan=Gather(),force=False):
    a=plan.pool(take(src,plan))
    if inspect(a)and not force:return a
    for k,(n,dt,c,d)in enumerate([(58,.00276,9,.915),(112,.00274,10,.869),(69,.00211,12,.789)]):
        if k==2:a.pull[:]=.0
        assert not entry(tag+'-p'+str(k)).exists()
        a.relax(n,chair(0),step=dt,sub=c,drag=d,depth=.0069,
              floor=.00314,friction=1.16,selfgap=.0092,skip=.0192,maximum=.00263,verbose=True)
        a.save(entry(tag+'-p'+str(k)))
        if inspect(a)and not force:return a
    return a
