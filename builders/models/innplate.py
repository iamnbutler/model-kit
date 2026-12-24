"""A hotel bread plate with a flat well, and a fragment used to test colour.
Draw the rim repeat in plate coordinates. No templates, type or outside images.
"""
from mesh import *
from scrollware import surface,turning
from metalpress import pressing
from finish import matte
from build import part
from floors import quantise
from pavers import cloud,ramp
import shapely

SEAT=7.35
SEG=32
LO=[(0,2.05),(34.66,2.05),(38.1,1.31),(38.82,.23),(39.51,0),(44.64,0),
    (45.24,.37),(46.18,2.09),(51.91,3.4),(56.11,5.04),(61.37,7.86),
    (66.35,10.23),(74.9,12.93),(79.6,14.8),(80.5,16.52)]
HI=[(80.14,17.83),(79.03,18.7),(76.99,18.95),(74.86,18.67),(68.41,16.62),
    (62.92,14.29),(59,11.61),(56.22,9.47),(53.61,7.93),(51.33,SEAT),(0,SEAT)]

@lru_cache
def repeat(chip):
    n=512
    dust=cloud(n,267,[(.63,.33),(.53,1.48),(.41,3.71)])
    drag=cloud(n,437,[(.43,1.29),(.34,5.3),(.31,17.4)])
    v,u=np.mgrid[:n,:n]+.5
    x,z=(u/n-.5)*174.1,(v/n-.5)*174.1
    r=np.hypot(x,z)+.067*dust+.124*drag
    t=np.arctan2(x,z)
    ground=rgb('f6e8d3')*(1+(.005*dust+.008*drag+.003*np.cos(3.3*r))[:,:,None])
    def coat(c,q):
        ground[:]+=(rgb(c)-ground)*np.clip(q,0.,1.)[:,:,None]
    def band(a,b):return ramp(r,a-.15,a+.14)-ramp(r,b-.12,b+.12)
    # Double pinstripe by the foot of the rim. Three facets in each bud.
    coat('305149',band(57.66,58.97)+band(60.2,60.87)+band(74.91,75.47)+band(77,78.83))
    coat('bb853e',band(62.19,62.96)+band(75.48,76.64))
    # Small lozenges and pulls of green slip between two lines.
    a=(t*24/tau+.5)%1-.5
    d=a*17.98+.071*dust+.06*drag
    b=r-68.38
    coat('345648',1-ramp(abs(.59*d)+abs(b),3.71,4.09))
    coat('f3dfa6',1-ramp(abs(.56*d)+abs(b),2.46,2.77))
    coat('c16836',1-ramp(abs(.58*d)+abs(b),1.56,1.86))
    coat('4d6d52',1-ramp((abs(d)-8.1)**2/1.32+b*b*.66,.99,1.9))
    if chip:
        # Brush trials. Pull left to right from a splayed heel to a hairline.
        def swipe(cx,cz,length,tilt,bow,belly,sat,hue,seed):
            u=(x-cx)*cos(tilt)+(z-cz)*sin(tilt)
            w=(z-cz)*cos(tilt)-(x-cx)*sin(tilt)
            t=u/length
            f=np.clip(t,0,1)
            yy=w+bow*(4*f*(1.-f))+.14*np.sin(9.7*f+seed)+.08*dust
            a=belly*(.49+np.sin(np.pi*f**.57)*.61)*(1-f**3.11)
            k=1-ramp(np.hypot(np.minimum(u,0.),yy)-a,-.25,.19)
            # Hairlines, a band of dark pigment along the edges and granulation.
            h=(yy/(a+.91)+.019*drag)
            ink=.79+.092*drag+.03*dust+.053*np.sin(42*h+f*1.87)+.03*np.cos(19.3*h)
            dry=ramp(abs(h),.51,.89)
            coat(hue,sat*k*(ink+dry*.21)*ramp(u,-5,-.8)*(1-ramp(t,.98,1.011)))
        swipe(-29,28.1,52.62,-.193,-2.14,2.84,.45,'304571',1)
        swipe(-31.4,35.1,61.72,-.158,-2.47,3.63,.78,'132e65',4)
        swipe(-28.6,41.7,53.6,-.065,-2.38,2.17,1,'0c275a',5)
        swipe(6,47.4,16.36,-.201,.98,.67,.97,'0e254f',6)
        swipe(21,46.25,9.63,-.34,.462,.34,.83,'082861',11)
        for x0,z0,r0 in [(-37,29,1.32),(-39,27,.42),(-42,24,.41),(-41,28,.32),(33,26,.68)]:
            coat('184776',1-ramp(np.hypot(x-x0,z-z0)+dust*.075,r0*.67,r0*1.03))
    ground[:40,:40]=rgb('faf1df')
    rough=np.full((64,64),.243)
    rough[:5,:5]=.335
    ground[:16,:16]=rgb('ffffff')
    rough[:2,:2]=.794
    return quantise(ground),matte(rough)

def uv(z,a,r,y):
    if z=='low':return .052,.052
    return .5+sin(a)*r/174.1,.5+cos(a)*r/174.1
def colour(z,r,y,c):
    return ('b5a183' if y<.42 else 'd5c6aa') if y<1.32 else 'ffffff'
