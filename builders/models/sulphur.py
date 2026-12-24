"""A high summer butterfly. Measurements for the individual wings,
antennae and legs are in millimetres. Head toward Y, feet touching Z0.
Paint is original. The paler side faces away when the wings are raised.
"""
from mesh import *
from finish import Pixels
from build import part
import random
# The cells of both wings share the long diagonal edge near the root.
FORE=[(.04,1.34),(2.23,4.34),(5.97,7.27),(11.11,10.44),(16.28,12.94),
      (20.64,14.31),(23.29,14.68),(24.28,14.19),(24.53,12.9),
      (24.12,10.47),(23.19,7.57),(22.03,5.04),(20.63,2.73),
      (18.71,.31),(16.38,-1.94),(15.04,-2.61),(8.74,-1.23),(.04,-.31)]
A=(.04,-.31);B=(8.74,-1.23);C=(15.04,-2.61)
HIND=[A,B,C,(16.91,-3.24),(17.04,-5.114),(16.28,-7.31),(14.84,-9.29),
      (12.68,-10.93),(9.95,-11.94),(6.99,-12.43),(4.41,-12.31),
      (2.37,-11.48),(1.29,-9.77),(.89,-7.16),(.44,-5.18)]
BIND=V(.838,0.,3.53)
def atlas_front(xy,reverse=False):
    q=np.asarray(xy)
    return (q*V(8.53,-8.5)+V(19+256*reverse,137))
