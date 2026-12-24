"""Beads growing at the ceiling and falling onto the same point.
Motion stays separate from the dishes so lengths and heights can change.
A single connected drop is enough even during the rebound.
"""
from echowater import *
from layout import cluster
TOP=HEIGHT-.002
RAD=.0042
def bead(l=0):
    m=Finishes(clear('Bead',ior=1.333,amount=.909,thickness=.0054,
                colour=(.713,.956,.941),depth=.022,polish=.039))
    coords=[(0.,-4.2,'c2dfdd'),(2.91,-3.06,'d0edeb'),(4.2,-.14,'daf9fc'),
        (3.96,1.516,'f4fffe'),(2.892,3.27,'e5fffb'),(0.,4.2,'eefdf6')]
    pressing(m,coords if not l else [coords[k] for k in (0,2,5)],9 if not l else 6)
    return m
def flight(i):
    # Reference is the impact point. Grow until gravity pulls the
    # bottom free. At release the top is on the damp plaster.
    h=TOP-LEVEL[i]
    sy=1.49
    free=h-sy*RAD
    s=math.sqrt(2*(free-RAD)/G)
    return free,s,h
def hits(i):
    a,b,h=flight(i)
    # The first sample is in the tail of the previous drop's rebound.
    # Use small, finite scales while the bead is folded into the
    # meniscus. Degenerate zero-scale transforms are never necessary.
    def key(t,y,sx,sy):
        return [float(t),0.,float(y),0.,float(sx),float(sy),float(sx)]
    times=moments(i)
    beat=PERIOD/COUNTS[i]
    first=FIRST[i]
    delay=beat-b-.248
    def grow(age):
        x=np.clip(age/delay,0.,1.)
        s=.018+.982*x**.47
        aspect=1.+.49*x**3
        y=h-RAD*s*aspect
        return y,s*aspect**-.5,s*aspect
    keys=[]
    for t in np.r_[times[0]-beat,times,times[-1]+beat]:
        release=t-b
        for r in np.linspace(0.,1.,12,endpoint=False):
            keys.append(key(release-delay*(1.-r),*grow(r*delay)))
        for dt in np.linspace(0.,b,68):
            aspect=1.+.49*math.exp(-dt*31.)*math.cos(dt*63.)
            if dt==b:aspect=1.
            keys.append(key(release+dt,a-G*dt*dt*.5,aspect**-.5,aspect))
        # Impact, cavity and pinched rebound. A small part of the
        # liquid comes up again on the following crest.
        for dt,y,sx,sy in [
             (.0014,-.0027,1.04,.52),(.0041,-.0068,.21,.26),(.018,-.009,.02,.02),
             (.041,-.015,.003,.003),(.079,-.007,.003,.003),(.111,-.001,.08,.11),
             (.123,.0026,.681,1.196),(.132,.0066,.563,.941),(.144,.0112,.558,.603),
             (.157,.0147,.542,.581),(.171,.0166,.57,.59),(.183,.0168,.59,.57),
             (.20,.0146,.57,.59),(.217,.0097,.558,.594),(.231,.0034,.565,.59),
             (.238,.0003,.47,.42),(.243,-.0024,.1,.14),(.246,-.002,.001,.001),
             (.2478,h,.001,.001)]:
            keys.append(key(t+dt,y,sx,sy))
    keys=np.array(keys)
    assert (np.diff(keys[:,0])>0).all()
    z=[np.interp(0.,keys[:,0],a)for a in keys[:,1:].T]
    keys=np.vstack(([0.,*z],keys[(keys[:,0]>.00005)&(keys[:,0]<PERIOD-.00005)],[PERIOD,*z]))
    return keys
class Drip:
    def __init__(self,i):self.i=i
    def glb(self,name):
        g,b=split(bead().glb(name))
        a=hits(self.i)
        t=accessor(g,b,a[:,0],'SCALAR',min=[0.],max=[float(np.float32(PERIOD))])
        clip=dict(name='From the ceiling',channels=[],samplers=[])
        for k,prop in enumerate(('translation','scale')):
            data=a[:,1+3*k:4+3*k]
            if prop=='translation':
                # Keep a useful preview of the whole bead. Its
                # production pivot is under the low point of the path.
                g['nodes'][0][prop]=[0.,RAD,0.]
            if prop=='scale':g['nodes'][0][prop]=[1.,1.,1.]
            q=accessor(g,b,data,'VEC3')
            clip['channels'].append(dict(sampler=k,target=dict(node=0,path=prop)))
            clip['samplers'].append(dict(input=t,output=q,interpolation='LINEAR'))
        g['animations']=[clip]
        return join(g,b)
def catch(i=0,l=0,fall=True):
    st=[None,'steady','fast'][i] if l==0 else ['room','room-steady','room-fast'][i] if l==1 else 'distant'
    a=[part('saucepan',state=[None,'room','distant'][l]),part('water-ring',0.,LEVEL[i],state=st)]
    if fall and l<2:a.append(part('ceiling-drip',0.,LEVEL[i],state=[None,'steady','fast'][i]))
    return a
def make(add):
    add('ceiling-drip','Bead of falling water','Objects',
       'rain drop droplet drip leak water bead roof ceiling animation',
       'A bead of water at the impact point. It forms 2.899 m above the pivot, stretches, detaches and returns in a tiny splash. Match the slow tempo of the round ripple.',
       lambda:Drip(0),(51,13),base=('slow','Slow'),states=[
        ('steady','Steady','Three drops in 4.8 seconds. Hang 2.883 m below the ceiling bead.',lambda:Drip(1)),
        ('fast','Quick','Four drops in 4.8 seconds. Hang 2.834 m below the ceiling bead.',lambda:Drip(2)),
        ('still','At rest','A single stationary bead, centre at the origin.',lambda:bead(1))])
    add('caught-water', 'Rain in a copper pan', 'Kitchen',
        'pan saucepan kitchen tool water copper rain drop ripple animation low-poly',
        'Water in a copper pot, filled to 43 mm. The raised edge follows the actual facets of the metal. A separate drop can be added at the same pivot as the water.',
        catch(1, 0, False), (41, 41),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Water in a copper pot, filled to 43 mm. The raised edge follows the actual facets of the metal. A separate drop can be added at the same pivot as the water.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', catch(1, 1, False)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', catch(1, 2, False)),
        ])