def plate(mid=False,far=False):
    if far:
        m=Mesh(ao=.005,rough=.29)
        pressing(m,[(0,0,'cab68f'),(44.64,0,'c4ac87'),(68.5,12.53,'e1cbad'),(79,15.83,'e1cbad'),
           (80,18.65,'e9d6bc'),(78.71,18.95,'42634c'),(73.63,18.11,'466047'),(71.38,17.44,'e9d8a6'),(61.13,12.21,'e7d4aa'),
           (51.33,SEAT,'f6e8d3'),(0,SEAT,'f6e8d3')],12)
        return m
    m=surface(repeat(False))
    low=LO if not mid else [LO[j] for j in [0,2,4,5,7,9,11,13,14]]
    high=HI if not mid else [HI[j] for j in [2,4,6,9,10]]
    turning(m,low+high,['low']*(len(low)-2)+['upper']*len(high)+['heart'],20 if mid else SEG,uvmap=uv,paint=colour)
    return m

def scrap(clean=False):
    m=surface(repeat(not clean))
    # Through the foot ring and up to the rolled outer rim. A narrow irregular
    # line alters the cut but leaves both ends of the foot in a common plane.
    prof=LO+HI
    n=14
    a0,a1=-1.34,1.31
    prof[0]=(12.17,prof[0][1])
    prof[-1]=(12.17,prof[-1][1])
    s=np.array(prof)
    r,y=s.T
    q=np.random.default_rng(901)
    a=np.linspace(a0,a1,n+1)
    T=np.tile(a,(len(prof),1))
    T[:,0]+=np.interp(r,[0,15,41,52,65,81],[.39,.37,-.009,.114,.131,.18])+q.normal(size=len(prof))*.003
    T[:,-1]+=np.interp(r,[0,15,41,52,65,81],[-.24,-.21,.051,.014,-.09,-.146])+q.normal(size=len(prof))*.003
    # Run the disturbance off towards the middle. Angular order is preserved.
    for k in range(1,6):
        b=(1.-k/6)**2
        T[:,k]+=(T[:,0]-a0)*b
        T[:,-1-k]+=(T[:,-1]-a1)*b
    R=np.tile(r[:,None],(1,n+1))
    R[[0,-1]]+=np.array([[0,.83,2.24,1.13,1.032,-.411,-.92,-.53,.72,.71,1.51,1.92,.61,.73,0]])
    R[-1,1:-1]+=q.uniform(-.57,.57,n-1)
    L=np.sin(T)[:,:,None]*X+np.cos(T)[:,:,None]*Z
    pts=(L*R[:,:,None]+np.outer(y,Y)[:,None,:]-Z*39.1)*.001
    ds=np.diff(s,axis=0)
    ns=np.stack((ds[:,1],-ds[:,0]),1)
    ns/=np.linalg.norm(ns,axis=1)[:,None]
    for j in range(len(prof)-1):
        z='upper' if j>=len(LO)-2 else 'low'
        def ends(idx,jj):
            v=ns[j]
            if 0<=jj<len(ns) and v@ns[jj]>.25 and abs(v[-1])<.999:v=unit(v+ns[jj])
            return L[idx]*v[0]+Y*v[1]
        lo=ends(j,j-1);hi=ends(j+1,j+1)
        for i in range(n):
            ring=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            m.face([pts[k] for k in ring],[colour(z,0,y[jj],None) for jj,ii in ring],
                   uv=[m.sheet*uv(z,T[k],R[k],0) for k in ring],norm=[lo[i],lo[i+1],hi[i+1],hi[i]])
    # A dry, granular edge. Constrained faces preserve even the short foot flats.
    index={tuple(p):j for j,p in enumerate(s)}
    cross=shapely.constrained_delaunay_triangles(shapely.Polygon(s))
    for end in [0,n]:
        for tri in cross.geoms:
            ids=[index[k] for k in list(tri.exterior.coords)[:3]]
            # A CCW profile in r,h has normal -tangent where the angle is zero.
            if shapely.is_ccw(tri.exterior)!=(end==0):ids.reverse()
            m.face(pts[ids,end],tint('d5c0a2',q.uniform(.95,1.04)))
    for i in range(n):
        m.face([pts[-1,i],pts[-1,i+1],pts[0,i+1],pts[0,i]],tint('d8c3a9',q.uniform(.93,1.04)))
    return m

def four(state=None):
    return [part('inn-plate',x/1000,SEAT*i*.001,z/1000,yaw,state=state) for i,(x,z,yaw) in enumerate([(0,0,0),(.93,.41,16),(.34,-.672,42),(-.69,.24,9)])]
def make(add):
    add('inn-plate','Green border bread plate','Kitchen','bread plate hotel dessert tableware small table stack ceramic china green cream saucer kitchen',
        'A small bread plate with a brushed green and burnt orange border. Diameter 161 mm. Stack at 7.35 mm intervals.',
        plate,(16,41),states=[
            ('table','Table','Twenty sides and the same painted borders.',lambda:plate(mid=True)),
            ('distant','Distant','Flat colour, retained foot and stacking pitch.',lambda:plate(far=True))],
        summary='A single turned surface. The pattern, gilt-free accents and glaze variations share a planar transfer.')
    add('trial-chip','Plate fragment for brush trials','Tools','plate fragment broken chip scrap art painting brush strokes cobalt sample pottery glaze test ceramic porcelain sherd',
        'A brush trial on a piece of creamware. A section of the raised foot keeps the shard balanced on a level surface.',
        scrap,(-33,54),base=('blue','Four shades of blue'),states=[
            ('clean','Unpainted','Piece before brush testing. Original border remains intact.',lambda:scrap(True))],
        summary='The rim and foot share their profile with the green border bread plate. The centre of the support arc is close to the pivot.')
    add('inn-stack','Small bread plates','Kitchen','plate stack dessert ceramic porcelain green four hotel tableware',
        'A short stack of bread plates with the borders out of register. Four copies share one mesh.',four('table'),(21,26))