@lru_cache(maxsize=2)
def skin(rear=True):
    w=512 if rear else 256
    p=Paint(w,256,ss=3)
    q=random.Random(943)
    for reverse in range(1+int(rear)):
        f=lambda a:atlas_front(a,reverse)
        def poly(a,c):p.poly(f(a),c)
        def dot(x,y,w,h,c):
            p.oval([*f((x-w,y+h)),*f((x+w,y-h))],c)
        def stroke(xys,tone,size):p.line(f(xys),tone,size*8.51)
        origin=256*reverse
        p.grad((origin,0,origin+256,256),'ecda62' if reverse else 'ffdc34','cfc054' if reverse else 'ffb422')
        if reverse:
            poly([(-2,-.25),(11,9.82),(16,10.92),(21,6),(16,-2.75),(-2,-1.82)],'ffcb33')
        else:
            # The narrow dark margin expands into a broad, soot-black tip.
            poly([(-1,3.82),(8,8.4),(15.1,11.55),(17.82,12.135),(18.02,11.39),(19.14,10.81),
                    (19.44,9.11),(20.13,8.54),(20.06,6.65),(19.64,5.94),(19.33,4.83),(18.69,3.48),
                    (18.18,2.41),(17.18,.89),(16.46,-.27),(14.59,-2.02),(13.58,-2.6),(19,-5.73),
                    (27,-4.5),(27,15.85),(-.34,15.9)],'322528')
            poly([(2.76,-12.9),(6.8,-11.32),(9.2,-10.53),(11.631,-9.43),(13.91,-7.829),
                  (14.23,-5.38),(14.21,-2.51),(18.65,-3.49),(19.31,-13.51)],'54322c')
            # Flares in the border are interrupted by the radial veins.
            for x,y,w0,h in [(20.44,12.27,.798,.34),(21.627,10.831,.846,.595),
                       (21.673,8.691,.958,.651),(21.03,6.411,.779,.548),
                       (20.14,4.263,.718,.464),(18.929,2.114,.435,.36),(17.38,.277,.406,.264),
                       (15.52,-4.341,.688,.35),(15.43,-6.23,.548,.437),
                       (13.777,-8.203,.392,.384),(11.924,-9.908,.522,.318)]:
                dot(x,y,w0,h,'e5a42c')
        line='b5a244' if reverse else 'cd8d2e'
        # Closed discal cells and radiating spurs. Each stroke narrows toward
        # its last few millimetres, as the scales thin out over a vein.
        for stem,tips in [
            ([(.18,.73),(4.54,3.22),(7.882,4.93),(11.92,5.96),(12.46,5.29),(11.772,4.36),
                (10.477,3.37),(7.48,2.34),(3.4,1.62),(.56,.37)],[
                    (2,(10.17,6.245),(20.9,14.329)),(3,(15.086,7.92),(25.6,14.33)),
                    (4,(15.47,6.247),(25.,11.68)),(4,(16.,5.741),(25.434,9.44)),
                    (5,(15.,4.949),(24.731,6.819)),(5,(15.26,4.119),(23.019,4.059)),
                    (6,(13.639,3.13),(21.24,1.192)),(7,(10.451,1.55),(18.65,-.93)),
                    (8,(7.78,.447),(16.608,-2.411))]),
            ([(.25,-.47),(4.61,-1.741),(8.59,-3.771),(8.63,-4.781),(8.09,-5.47),
              (6.773,-5.615),(4.048,-4.63),(1.643,-2.268),(.78,-1.24)],[
                    (1,(8.925,-2.313),(17.389,-3.43)),(2,(11.69,-4.027),(17.42,-5.12)),
                    (3,(11.93,-5.457),(16.87,-7.319)),(4,(11.98,-7.08),(15.317,-9.571)),
                    (5,(9.981,-8.741),(12.99,-11.279)),(5,(8.261,-8.741),(10.389,-13.31)),
                    (6,(5.922,-7.799),(7.138,-12.824)),(7,(3.02,-7.816),(4.35,-12.537))])]:
            stroke(stem,line,.115)
            for i,via,end in tips:
                stroke([stem[i],via,end],line,.076)
                stroke([stem[i]+V(.04,.04),via+V(.04,.04)],'ffe470' if not reverse else 'ede68b',.061)
        # A line of short scales defining the leading edge and a darker fringe.
        for j in range(9):
            y=q.uniform(.0,.39)
            stroke([(a,b-y) for a,b in FORE[:7]],'c49637' if j%2 else 'f4ce50',.088)
        stroke([(-.8,-.175),(8.711,-1.279),(15.149,-2.596)],'774321' if not reverse else 'a07422',.231)
        stroke([B,C,(16.7,-2.24)],'ffd453',.106)
        for rim,sub in [(FORE[6:16],(9.83,3.17)),(HIND[3:],(5.71,-4.61))]:
            stroke(rim,'a24a2f',.34)
            stroke(np.asarray(rim)*.976+np.array(sub)*.024,'ecb552',.186)
            for a,b in zip(rim,rim[1:]):
                for t in np.linspace(0.,1.,14):
                    z=(1.-t)*np.array(a)+t*np.array(b)
                    stroke([z,(1.-.019)*z+np.array(sub)*.019],q.choice(['d39c42','ffee90','934435']),.048)
        for j in range(286):
            a=q.uniform(-1.1,1.1)
            x=6.8*q.random()**1.87
            y=x*a*.76+q.uniform(-2.17,2.264)
            tone=q.choice(['e5ab36','d88b25','48352a','71522e','a8712f','ffdf51'])
            stroke([(x,y),(x+.362,y+.293*a)],tone,.112)
        dot(11.38,4.827,1.077,1.281,'342931')
        dot(11.76,5.318,.64,.76,'382627')
        if reverse:
            dot(11.324,4.996,.383,.446,'ece8bc')
            for x,y,r in [(8.028,-4.953,1.362),(8.791,-3.448,.742)]:
                dot(x,y,r,r*.981,'ae512d')
                dot(x-.047,y+.045,r*.72,r*.686,'fff4cf')
            for x,y in [(19.147,8.49),(18.492,6.153),(17.449,4.233),(16.77,2.663),(15.73,.78),
                        (13.486,-4.357),(13.216,-6.648),(11.468,-8.343),(9.454,-9.516)]:
                dot(x,y,.268,.426,'9b652d')
        else:
            dot(7.81,-4.891,1.876,1.31,'e87423')
            dot(7.939,-4.841,1.227,.991,'ff8e21')
    data=np.array(p.im.resize((w,256),Image.Resampling.LANCZOS),float)
    q=np.random.default_rng(9781)
    scale=q.normal(0.,.079,(256,w))
    scale*=np.clip(1.-np.abs(scale)*.86,.4,.98)
    data*=1.+scale[:,:,None]
    data[:14,:14]=255
    return Image.fromarray(np.rint(data).clip(0,255).astype('uint8')).quantize(116,dither=Image.Dither.NONE)
