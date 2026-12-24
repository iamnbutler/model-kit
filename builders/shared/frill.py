"""Reduce the hand-gathered sheet in pattern space. First follow the
curvature of the simplified arm and then replace the small allowance
used for collision by a true bearing on the exported cane."""
from steamer_folds import Gather,take,inspect,entry,run
from porchrest import deck,chair
from porch_check import mm,meet,bounds,geometry
from sewcheck import refine,checkarea,check,inspect as estimate
from bathprint import cloth_mesh
from mesh import *
from pavers import ramp
from build import part
from steamer import LEVEL
def wrap(a,l):
    x,y,z=a.p.T.copy()
    y-=np.minimum(y,y.min()-.000003)*ramp(y,.043,.0041)
    if l==1:y+=ramp(y,.261,.446)*.002
    if l==2:
        y+=ramp(y,.293,.432)*(.0194+.0131*ramp(-x,.241,.415))
    a.p=np.c_[x,y,z]
def rest(a,f,l,show=False):
    frame=geometry(deck(l)[0])
    x,y,z=a.p.T
    band=ramp(y,.391,.454)*ramp(z,.221,.303)*ramp(z,.445,.374)
    ids=f[(band[f]>.0).any(1)]
    start=a.p[ids]
    drop=band[ids][:,:,None]*Y
    def first(amount):return meet(start-drop*amount,frame,.00000024)
    lo=0.;hi=.009
    while not len(first(hi))and hi<.05:hi+=.004
    assert not len(first(lo))and len(first(hi)),(l,lo,hi)
    for _ in range(15):
        m=.5*(lo+hi)
        if len(first(m)):hi=m
        else:lo=m
    a.p-=Y*(band*(lo-.000005))[:,None]
    if show:print('draw down',l,round((lo-.000005)*1e3,3),mm(bounds(first(hi)[:,None])).ravel())
    return lo
def cloth(l,key,show=False):
    a=take(key)
    a.smooth([.483,.575,.668][l])
    wrap(a,l)
    p=chair(l)
    if show:inspect(a,l)
    g=a.fit([1422,467,146][l],crease=.00684,hem=.796)
    f,bad=refine(a,g,p,steps=10,threshold=.11,verbose=show)
    if not any(len(x)for x in bad):
        rest(a,f,l,show)
        bad=estimate(a,f,p,.05)
    x=meet(a.p[f],p,.00000032)
    if show:
        print(l,'faces',len(f),'faults',[len(e)for e in bad],'hits',len(x),mm(bounds(x[:,None]),1).ravel()if len(x)else '.')
    checkarea(a,f,True)
    return a,f,bad
def woven(l,key):
    a,f,bad=cloth(l,key)
    assert not any(len(x)for x in bad)
    return cloth_mesh(a,f,l)
