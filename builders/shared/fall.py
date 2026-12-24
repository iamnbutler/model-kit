"""Wash linen for the short cane chair. Follow the curved length of the
mattress in pattern space, turn once over the head, leave the wings
around the low front stretcher free to hang. One continuous cut."""
from tailoring import *
from squab import path,HEAD,TOE,FOLD,KNUCKLE,ID,PAD_ID
from steamer import LEVEL,part
from pavers import ramp
from scipy.interpolate import CubicSpline
from support import geometry
from porch_check import meet,bounds,mm
from clothcheck import check
from dataclasses import dataclass
from functools import lru_cache
from copy import deepcopy
def sheet(s):
    p,t,n=path(s)
    fold=1.-ramp(abs(s),.0,.153)
    h=.0985-.017*fold-.014*ramp(s,.582,.858)+.0068*ramp(-s,.052,.363)
    return p+(h+.015)*n
@lru_cache
def walk():
    guide=np.array([sheet(s)for s in np.linspace(HEAD,TOE,987)])
    more=np.array([[-.848,.635,.0],[-.838,.704,.0],[-.831,.756,.0],[-.812,.788,.0],
                   [-.778,.808,.0],[-.751,.814,.0]])
    xx=np.vstack([more,guide])
    p=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(xx,axis=0),axis=1))]
    i=np.argmin(abs(xx[:,0]))
    p=p+xx[i,0]-p[i]
    return CubicSpline(p,xx),p[0],p[-1]
def obstacles(l=0):
    return np.vstack([geometry(part(key,state=LEVEL[l]))for key in (ID,PAD_ID)])
@dataclass(frozen=True)
class Bolt:
    pitch:float=.0157
    ease:float=.061
    inline:float=.292
    far:float=.462
    near:float=.628
    start:float=.124
    lap:float=.042
    nonuniform:float=.051
    def cut(self):
        stroke,left,end=walk()
        right=end+self.lap
        x=right-left;y=self.near+self.far
        a=Cut(x,y,round(x/self.pitch),round(y/self.pitch),bend=.317,shear=.414)
        a.ref+=.5*V(left+right,.0,self.near-self.far)
        u,_,v=a.ref.T
        a.layout((u>self.start)|(abs(v)<=self.inline))
        a.cutline=a.ref.copy()
        a.ref[:,0]+=self.ease*np.maximum(0.,u-self.start)
        for edge,rest in a.links:
            rest[:,0]=np.linalg.norm(a.ref[edge[:,0]]-a.ref[edge[:,1]],axis=1)
        a.boundary()
        return a
    def opened(self,a):
        u,_,v=a.cutline.T
        follow,_,end=walk()
        skew=self.nonuniform*ramp(u,.121,.303)
        z=v-(.664+np.cos(12.*u-.917))*skew
        coast=.284
        s=np.maximum(abs(z)-coast,.0)
        e=np.maximum(u-end,0.)
        d=np.hypot(s,e)
        r=s*np.sign(z)/np.maximum(1.e-9,d)
        b=e/np.maximum(1.e-9,d)
        arc=d*.943
        rad=.060
        phase=np.minimum(arc/rad,pi*.5)
        pleat=ramp(arc,.051,.29)
        ripple=(.023*np.sin(31*u+8*z)+.011*np.cos(19.*u-2.7*z)+
              .014*np.cos(52.*u+5*z+np.cos(14*u))+.003*np.sin(97*u+23*z))
        floor=np.maximum(0.,arc-pi*.5*rad)
        w=rad*np.sin(phase)+pleat*ripple+.053*floor
        outward=np.minimum(.087/(abs(r)+.0001),.042/(b+.0001))*ramp(arc,.051,.149)
        w=.5*(outward+w+np.hypot(w-outward,.006))
        down=rad*(1-np.cos(phase))+floor
        q=np.minimum(u,end)+.0033*np.sin(36*u+9*z+.882)+.0042*np.sin(3.4*u-27*z)
        along=follow(q,1);normal=np.cross(Z,along)
        normal/=np.maximum(1.e-9,np.linalg.norm(normal,axis=1,keepdims=True))
        x=follow(q)+np.clip(z,-coast,coast)[:,None]*Z
        wave=.0024*np.cos(42.*u+19*z+.713*np.sin(15*u))+.0038*np.cos(27*u-9*z)+.0016*np.cos(56*z+11*u)
        x+=normal*wave[:,None]
        x[:,2]+=w*r
        x[:,0]+=w*b+.011*pleat*np.sin(13.*u-9*z)
        x[:,0]+=.754*e*ramp(s,.083,.221)
        x[:,1]-=down
        # Feed the free corner outward if it will meet the deck.
        x[:,2]+=np.sign(z)*np.maximum(.024-x[:,1],.0)
        x[:,1]=np.maximum(x[:,1],.004)
        return x
    def startshape(self):
        a=self.cut()
        u,_,v=a.cutline.T
        a.p=self.opened(a)
        a.pin((abs(v)<.26)&a.mask,k=.00071)
        for x in [-.985,-.651,-.295,-.077,.14,.275,.374,.453]:
            a.pin((abs(u-x)<=self.pitch*.614)&(abs(v)<.273)&a.mask,k=.014)
        a.pin((abs(v)>.39)&a.mask,k=.00053)
        a.pin((u<walk()[1]+.061)&a.mask,k=.013)
        a.pin((u>walk()[2]-.011)&(abs(v)<.21)&a.mask,k=.0071)
        return a
def state(a,t,tag):
    q=a.p[a.f]
    b=meet(q,t)
    h=check(q,.0000011)
    print(tag,len(q),len(b),'hits',len(h),'folds',mm(bounds(q),1).ravel(),flush=True)
    if len(b):print('hit range',mm(bounds(b[:,None]),1).ravel())
    if len(h):print('fold range',mm(bounds(np.array([p for _,_,p in h])[:,None]),1).ravel())
    return b,h
def dest(tag):return CACHE/('bonnet-'+tag+'.npz')
def settle(tag,plan=Bolt(),frames=((35,.0025,8),(79,.00245,9),(64,.00191,12)),force=False):
    a=plan.startshape()
    t=obstacles()
    print('length',walk()[1:],a.index.shape,len(a.edge),len(a.corner),flush=True)
    b,h=state(a,t,'pinned')
    if (len(b) or len(h))and not force:return a
    for i,(n,step,sub)in enumerate(frames):
        target=dest(tag+'-'+str(i))
        assert not target.exists(),target
        a.relax(n,t,step=step,sub=sub,friction=.521,drag=.875,floor=.0029,
                depth=.0052,selfgap=.0094,skip=.021,maximum=.00231,verbose=True)
        state(a,t,str(i))
        a.save(target)
    return a
def saved(tag,plan=Bolt()):
    a=plan.cut()
    with np.load(dest(tag))as stash:
        assert np.array_equal(a.ref,stash['ref'])and np.array_equal(a.f,stash['f'])
        a.p=stash['p']
    return a
