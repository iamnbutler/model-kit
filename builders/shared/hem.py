"""Steam the very last corner outward before cutting the levels. Carry
creases almost to the seam, while keeping the support points locked.
"""
from throw import *
from sewcheck import *

def get(k,pitch=.018):
    a=seed(cut(pitch))
    q=np.load(cache(k))
    assert np.array_equal(a.f,q['f']) and np.allclose(q['ref'],a.ref)
    a.p=q['p']
    return a

def both(level):
    k=['',':room',':distant'][level]
    return np.vstack([surface(key+k) for key in ['caned-chaise','ticking-pad']])

def iron(a,amt=1.):
    u,h,v=a.ref.T
    b=a.p[a.index]
    q=np.pad(b,((7,7),(7,7),(0,0)),mode='reflect',reflect_type='odd')
    soft=gaussian_filter(q,(1.48,1.48,0))[7:-7,7:-7].reshape(-1,3)
    w=ramp(u,1.019,1.095)*ramp(v,.716,.814)
    a.p+=(soft-a.p)*w[:,None]*amt
    a.p[:,1]=np.maximum(.00158,a.p[:,1])
    return a
def drape(level,verbose=False):
    a=get('fourth-2')
    iron(a)
    # Even out the short creases after releasing tension at the notches.
    z=a.p[a.index]
    q=np.pad(z,((4,4),(4,4),(0,0)),mode='reflect',reflect_type='odd')
    smooth=gaussian_filter(q,(.514,.514,0))[4:-4,4:-4].reshape(-1,3)
    active=~binary_dilation(~a.mask[a.index],iterations=2).ravel()
    a.p[active]=smooth[active]
    if level:
        # Bring the lining clear of the simpler bent support. This
        # displacement vanishes where the curtain approaches the floor.
        x,y,z=a.p.T
        t=ramp(y,.286,.391)
        near=1-ramp(abs(z),.27,.372)
        a.p+=t[:,None]*Y*[0.,.00082,.0038][level]
    f=a.fit([1875,532,161][level],crease=.005)
    g,bad=refine(a,f,both(level),verbose=verbose,threshold=.19)
    if verbose:
        print('errors',bad)
        q=a.p[g]
        normal=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        normal/=np.linalg.norm(normal,axis=1,keepdims=True)
        dot=(a.normals()[g]*normal[:,None]).sum(2)
        print('normal check',np.round(np.percentile(dot,[0,.05,.5,1,10]),4))
    return a,g,bad
