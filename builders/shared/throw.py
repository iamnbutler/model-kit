"""Washable cover on the rolled chaise. Cut two notches for the arms.
Shape a soft return at the head, leave the seat wing free to gather in
vertical folds and let the free corner rest against the floor.
"""
from tailoring import *
from ticking import along,FRONT,DECK,PADTOP,BACKREST,KNEE
from pavers import ramp
from flax import cloth
from support import surface
from clothcheck import check
from fit import collide
from scipy.interpolate import CubicSpline

TURN=-.106
def cut(pitch=.0175,fullness=.061):
    x0,x1=-1.221,1.046
    v0,v1=-.566,.854
    nx=round((x1-x0)/pitch)
    ny=round((v1-v0)/pitch)
    a=Cut(x1-x0,v1-v0,nx,ny,bend=.285,shear=.485)
    a.ref+=.5*V(x1+x0,0,v1+v0)
    x,_,z=a.ref.T
    ok=(x>=TURN)|(abs(z)<.342)
    a.layout(ok)
    # Ease a little extra into the skirt at the foot. Keep the original
    # coordinates for laying out the chair, the eased ones for the cloth.
    a.ref[:,0]+=fullness*np.maximum(0.,x-TURN)
    for ij,rest in a.links:
        rest[:,0]=np.linalg.norm(a.ref[ij[:,0]]-a.ref[ij[:,1]],axis=1)
    a.fullness=fullness
    a.boundary()
    return a

def crown(a,spare=.0115):
    x,_,z=a.ref.T
    t=np.linspace(-BACKREST,FRONT,602)
    profile=[]
    for v in t:
        p,u,n=along(v)
        thickness=PADTOP-.015*(1-ramp(abs(v),.01,.198))
        profile.append(p+(thickness+spare)*n)
    q=np.array(profile)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    lengths+=q[-1,0]-lengths[-1]
    # Turn back over the top rail. Continue the return beyond the cushion.
    start=q[0]
    extra=np.array([[-.932,.816],[-.934,.872],[-.918,.911],[-.867,.954],[-.833,.967],[-.815,.968]])
    more=np.c_[extra,np.zeros(len(extra))]
    d=np.linalg.norm(np.diff(np.vstack([more,start]),axis=0),axis=1)
    u=np.r_[lengths[0]-np.cumsum(d[::-1])[::-1],lengths]
    return CubicSpline(u,np.vstack([more,q]))