M=.001
def wing(m,side=1,a=8,lev=0):
    base=BIND*V(side,1,1)
    r=rot(-a*side,Y)
    def place(k):
        x,y=k
        # Thin cambers in the leading and trailing edges. Keep the
        # two lobes stitched together along the bottom of the forewing.
        arc=.029*x*sin((y+.17*x)*.421)-.0011*x*x
        return M*(base+r@V(x*side,y,arc))
    if lev==2:
        fore=[FORE[k] for k in [0,2,5,7,9,12,15,17]]
        hind=[HIND[k] for k in [0,2,3,5,7,10,12]]
    elif lev==1:
        fore=[FORE[k] for k in [0,2,4,6,7,8,10,12,14,15,16,17]]
        hind=[HIND[k] for k in [0,1,2,3,4,6,8,10,12,14]]
    else:fore=FORE;hind=HIND
    for s in ([1,-1] if not lev else [1]):
        for center,loop in [((11.41,4.219),fore),((7.034,-5.07),hind)]:
            group=object()
            for x,y in zip(loop,loop[1:]+[loop[0]]):
                q=[center,x,y]
                xyz=[place(k) for k in q]
                m.face(xyz,'ffffff',s*r@Z,uv=atlas_front(q,s<0)*[1.,.5,.25][lev],smooth=group)

def thorax(m,lev=0):
    def node(x,y,z):return M*V(x,y,z)
    if lev==2:
        # A little dark line between the two silhouettes.
        m.face([node(0,-9.2,2.12),node(-1.58,2.33,3.112),node(0,5.33,2.84),node(1.58,2.33,3.112)],'58311c',Z)
        return
    dark='492933'
    root=node(0,0,2.662)
    if lev:
        m.pipe([node(0,y,z) for y,z in [(-9.81,1.74),(-3.64,2.321),(1.41,2.744),(5.32,2.52)]],
            [0,.000912,.001528,0],['ebaf38','67432b','58332c','26201d'],4)
    else:
        # Buff underside and interrupted bands along the abdomen. Taper
        # to rounded tips with fewer sides than the eye or the thorax.
        for steps,n in [
            ([(-10.47,1.59,0,'ffd45c'),(-9.206,1.62,.498,'efbd37'),(-6.,1.78,.679,'a2722e'),
              (-5.73,1.84,.774,'75502a'),(-3.183,2.07,.966,'c6a044'),(-.631,2.32,.867,'48302a')],6),
            ([(-2.75,2.591,.514,'745039'),(-.832,2.778,1.354,'4e392e'),
              (1.687,2.775,1.525,'614325'),(3.313,2.739,.863,'c98f37')],7),
            ([(2.712,2.538,.73,'5e3822'),(4.012,2.654,1.213,'2d2521'),(5.1,2.536,.616,'816336')],6)]:
            m.pipe([node(0,y,z) for y,z,_,_ in steps],np.array([r*M for y,z,r,c in steps]),
                   [c for y,z,r,c in steps],n,ref=X)
        for s in [-1,1]:
            m.pipe([node(s*.834,3.406,2.619),node(s*.981,4.41,2.789),node(s*.909,4.954,2.684)],
                  [.000265,.000605,0],['633323','271926','44332a'],5,ref=X)
            for places in [
                [(0,2.91,2.2),(2.03,4.8,2.021),(2.71,6.08,.064),(3.514,7.43,.044)],
                [(0,1.,2.116),(3.008,1.55,1.413),(4.459,.396,.086),(5.019,.95,.054)],
                [(0,-.51,2.412),(2.484,-1.409,1.828),(4.28,-4.321,.064),(4.77,-5.668,.04)]]:
                stack=len(m.faces)
                m.pipe([node(s*x,y,z) for x,y,z in places],
                    [.000156,.00012,.000084,.000046],['603925','b98128','774325','472c1f'],3,ref=X,caps=False)
                # Flatten only the contact points of the tarsi. Six feet
                # stand on the same side of the surface even on thin glass.
                for ps,*_ in m.faces[stack:]:
                    ps[ps[:,2]<.000029,2]=0.
    for s in [-1,1]:
        if lev:
            x=node(s*.531,3.662,2.519)
            y=node(s*4.313,12.438,3.591)
            m.face([x-.00013*X,x+.00013*X,y+.000147*X,y-.000147*X],'492a22',Z)
        else:
            m.pipe([node(s*x,y,z) for x,y,z in [(.4,4.332,2.875),(2.08,7.431,3.094),(3.771,11.435,3.75),
                     (4.436,12.89,3.597),(4.631,13.323,3.41)]],
                   [.000099,.000067,.000102,.000287,0],['3d2522','693626','593331','361e23','c8782a'],4,ref=X,caps=False)

