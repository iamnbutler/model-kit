"""A split pod uses a real trough and seven removable seeds. One
primitive per loose seed. The fast seed has only twenty facets and can
be rolled, coloured and instanced independently of the pod surface.
"""
from mesh import *
from build import part
from pavers import ramp,Pixels,quantise,cloud
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull

RPEA=.004773
DRY=.00388
def hull():
    a=np.arctan(.5)
    return np.array([Y,-Y]+[V(cos(t)*cos(a),s*sin(a),sin(t)*cos(a))
        for s in [1.,-1.] for t in ((np.arange(5)+(0. if s>0 else .5))*tau/5+.17)])
def seed(mode='picked'):
    dry=mode=='dry'
    quick=mode in ('bulk','late')
    radius=DRY if dry else RPEA
    u=hull()
    if not quick:
        f=ConvexHull(u).simplices
        edge=np.unique(np.sort(np.vstack([f[:,[j-1,j]] for j in range(3)]),axis=1),axis=0)
        u=np.vstack([u,*[unit(u[i]+u[j]) for i,j in edge]])
    # A dimple in the hilum, five short folds in the skin of a dry
    # pea. Its highest point stays opposite the little bottom contact.
    hilum=unit(u[np.argmax(u[:,2]-.163*abs(u[:,1]))])
    if not quick:
        v=basis(hilum,Y)[:,:2]
        a=np.arange(6)*tau/6
        ring=np.stack([np.cos(a)*.251,np.sin(a)*.173],axis=1)@v.T
        u=np.vstack((u,[unit(hilum+t) for t in ring]))
    faces=ConvexHull(u).simplices
    skin=[]
    colors=[]
    for i,(x,y,z) in enumerate(u):
        h=u[i]@hilum
        atan=math.atan2(y,x)
        p=.043*cos(5*atan+.61*z)*ramp(h,-.331,.76) if dry else 0.
        pit=(.224 if dry else .094)*ramp(h,.971,.9998)
        wrinkle=(.012 if not dry else .084)*(sin(5.31*z-.814)*cos(5.7*y+1.7*x)+.37*sin(11.27*x))
        factor=1-(.01+wrinkle+p+pit)*(1-y*y)
        v=u[i]*np.array([.973,1.,.923])*factor
        skin.append(radius*(v+Y))
        if dry:c=blend('90723a','c3a251',.48+.23*cos(7*z+11*y)+.274*y)
        elif mode=='late':c=blend('839837','c9d562',.499+.31*y+.16*sin(4*x+z))
        else:c=blend('5d9328','a8cb40',.507+.317*y+.159*sin(2.6*x+4.71*z))
        if not quick:
            c=blend(c,'75602f' if dry else '5a7e2c',ramp(h,.654,.929)*.62)
            c=blend(c,'ccb673' if dry else 'e2dc83',ramp(h,.938,.981))
            c=blend(c,'694d30' if dry else '91a749',ramp(h,.99,1.))
        colors.append(c)
    m=Mesh(rough=.702 if dry else .451,ao=.0018)
    skin=np.array(skin)
    colors=np.array(colors)
    for tri in faces:m.face(skin[tri],colors[tri],side=np.mean(u[tri],axis=0),norm=u[tri] if quick else None,smooth=1)
    return m

# The lower half is shallow at each end and deepest in the middle.
# Register the string along the +Z edge. Rotate the second half back
# without any geometry hidden underneath the first.
SEEDS=[(-33.81,.771),(-24.053,.938),(-13.778,1.),(-3.393,1.),(6.932,.988),(17.14,.947),(27.012,.824)]
def footprint(x):
    return .448*np.sin(x*.0961)+1.19*np.sin(x*.0518+.146)
def centre(x):
    return V(x,6.393+.00182*(x+1.1)**2+.213*sin(.116*x),footprint(x))
profile=PchipInterpolator([-48.,-44.,-40.,-36.,-32.,-26.,-16.,-6.,3.,14.,25.,31.,37.,40.,43.,46.,48.7],
    [.0292,.235,.574,.791,.871,.947,.989,1.,.994,.979,.891,.816,.644,.512,.384,.274,.219])
def sizes(x):
    k=float(profile(x))
    b=max(np.exp(-((x-q)/3.316)**2)*r for q,r in SEEDS)
    return k*(8.13+.647*b),k*(5.932+.466*b)

def grid(level,opened):
    xs=[-48.,-44.,-40.,-36.7,-33.81,-28.966,-24.053,-18.765,-13.778,-8.64,-3.393,1.77,6.932,12.25,17.14,22.,27.012,32.6,39.,43.1,48.7]
    if level==1:xs=[xs[0],xs[1],*xs[2:-2:2],xs[-2],xs[-1]]
    if level==2:xs=[-48.,-39.,-29.,-10.,10.,28.,41.,48.7]
    return xs
