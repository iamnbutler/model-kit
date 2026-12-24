from armthrow import *
from facing import smoothing,finish
def layer(a,lev):
    x,y,z=a.p.T.copy()
    y=np.maximum(.00047,y-.00246*(1.-ramp(y,.004,.041)))
    if lev==1:
        y+=.0122*ramp(x,-.024,.043)*ramp(y,.284,.416)
    if lev==2:
        y+=ramp(y,.232,.414)*(.015+.021*ramp(x,-.106,.042))
        z+=.029*ramp(x,-.23,-.066)*ramp(z,.271,.371)*(1-ramp(z,.536,.715))
    a.p=np.column_stack((x,y,z))

def lay(lev=0,study='bias-2',verbose=False):
    if not file(study).exists():
        from rumpled import pool
        pool('bias')
    a=restore(study)
    # Smooth out the temporary sharp kinks in the terry pile before the
    # corners are simplified. Keep the leading edge on the ground.
    a.smooth(.513)
    layer(a,lev)
    if verbose:test(a,lev)
    faces=a.fit([1390,454,143][lev],crease=.00633,hem=.816)
    f,bad=refine(a,faces,chair(lev),verbose=verbose,threshold=.107)
    if verbose:
        print(len(f),'bad', list(map(len,bad)))
        t=a.p[f]
        if len(bad[1]):
            for p in ready(lev):
                x=collide(t,geometry(p))
                if len(x):print(p['id'],len(x),'min',x.min(0).round(4),'max',x.max(0).round(4))
    return a,f,bad
