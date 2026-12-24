"""The same 646 by 1430 mm cloth, cast on a floor. Two places at the edge
are turned up. Keep a broad low basin in the middle a foot can find.
"""
from bathprint import *
from armthrow import bolt,file,restore
from sewcheck import *
def fall():
    a=bolt()
    u,v=a.ref[:,[0,2]].T
    # Allow two corners to come closer together. One is pulled toward
    # the shoulder of the next, so the piling is genuinely asymmetric.
    t=ramp(v,-.49,.677)
    rumple=ramp(abs(v-.083),.112,.481)
    s=.913-.133*t+.031*np.sin(9*v+3.1*u)
    x=u*s+.052*np.sin(4.131*v+.12)*rumple+.022*np.sin(u*7.15+v*5.31)
    z=v*.799+.053*np.sin(4.4*v-.075)-.056*np.cos(9.14*u-1.19*v)*t
    y=.012+.013*np.sin(29*u+2*v)+.005*np.cos(32*v+7*u)
    y+=rumple*(.041+.032*np.sin(21*v+3*u+.613*np.cos(17*u))+.017*np.cos(22*u-31*v)+.007*np.sin(58*v+18*u))
    a.p=np.column_stack([x,np.maximum(y,.006),z])
    edge=(abs(v)>.677)&(abs(u)<.249)
    at=a.p[edge].copy()
    at[:,1]=.0044
    a.pin(edge,at,k=.103)
    for i,(steps,dt,sub) in enumerate([(89,.0031,8),(51,.00245,12),(87,.00162,15)]):
        if i==1:a.pull[:]=0.
        a.relax(steps,step=dt,sub=sub,drag=.896,floor=.0037,selfgap=.0098,skip=.021,
                maximum=.00208,friction=.887,verbose=True)
    a.save(file('cast'))
    return a
def low(lev=0,plain=False):
    a=restore('cast') if file('cast').exists() else fall()
    a.smooth(.516)
    x,y,z=a.p.T
    # Keep a slight pile above the board. A lifted inner surface
    # prevents coplanar artefacts in the valleys between creases.
    y-=.00283*(1.-ramp(y,.0035,.032))
    f=a.fit([747,303,96][lev],crease=.0055)
    f,bad=refine(a,f,(),threshold=.163)
    assert not any(len(x) for x in bad)
    checkarea(a,f,True)
    return cloth_mesh(a,f,lev,not plain)

def fresh(level=0,plain=False):
    a=bolt(4,6)
    a.p[:,1]=.00132+.00214*np.sin(a.uv[:,0]*pi)*np.cos(a.uv[:,1]*pi)*.57
    return cloth_mesh(a,a.f,level,not plain)
def make(add):
    add('sprig-towel','Indigo bath sheet','Textiles','towel bath blue cotton flower sprig fabric beach pool terry laundry floor',
        'A full-size bath sheet dropped on the floor. Fine stripes run under the double hem. Centre of the flat cut above the floor origin, long edge along Z.',
        low,(33,44),base=('dropped','On the boards'),states=[
            ('fresh','Spread flat','With the flowered face upward. A 646 by 1430 mm cut.',lambda:fresh()),
            ('reverse','On its reverse','Spread with a deep blue back and a lighter end stripe.',lambda:fresh(0,True)),
            ('room','Room','The fallen towel with a smaller repeat and broader folds.',lambda:low(1)),
            ('distant','Distant','The pale flower pattern can still be read from the other side of a room.',lambda:low(2))])