def roughshape(x,u,top=False,opened=False):
    w,d=sizes(x)
    # Slightly flatter than round. Fold the empty upper half back against
    # the outside curve of the filled half. Its middle follows the spine.
    p=centre(x)
    v=float(profile(x))
    y=d*sin(u)
    z=w*cos(u)
    if top and opened:
        amount=ramp(x,-48.,-37.)*(1.-ramp(x,32.2,48.7))
        a=radians(169.727+6.771*ramp(x,-39.,33.))*amount
        p+=Z*w
        off=rot(np.rad2deg(a),X)@V(0.,y,z-w)
        off[0]=-.53*amount*v*(1.-cos(u))
        return .001*(p+off)
    return .001*(p+V(0.,y*(1. if top else -1.),z))
def green(x,t,top,inside,level):
    if inside:
        c=blend('dfed8b','a0c242',.33+.319*cos(1.731*t+.731)+.135*cos(x*.217+t*.821))
        c=blend(c,'ffe998',max(abs(cos(t))**19,.026)*.639)
    else:
        c=blend('367134','94b92d',.521+.229*cos(t*2.+.51)+.133*cos(.065*x-.961)+.096*cos(x*.1731+3.66*t))
        c=blend(c,'c1ce54',abs(cos(t))**17*.36)
        c=tint(c,1.12 if top else .885)
    return blend(c,'a7aa47',max(ramp(x,39.,49.)*.674,(1-ramp(x,-48.,-42.))*.8))

def cuticle(opened,level):
    # Veins issuing from the hilum, the little pollen-coloured patches
    # where each pea was attached and a single thread along the rim.
    n=320
    y,x=np.mgrid[:84,:n]+.5
    x=(x-11.)*(103./294.)-48.
    u=(y-10.)/65.
    r=cloud(n,152,[(.4,1.91),(.29,.56),(.52,6.93)])[:84]
    c=cloud(n,157,[(.67,.76),(.41,1.74)])[:84]
    k=x+u*4.731+1.644*np.sin(u*1.59)+r*.116
    string=np.minimum(abs(u),abs(1.-u))
    vein=ramp(np.cos(k*1.879+np.sin(k*.42+u*.66)*1.19),.61,1.)
    vein*=ramp(u+r*.21,-.16,.4)*(1-ramp(u+c*.14,.66,1.16))
    furrow=np.exp(-((string-.071)*47.)**2)
    lip=np.exp(-((string-.021)*67.)**2)
    tone=.923+.061*vein+.041*r+.02*c-.241*furrow+.116*lip
    color=tone[:,:,None]*rgb('fffefb')
    for a,s in SEEDS:
        v=((x-a+.128*c)/s)**2
        z=((u-.483)*18./s)**2
        d=np.sqrt(z+v)
        if opened:
            color-=np.exp(-((d-4.4)*1.16)**2)[:,:,None]*V(23,16,21)
            color+=(1.-ramp(d,1.86,4.27))[:,:,None]*V(11,17,18)
            d=np.hypot((u-.127)*21.,x-a-.889)
            color-=np.exp(-((d-.692)*2.431)**2)[:,:,None]*V(94,107,153)
        else:color-=(ramp(d,3.12,4.94)*(1-ramp(d,4.94,6.)))[:,:,None]*V(8,6,13)
    color[:8,:9]=255.
    if level:
        out=Image.fromarray(np.clip(np.round(color),0,255).astype('uint8'))
        return Pixels(out.resize((128,34),Image.Resampling.LANCZOS).quantize(32,dither=Image.Dither.NONE))
    return Pixels(quantise(color))

STEM=[(2.29,1.39,.37,42.,1.336,'7e9734'),
      (4.487,4.47,.824,61.,1.23,'6d8934'),
      (5.883,8.274,1.487,76.,.859,'b3b94c')]

def pod_rows(level,opened):
    # The recipe only needs the support points to find the pod's tilt.
    xs=grid(level,opened)
    q=np.linspace(0,pi,[7,5,3][level]+1)
    for top in [False,True]:
        p=np.array([[roughshape(x,u,top,opened) for u in q] for x in xs])
        if level!=2:
            # Draw the stem out of the last loop so no hidden cylinder
            # or plug is needed. The sepals curl from the edge itself.
            ring=[]
            for dx,dy,dz,a,r,colour in STEM:
                axis=rot(a,Z)@Y
                center=centre(48.7)+V(dx,dy,dz)
                ring.append([.001*(center+r*(Z*cos(t)+axis*sin(t)*(1 if top else -1))) for t in q])
            p=np.concatenate((p,np.array(ring)),axis=0)
        yield top,xs,q,p

