"""A rick of small ash splits. X and Y hold the constant bearing polygon.

Find the origin on the line of the pith in the middle of the log. One
flat split face is in Y=0 and both sawn ends are equally far along Z.
Keep a common transverse hull and a common length at each reduction.
"""
from math import pi,sin,cos
import numpy as np
from mesh import Mesh,V,unit,tint,rgb,X,Y,Z
import hearthgrain as g
from functools import lru_cache

NAME=g.KEY
@lru_cache
def section(i):
    d,a,w,_=g.SECTIONS[i]
    # Each line from pith to corner is also a contact plane. A mild
    # eccentricity lifts one shoulder of the outer sweep of bark.
    n=[5,6,7][i]
    u=np.arange(n+1,dtype=float)/n
    theta=a*(u+.0145*np.sin(7.58*u-.796*i)*np.sin(pi*u))
    r=d*(1.+.0382*np.sin(u*4.991+.363*i)*np.sin(pi*u))
    result=np.stack((r*np.cos(theta),r*np.sin(theta)),axis=1)
    xy=np.vstack([np.zeros((1,2)),result])
    edges=np.roll(xy,-1,axis=0)-xy
    dx,dy=edges.T
    assert np.all(dx*np.roll(dy,-1)>dy*np.roll(dx,-1))
    return xy
@lru_cache
def wedge(i):
    xy=section(i)
    f=xy[1:-1];q=xy[2:]
    a=f[:,0]*q[:,1]-f[:,1]*q[:,0]
    return ((f+q)*a[:,None]).sum(0)/(3.*a.sum())
def barkline(i):
    xy=section(i)[1:]
    return np.r_[.0,np.arctan2(xy[:,1],xy[:,0])/g.SECTIONS[i][1]]
def marks(i,level):
    # Inset the ends and knock back the bark at the saw mark. The
    # occasional long bevel is a split fibre that came off with it.
    p=section(i)
    c=wedge(i)
    n=len(p)
    d,a,w,_=g.SECTIONS[i]
    h=w/2
    acc=[]
    for sgn in (-1.,1.):
        u=np.arange(n)
        cove=np.maximum(.0,np.cos(1.734*u-.767*i+sgn*.783))**2
        dip=(3.112+3.679*cove)*sgn
        if level==0:
            point=c+(p-c)*(.9612-.0116*cove[:,None])
            acc.append(np.column_stack([point,h*sgn-.61*(cove-cove.min())*sgn]))
            acc.append(np.column_stack([p,h*sgn-dip]))
        else:acc.append(np.column_stack([p,np.full(n,h*sgn)]))
    if level==0:acc[-2:]=acc[-2:][::-1]
    return np.array(acc)
def billet(i=0,level=0):
    m=g.blank(i,level)if level<2 else Mesh(rough=.759)
    xy=section(i)
    n=len(xy)
    d,a,w,_=g.SECTIONS[i]
    ends=marks(i,level)
    line=barkline(i)
    scale=g.size(level)/512.
    wood=['f1d2a1','ebc695','eec994'][i]
    skin=['866754','76604f','856f5a'][i]
    for side,row in enumerate([ends[-1],ends[0]]):
        pts=row*.001
        uv=scale*(V(128.+256.*side,g.HUB)+row[:,:2]*V(g.ZOOM,-g.ZOOM))
        col=[tint(wood if level==2 else 'fffaf1',.939+.048*cos(2.791*j+i+side))for j in range(n)]
        m.face(pts,col,Z*(1.-2*side),uv=uv)
    for s,(rear,front)in enumerate(zip(ends,ends[1:])):
        cut=len(ends)==4 and s!=1
        for j in range(n):
            k=(j+1)%n
            bark=j not in (0,n-1)
            p=[rear[j],rear[k],front[k],front[j]]
            def ink(b,t,r):
                # Split strips include the full width before bark.
                u=g.LEFT+(g.RIGHT-g.LEFT)*(.5+b[2]/w)
                if bark:v=g.BARK[0]+(g.BARK[1]-g.BARK[0])*line[t]
                else:
                    lo,hi=g.CUTS[int(j!=0)]
                    v=lo+(hi-lo)*(t!=0)
                col=(skin if bark else wood)if level==2 else 'ffffff'
                bright=.937+.057*cos(t*4.07+i*.58+r*.574)
                if cut:
                    bright*=.866 if bark else .922
                    if bark:col='e6c495'
                return scale*V(u,v),tint(col,bright)
            uv,c=zip(*(ink(b,t,r)for b,t,r in zip(p,[j,k,k,j],[s,s,s+1,s+1])))
            m.face(np.array(p)*.001,c,uv=uv,smooth=None if cut or not bark else 'rind')
    return m

FACES=['Quarter','Third','Half']
def state(i,l):
    return ['','third-','half-'][i]+['near','room','distant'][l]
def make(add):
    extra=[]
    for i,face in enumerate(FACES):
        for l,distance in enumerate(['Close','Room','Distance']):
            if not i and not l:continue
            sid=state(i,l)
            extra.append((sid,face+' at '+distance.lower()+' range',
                ['Pale split, raised bark and two cut ends.','Grain and branch marks on a straight cut.','The same bearings picked out in vertex colour.'][l],
                lambda i=i,l=l:billet(i,l)))
    add('split-ash','Split ash','Materials',
        'wood log firewood fire split winter fireplace fuel bark billet grain tree stack rick woodpile saw',
        'Three ash splits, 418, 433 and 392 mm long along Z. One cut face sits flat in Y. The pivot is halfway along the pith. Each distance keeps the support polygon.',
        billet,(29.,36.),summary='A branch leaves a knot in the split face. Rings run into the sawn ends. A rough strip of bark stays on each of three cuts.',
        states=extra,base=(state(0,0),'Quarter at close range'))