FLIGHT=.781
LAND=3.28
def flutter(landed,s):
    if landed:
        action=[(0,0),(.49,1.1),(.682,4.),(.851,39.),(.979,16.),(1.201,64.),
                (1.439,68.),(2.323,61.),(2.541,50.),(2.71,8.),(2.829,23.),(3.023,2.),(LAND,0)]
        return [(t,-s*(x*(.99+.014*s)),0,0) for t,x in action]
    # Six strokes, two of them quite shallow. The first and last are
    # identical in amplitude and timing to keep the loop continuous.
    ts=[0,.122,.246,.356,.512,.651,FLIGHT]
    beats=[]
    bounds=[(75.,-32.),(70.,-26.),(68.,-17.),(79.,-21.),(70.,1.),(75.,-32.)]
    for j,(t,u) in enumerate(zip(ts,ts[1:])):
        hi,lo=bounds[j]
        for k in range(8):
            a=k/8
            phase=tau*a
            up=(1.-cos(phase+.121*sin(phase)))*.5
            theta=hi+up*(lo-hi)
            theta+=(.144*sin(phase*.5)**2)*a*(bounds[(j+1)%6][0]-hi)
            theta+=max(0,2*a-1)**1.397*(bounds[(j+1)%6][0]-hi)
            theta+=s*(.57*cos(phase)+1.94*sin(phase))
            beats.append((t+(u-t)*a,-s*(theta-19.),0,0))
    return beats+[(FLIGHT,*beats[0][1:])]
def insect(lev=0,clip=None,a=None):
    im=skin(not lev)
    if lev:im=im.convert('RGB').resize(([256,128,64][lev],)*2,Image.Resampling.LANCZOS).quantize(48,dither=Image.Dither.NONE)
    m=Mesh(rough=.693,both=bool(lev),paint=Pixels(im))
    thorax(m,lev)
    for s in [-1,1]:
        if clip:
            m.joint(len(m.faces),'Port' if s<0 else 'Starboard',BIND*V(s,1,1)*M,flutter(clip=='landed',s))
        angle=(19. if clip=='flying' else 12.) if a is None else a
        wing(m,s,angle,lev)
    return m

def make(add):
    add('sulphur','Yellow butterfly','Nature','butterfly insect yellow wing flutter wildlife animal garden moth perched flight',
        'Four yellow wings, two amber spots and a dark leading edge. Head points up Y. Place the origin at the resting surface, with the insect on its positive Z side.',
        insect,(-32,12),base=('spread','Basking'),states=[
            ('closed','Wings together','Showing the two small ivory spots underneath each hindwing.',lambda:insect(a=81.4)),
            ('resting','Resting','Raise and lower the wings once without lifting the feet.',lambda:insect(0,'landed')),
            ('flight','Flight','Six uneven wingbeats. Steer the whole object along a path for flight.',lambda:insect(0,'flying')),
            ('garden','Garden','For a second row of flowers. Flat gold reverses and a simplified body.',lambda:insect(1)),
            ('drift','In flight at a distance','The flight loop with each wing reduced to its outline.',lambda:insect(2,'flying')),
            ('distant','Distant','A golden fleck, small enough to scatter in a flower border.',lambda:insect(2))],
        summary='Original scales and venation. Separate upper and lower colours at close range. Both wing pairs turn about their own local Y axes.')
