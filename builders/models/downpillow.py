"""Feather ticking. A pinched edge between two differently tensioned
pieces with an openwork stitch picked out along the short side. The
broad lower face lies flat. Both long axes fit a 1.5 m double bed.
"""
from facing import *
from build import part
A=.337
B=.224
TRIM='ebcca0';LINEN='fef5df';BASE='e2d3b8';SHADE='c6ac8d';STEM='708f81';BLUE='416889'
def shape(u,v,side):
    du=1.-abs(u);dv=1.-abs(v)
    q=1.-(1.-u*u)*(1.-v*v)
    f=(1.-q)**.51
    # The two pairs of corners are tugged out past the cheeks.
    x=A*u*(1.-.066*(1.-v*v))+.0037*sin(7.5*v-u)*q
    z=B*v*(1.-.056*(1.-u*u))+.0028*cos(4.7*u+3.4*v)*q
    center=.083+.008*sin(4.021*u+1.787*v)+.005*cos(5.416*v-u)-.011*u*u*v*v
    # Short ridges from crease arrest at the foot of the stitched seam.
    fan=.0058*sin(36.*u-1.13*cos(9.*v)+31.*dv)*math.exp(-6.24*dv)
    fan+=.0046*cos(28.*v+25.*du-1.21*sin(19.*u))*math.exp(-5.63*du)
    ab=.011*math.exp(-((u-.13)**2/.18+(v-.31)**2/.44))
    # Both skins must approach the same seam. Damp the difference
    # near it so the corrugations cannot cross at a pinched corner.
    center+=.563*fan
    fan*=min(1.,3.8*f)
    if side>0:
        y=center+.0034+(.107-ab+.006*cos(12.1*u-2.*v))*f+.53*fan
        # A thumb pressed into one end. No repeated diagonal wrinkles.
        y-=.013*min(1.,4*f)*math.exp(-((u+.68)**2/.013+(v-.31)**2/.163))
        y+=.0047*min(1.,4*f)*sin(.22+7.*v+21.*u)*math.exp(-((u+.4)**2/.181+(v+.64)**2/.097))
    else:
        y=max(0.,center-.0034-.119*f-.41*fan)
    return V(x,y,z)

def field(l):
    w,h=496,336
    p=Paint(w,h,3,LINEN)
    for i in range(2):
        x=24+i*7
        p.line([(x,1),(x+.79,117),(x-.61,239),(x,335)],STEM if i==0 else 'a8bc9f',1.85-i*.45)
        for y in np.arange(3,336,5):p.line([(x+1.36,y),(x+1.36,y+2.4)],'cab49a',1.)
    for y in np.arange(4.,h,5.14):p.line([(26.5,y),(28.7,y+.42)],'6d7975',1.26)
    for j in range(7):
        y=26.+46.*j
        p.line([(31.,y+13),(40,y+9),(42,y+5),(43,y-2)],STEM,1.6)
        p.poly([(41,y+7),(34,y-1),(35,y-5),(40,y),(41,y+5)],'658976')
        p.poly([(40,y+7),(49,y+3),(55,y+4),(48,y+7)],'98a784')
        for k in range(5):
            t=tau*k/5.
            a=V(cos(t),sin(t));b=V(-a[1],a[0])
            o=V(44.,y-6.)
            p.poly([o,o+a*4.-b*3.2,o+a*8.-b*1.8,o+a*8.+2.*b,o+a*4.+3.*b],BLUE if k%2 else '6e90a0')
        p.oval((41.,y-9.,47.,y-3.),'d99d49')
    y,x=np.mgrid[:h,:w]
    mask=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    corners=np.minimum(x,w-1-x)*np.minimum(y,h-1-y)
    crease=np.exp(-(mask-5.)**2/4.3)
    base=np.array(p.image().convert('RGB'),float)
    base*=((.834+.166*ramp(mask,0.,27.))*(1.-.087*crease)*rumple(x,y,.58,618))[:,:,None]
    atlas=quantise(base)
    if l:atlas=atlas.convert('RGB').resize((174,118),Image.Resampling.LANCZOS).quantize(56,dither=Image.Dither.NONE)
    m=Fabric(atlas,.674/atlas.width,l,rough=.852,ao=.041)
    m.both=False
    return m
def sample(n):
    return np.sin(np.linspace(-pi/2,pi/2,n+1))
def pillow(level=0):
    l=level
    m=Mesh(rough=.847,ao=0) if l==2 else field(l)
    nx=[24,14,8][l]
    nz=[16,10,6][l]
    uvsz=V(*(m.paint.image().size if m.paint else [1.,1.]))
    x=sample(nx);z=sample(nz)
    rims=[]
    for s in (-1,1):
        a=np.array([[shape(u,v,s) for v in z]for u in x])
        def node(i,j):
            return a[i,j],uvsz*V(.5+x[i]*.493,.5+z[j]*.49)
        for i in range(nx):
            for j in range(nz):
                q,t=zip(node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1))
                m.face(q,BASE if s<0 else (LINEN if l==2 else 'ffffff'),s*Y,uv=t,smooth=s)
        perimeter=[(k,0) for k in range(nx)]+[(nx,j) for j in range(nz)]+[(k,nz) for k in range(nx,0,-1)]+[(0,j)for j in range(nz,0,-1)]
        rims.append(np.array([a[i,j]for i,j in perimeter]))
    lo,hi=rims
    center=(lo+hi)*.5
    tangent=np.roll(center,-1,0)-np.roll(center,1,0)
    away=np.cross(Y,tangent)
    away/=np.linalg.norm(away,axis=1,keepdims=True)
    rows=[(lo,BASE)]
    if not l:rows.extend([(center+away*.006-Y*.00157,TRIM),(center+away*.006+Y*.00157,LINEN)])
    rows.append((hi,BASE if not l else TRIM))
    for (a,shade),(b,c) in zip(rows,rows[1:]):
        for i in range(len(a)):
            pts=[a[i-1],b[i-1],b[i],a[i]]
            m.face(pts,[shade,c,c,shade],uv=uvbox(*(uvsz*.44),4,4),smooth=5)
    return m
def make(add):
    add('feather-pillow','Embroidered feather pillow','Textiles',
        'bed pillow down cushion ticking pillowcase linen embroidery guest cottage flowers bolster',
        'A softly filled case with a stitched sprig border at the left seam, pinched corners and a piped edge. Place on a mattress. Turn one of a pair 180 degrees.',
        pillow,(26.,35.),base=('near','Close'),states=[
        ('room','Room','Fewer folds and a simpler seam.',lambda:pillow(1)),
        ('distant','Distant','Pale fabric with a rolled edge.',lambda:pillow(2))],
        summary='One closed mesh. The top, seam and flat bottom are modelled. A repeating yarn normal uses its own texture coordinates.')
    add('pillow-pair','Pillows turned out','Textiles','bedding pillows pair double bed linen',
         'Two pillows centred on the mattress, each embroidered end facing out.',
         [part('feather-pillow',-.366,0.,.012,1.68),part('feather-pillow',.366,0.,-.007,177.66)],(32,27))