def pod(level=0,opened=False):
    m=Mesh(paint=cuticle(opened,level) if level<2 else None,rough=.53,ao=[.0073,.004,.0034][level],both=opened)
    for top,xs,q,p in pod_rows(level,opened):
        n=len(q)-1
        c=np.array([[green(x,u,top,opened,level) for u in q] for x in xs])
        if opened:
            c[:,0]=.12*c[:,0]+.88*rgb('627e25')
            c[:,-1]=.22*c[:,-1]+.78*rgb('548635')
            c[:,1:-1]*=V(.925,.984,.921)
        if level!=2:
            tones=[[tint(colour,.9+.134*cos(3*t+.71)) for t in q] for *_,colour in STEM]
            c=np.concatenate((c,np.array(tones)),axis=0)
        for i in range(len(p)-1):
            for j in range(n):
                f=np.array([[i,j],[i+1,j],[i+1,j+1],[i,j+1]])
                if (not top and not opened) or (opened and top):f=f[::-1]
                a,b=f.T
                uv=None
                if level<2 and i+1<len(xs):
                    uv=np.array([[11.+(xs[k]+48.)*294./103.,10.+l*65./n] for k,l in f])*np.array(m.paint.image().size)/[320,84]
                if level==1 and uv is None:uv=[(1.5,1.5)]*4
                m.face(p[a,b],c[a,b],uv=uv,smooth=('pod',top))
        for i in [0,-1]:
            m.face(p[i],c[i],side=X*(-1. if i==0 else 1.)+(Y if i else 0.))
    return m
def resting(m,center):
    return resting_points([v for v,*_ in m.faces],center)

def resting_points(rows,center):
    # Pick the lowest supporting hull triangle whose three contacts
    # enclose the vertical projection of the centre of mass.
    pts=np.unique(np.vstack(rows),axis=0)
    hull=ConvexHull(pts)
    choices=[]
    for f,plane in zip(hull.simplices,hull.equations):
        n=plane[:3]
        if n[1]>-.52:continue
        q=Rotation.align_vectors(-Y,n)[0].as_matrix()
        p=(pts[f]-center)@q.T
        w=np.linalg.solve(np.stack([p[:,0],p[:,2],np.ones(3)]),Z)
        if w.min()>=-1e-6:choices.append((n[1],q))
    if not choices:raise RuntimeError('No stable face under pod')
    q=min(choices,key=lambda s:s[0])[1]
    at=-np.min((pts@q.T)[:,1])*Y
    return q,at
def table(level=0,opened=False,with_pose=False):
    center=V(.003,.00648,.00674 if opened else 0.)
    if with_pose:
        return resting_points([p.reshape(-1,3) for *_,p in pod_rows(level,opened)],center)
    raw=pod(level,opened)
    q,at=resting(raw,center)
    for v,c,uv,norm,n,group in raw.faces:
        v[:]=v@q.T+at
        n[:]=q@n
        if norm is not None:norm[:]=norm@q.T
    return raw
def make(add):
    add('garden-pea','Garden pea','Food',
        'pea garden vegetable food green seed shelled kitchen spring dry summer',
        'A plump green pea with a pale scar, just under a centimetre in diameter. The pivot is on the table under the seed.',
        seed,(47,23),base=('picked','Newly picked'),states=[
           ('bulk','In a bowl','A light twenty-face seed with the same vertical radius.',lambda:seed('bulk')),
           ('late','Pale green','A paler twenty-face seed for a mixed handful.',lambda:seed('late')),
           ('dry','Dry','Shrunken yellow skin, wrinkles and a deep dimple.',lambda:seed('dry'))],
        summary='Turn about a centre 4.773 mm above the pivot when fresh and 3.88 mm when dry.')

    add('pea-pod','Garden pea pod','Food',
        'garden pea vegetable pod shell green food kitchen spring summer split shelling',
        'A curved pod with a short stem to the right. The split states sit on the table with an open trough for up to seven peas.',
        table,(16,35),base=('whole','Whole'),states=[
           ('split','Shelled','Two halves still joined at the string.',lambda:table(0,True)),
           ('table','Table','Lighter geometry for a pile of unbroken pods.',lambda:table(1)),
           ('empty','Empty at table distance','Simpler curve with the seam open.',lambda:table(1,True)),
           ('distant','Distant','Bare shape for a crate or the far end of a table.',lambda:table(2))],
        summary='Stem grows from the same folded sheet. All five versions rest on their lowest support face.')
