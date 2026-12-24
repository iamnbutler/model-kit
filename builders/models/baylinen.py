"""Laundered summer cover. An integral wool-grey line follows the
dropped hem. Reseat each level on the actual corded mattress."""
from fall import Bolt,walk,dest,settle,saved,obstacles
from steamer import ANCHOR,PAD,UP,ID,LEVEL,part
from squab import PAD_ID
from mesh import *
from facing import Fabric,Layout,rumple,finish,bake,ramp
from sewcheck import refine,checkarea,inspect
from porch_check import meet,bounds,mm
from support import first,geometry
from scipy.ndimage import gaussian_filter,binary_dilation
from scipy.optimize import brentq
LINEN='porch-linen'
NAME='steamer01'
BOLT=Bolt()
def source(plan=BOLT,name=NAME):
    key=name+'-2'
    if not dest(key).exists():settle(name,plan)
    return saved(key,plan)
def relax(a,l):
    # Edge-preserving steam before the three cuts. Do not blur
    # inactive vertices onto the cut adjacent to the two arm notches.
    b=a.p[a.index]
    good=~binary_dilation(~a.mask[a.index],iterations=3).ravel()
    q=np.pad(b,((4,4),(4,4),(0,0)),mode='reflect',reflect_type='odd')
    s=[.456,.617,.785][l]
    n=gaussian_filter(q,(s,s,0))[4:-4,4:-4].reshape(-1,3)
    a.p[good]=n[good]
    a.p[:,1]=np.maximum(a.p[:,1]-.0029*(1.-ramp(a.p[:,1],.004,.036)),0.)
    # Allow for the change in the arm radius between the three meshes.
    if l:
        x,y,z=a.p.T
        offset=ramp(y,.117,.252)*ramp(abs(z),.335,.24)
        a.p+=offset[:,None]*Y*[.0,.0012,.0038][l]
    return a
def bearing(a,f,pad,rear=False,fit=True):
    Q=np.column_stack([Z,PAD,UP]) if rear else np.eye(3)
    low,high=(.223,.502) if rear else(.114,.618)
    x,y,z=((a.p-ANCHOR)@Q).T
    along=z if rear else x
    width=abs(x if rear else z)
    k=ramp(along,low-.034,low+.032)*ramp(along,high+.034,high-.052)*ramp(width,.233,.153)
    k*=ramp(y,.18,.131)*ramp(y,.047,.084)
    ids=(k[f]>.0).any(1)
    base=a.p[f[ids]]
    bulge=k[f[ids]]
    seat=(pad-ANCHOR)@Q
    yy=seat[:,:,1]
    along0=seat[:,:,2 if rear else 0]
    area=seat[(along0.max(1)>low-.145)&(along0.min(1)<high+.135)&(yy.min(1)<.159)]
    faced=(base-ANCHOR)@Q
    def air(amount):return first(area,faced+Y*(bulge*amount)[:,:,None])[0]+.000006
    if fit:
        if not air(-.025)>0>air(.011):print('fit',rear,air(-.025),air(.011),first(area,faced))
        value=brentq(air,-.025,.011,xtol=.00000015)
        a.p+=Q[:,1]*(value*k)[:,None]
        return value
    gap,pt=first(area,faced)
    return gap,pt@Q.T+ANCHOR
def bed(l=0,report=False,plan=BOLT,name=NAME):
    a=relax(source(plan,name),l)
    t=obstacles(l)
    def near(p):
        return np.argmin(np.where(a.mask,np.linalg.norm(a.p-p,axis=1),4.))
    pts=[ANCHOR+.111*PAD+UP*z+Z*v for z,v in [(.313,-.084),(.388,.061)]]
    pts.extend([V(-.179,.285,.051),V(.098,.287,-.084),V(-.742,.814,.086),V(.423,.231,.248)])
    f0=a.fit([1444,491,156][l],[near(p)for p in pts],crease=.0047)
    g,bad=refine(a,f0,t,verbose=report,threshold=.18)
    if report:print('remaining',[len(v)for v in bad])
    pad=geometry(part(PAD_ID,state=LEVEL[l]))
    for rear in (False,True):
        step=bearing(a,g,pad,rear,True)
        gap,h=bearing(a,g,pad,rear,False)
        if report:print('rear' if rear else 'seat',round(step*1.e3,3),round(gap*1.e6,2),mm(h))
    checkarea(a,g,True)
    bad=inspect(a,g,t,.005)
    if report:
        h=meet(a.p[g],t)
        print('after',len(g),[len(v)for v in bad],len(h),mm(bounds(h[:,None])).ravel() if len(h)else '.')
    return a,g,bad
def pigment(sheet,pattern):
    x,y=sheet.x,sheet.y
    shade=rumple(x,y,.73,371)*sheet.seam(pattern,.017)
    pigment=rgb('e9d9bf')*shade[:,:,None]
    # Two inlaid warp lines cross the top and the returned end.
    d,r=sheet.distances(pattern)
    for v,k,w in [(.0115,.00087,.42),(.015,.00066,.34),(.0205,.00106,.156)]:
        aa=np.exp(-((d-v)/k)**2)*(.929+.071*np.sin(r*541))
        pigment=mix(pigment,rgb('8e806a')*shade[:,:,None],(w*aa)[:,:,None])
    return pigment
def cover(l=0):
    a,g,bad=bed(l)
    assert not any(len(v)for v in bad)
    uv=a.ref[:,[0,2]]
    if l==2:return finish(Mesh(both=True,rough=.864),a,g,uv,np.tile(rgb('e9d9bf'),(len(uv),1)),.38)
    b=Layout(uv,pitch=.00271)
    image,scale=bake(l,b,pigment(b,a.border),29)
    m=Fabric(image,b.pitch,l,.93,rough=.844,ao=.056)
    return finish(m,a,g,b.uv*scale,np.tile(rgb('ffffff'),(len(uv),1)),[.497,.436][l])
def loose(l):
    return [part(k,state=LEVEL[l])for k in (ID,PAD_ID,LINEN)]
def make(add):
    add(LINEN,'Linen over a steamer chair','Textiles',
          'throw cover linen woven ecru cream washed chair veranda steamer folds',
          'A washed cream cover cut around the arms, drawn over the head and gathered at the knee. Two thin lines inside a turned hem. Fits the corded steamer cushion and cane frame at their shared floor pivot.',
          cover,(37,19),base=('near','Washed linen'),states=[
             ('room','Room','A reduced cut with the same return and skirt.',lambda:cover(1)),
             ('distant','Distant','Broad falls and hem.',lambda:cover(2))],
          summary='Simulated over the real frame and upholstery before reduction. Each cut is one continuous piece. No run-time cloth.')