def pressed(a):
    x,_,z=a.ref.T
    x=x-(a.fullness/(1.+a.fullness))*np.maximum(0.,x-TURN)
    # The sitter has drawn the middle of the throw toward the other
    # side at the knee. Let the two corners fall almost to the floor.
    shift=-.158*np.exp(-((x-.354)/.251)**2)+.038*np.sin(x*13+.3)
    shift*=ramp(x,-.141,.261)
    z=z+shift
    r=np.maximum(abs(z)-.345,0.)
    h=np.maximum(x-.865,0.)
    rad=np.hypot(r,h)
    sine=np.sign(z)*r/np.maximum(rad,1e-8)
    cosine=h/np.maximum(rad,1e-8)
    # Change position gradually along the length so the lower hem lies
    # above the boards at the arm and gathers toward the farther corner.
    drip=.045*np.cos(x*9.81+1.28*z)+.03*np.cos(13.4*x)-.027*np.sin(6.74*x)
    arc=rad*.875+.144*drip*ramp(rad,.08,.42)
    rr=.076
    phase=np.minimum(arc/rr,pi*.5)
    lower=np.maximum(0.,arc-pi*.5*rr)
    # Pleats are strongest at the lower hem. The last small fold can settle
    # on the boards without ever starting on the wrong side of them.
    belly=.028*np.cos(36*x+z*3.+1.3*np.cos(10*x))+.011*np.sin(59*x+z*3.6)+.019*np.sin(21.5*x+sin(.94))
    belly+=.006*np.cos(77*z+12*x+np.cos(x*18))
    gather=ramp(rad,.036,.33)
    floor=.323
    width=rr*np.sin(phase)+gather*belly+lower*.049+.041*ramp(lower,floor-.029,floor+.046)
    minimum=np.minimum(.066/(cosine+.001),.08/(abs(sine)+.001))
    # Keep the initial fold outside the rattan and the two foot posts.
    w=minimum*ramp(rad,.026,.141)
    width=.5*(width+w+np.hypot(width-w,.0034))
    down=rr*(1-np.cos(phase))+np.minimum(lower,floor)
    # Feed about two centimetres along the head so it settles into soft
    # horizontal pulls against the rail.
    station=np.minimum(x,.865)
    station+=.0038*np.sin(34*x+z*5.)+.0034*np.cos(z*21.77+x*2.18)
    surface=crown(a)
    path=surface(station)
    tangent=surface(station,1)
    n=np.cross(Z,tangent)
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    q=path+np.clip(z,-.345,.345)[:,None]*Z
    wave=.0038*np.sin(18.8*x+6*z+np.cos(31*z))+.0022*np.sin(z*38.41-15*x)
    wave+=.0025*np.sin(x*53+z*18.8+np.cos(8*x))
    q+=n*wave[:,None]
    q[:,0]+=width*cosine+.008*gather*np.cos(17*x+3*z)
    q[:,2]+=width*sine
    # At the lower corner turn the spare cloth outward instead of
    # drawing a whole arc of it into a single point on the ground.
    q[:,0]+=(.831*h+.041*ramp(x,.711,1.04))*ramp(r,.125,.361)
    q[:,2]+=.068*sine*ramp(h,.022,.159)*ramp(r,.107,.224)
    q[:,1]-=down
    q[:,1]=np.maximum(.0042,q[:,1])
    return q
def seed(a):
    q=pressed(a)
    a.p=q.copy()
    x,_,z=a.ref.T
    t=(abs(z)<.266)&(x<.82)
    a.pin(t,k=.00044)
    # Four pulls across the free side. The cloth is loose between them.
    u=x-(a.fullness/(1.+a.fullness))*np.maximum(0.,x-TURN)
    for k in [.093,.301,.509,.756,.92]:
        ids=np.flatnonzero((abs(u-k)<.017)&(abs(z)<.39))
        a.pin(ids,k=.0114)
    w=(u>-.053)&(u<.941)&(abs(z)>.44)&(abs(z)<.59)
    a.pin(w,k=.0012)
    # A tucked fold just behind the top and one beneath the pillow.
    for anchor in [-1.17,-.37,.27,.779]:
        row=np.argmin(abs(x[a.index[0]]-anchor))
        ids=a.index[:,row]
        a.pin(ids[abs(z[ids])<.274],k=.034)
    return a

def obstacle():
    return np.vstack([surface('caned-chaise'),surface('ticking-pad')])
def cache(tag):return CACHE/('throw-'+tag+'.npz')
def bake(tag='third',pitch=.018):
    a=seed(cut(pitch))
    print('cut',a.index.shape,a.f.shape,len(a.edge),len(a.corner),flush=True)
    t=obstacle()
    def log(s):
        p=a.p[a.f]
        print(s, 'contacts',len(collide(p,t)),'nonlocal',len(check(p)),'min',p.min(axis=(0,1)).round(4),'max',p.max(axis=(0,1)).round(4),flush=True)
    log('seed')
    a.save(cache(tag+'-seed'))
    for i,(frames,step,sub) in enumerate([(45,.00251,8),(86,.00249,9),(73,.00181,12)]):
        a.relax(frames,t,step=step,sub=sub,friction=.488,drag=.849,floor=.0035,depth=.0057,
                selfgap=.0091,skip=.021,maximum=.00261,verbose=True)
        log(i)
        a.save(cache(tag+'-'+str(i)))
    print(cache(tag+'-2'))
    return a
