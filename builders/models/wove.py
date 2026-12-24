"""Paper surfaces for the drawing table. Point -Z is the bound end.
Put a loose leaf at PAD to show a drawing in progress. Registered at centre.
"""
from mesh import *
from build import part
from finish import Pixels
from smalltype import caps
from pavers import cloud
from floors import quantise
import random

W,D=.148,.210
PAD=.01074
LEAF=.00019
WARM='f5ead3'
COOL='ede6d9'
RED='a25339'
GREEN='344d4c'

@lru_cache(None)
def pulp(w=384,h=544,seed=313):
    """Cold-pressed, irregular fibres with faint horizontal wire marks."""
    rng=np.random.default_rng(seed)
    from scipy.ndimage import gaussian_filter
    coarse=rng.normal(size=(h,w)).astype(np.float32)
    def field(s):
        a=gaussian_filter(coarse,s,mode='wrap')
        return a/a.std()
    fine=rng.normal(size=(h,w)).astype(np.float32)
    wove=np.cos(np.arange(h,dtype=float)*tau*.479)[:,None]
    q=.008*coarse+.003*fine+.008*field(.71)+.003*field(4.2)+.004*field(12.8)+.004*wove
    q+=.005*field((.446,3.2))-.007*field((1.17,.43))
    return q.astype(np.float32)
def stock(w=206,h=292,seed=313,ink=WARM):
    a=rgb(ink)*(1+pulp(w,h,seed)[:,:,None])
    return Image.fromarray(np.clip(a,0,255).astype('uint8')).quantize(17,dither=Image.Dither.NONE)
def sheet(front=None,*,back=None,torn=False,lift=0,w=W,d=D,height=LEAF,cut=False):
    # Separate front and verso, including the paper edge. The solid geometry
    # is useful when holding or turning the leaf and when casting from it.
    if front is None:front=stock()
    sw,sh=front.size
    if back is not None:
        assert back.size==front.size
        twin=Image.new('RGB',(sw*2,sh))
        for j,im in enumerate([front,back]):twin.paste(im.convert('RGB'),(sw*j,0))
        front=twin.quantize(256,dither=Image.Dither.NONE)
    m=Mesh(paint=Pixels(front),rough=.849,cut=cut)
    def uv(a,turn=False):
        u,z=a[0]/w+.5,a[2]/d+.5
        if turn and back is None:return (6,6)
        if turn:u=1-u
        return (.7+(sw-1.4)*u+sw*int(turn),.7+(sh-1.4)*z)
    if not torn and not lift:
        points=[V(x,height,z) for x,z in rect(w,d)]
        m.face(points,'ffffff',Y,uv=[uv(p) for p in points])
        bottom=points-height*Y
        m.face(bottom,'ffffff' if back else 'ebddc1',-Y,uv=[uv(p,True) for p in bottom])
        for j,b in enumerate(points):
            m.face([points[j-1],b,bottom[j],bottom[j-1]],'d3bfa1',b+points[j-1]-height*Y*2)
        return m
    # Concentric runs of triangles between a torn upper edge, the smooth
    # main region and the lifted lower outside corner. Use a constrained
    # triangulation so the top edge never bridges a notch.
    import shapely
    q=random.Random(172)
    pts=[(-w/2,-d/2)]
    if torn:
        for j in range(1,41):
            x=w*(j/41.-.5)+q.uniform(-.00094,.00094)
            r=q.uniform(.00005,.00061)
            if j in [4,11,18,32,33]:r+=q.uniform(.00063,.00189)
            pts.append((x,r-d/2))
    pts+=[(w/2,-d/2)]
    corner=w/2+d/2
    extra=[.032,.021,.013,.007] if lift else []
    pts+=[(w/2,d/2-dx) for dx in extra]+[(w/2,d/2)]
    pts+=[(w/2-dx,d/2) for dx in extra[::-1]]+[(-w/2,d/2)]
    loop=shapely.Polygon(pts)
    def point(x,z):
        a=max(0.,1+(x+z-corner)/.032)
        p=V(x,lift*a*a,z)
        n=unit(Y-(X+Z)*lift*2*a/.032)
        return p,n
    for tri in shapely.constrained_delaunay_triangles(loop).geoms:
        row=[point(*p) for p in list(tri.exterior.coords)[:3]]
        for sg in [1,-1]:
            ns=[n*sg for p,n in row]
            pp=[p+(height*n if sg>0 else O) for p,n in row]
            m.face(pp,'ffffff' if sg>0 or back else 'ecdfc2',Y*sg,
                   uv=[uv(p,sg<0) for p,n in row],norm=ns)
    for j,b in enumerate(pts):
        a,n=point(*pts[j-1]);b,N=point(*b)
        m.face([a,b,b+N*height,a+n*height],q.choice(['d8c9b2','dccbb2','e0d3bf']),np.cross(Y,b-a))
    return m

def wrapper():
    n=512
    p=Paint(n,736,ss=3,bg='203d51')
    buff='efd295';pearl='f7e4b6';orange='dc7952';blue='213748';sage='80a094'
    for a,c,b in [(22,buff,2.81),(27,buff,.72),(34,sage,5.1),(41,buff,1.4)]:
        p.line([(a,49+a),(n-a,49+a),(n-a,736-a),(a,736-a),(a,49+a)],c,b)
    # A split nib between two sprays of leaves. Three colours of printing ink.
    for r,c in [(147,pearl),(144,orange),(134,blue),(131,pearl),(126,blue)]:
        p.oval((256-r,432-r,256+r,432+r),c)
    for i in range(52):
        a=i*tau/52
        v=V(sin(a),cos(a))
        p.line([V(256,432)+v*79,V(256,432)+v*(111 if i%2 else 119)],sage,1.61)
    for k in [-1,1]:
        def f(x,y):return V(256+k*x,432+y)
        p.poly([f(0,-101),f(44,12),f(26,38),f(21,89),f(0,92)],pearl if k==1 else buff)
        p.line([f(0,-98),f(0,1)],blue,3.2)
        p.line([f(23,40),f(0,41)],blue,3.9)
        p.line([f(24,57),f(0,58)],blue,1.8)
        for s in [-1,1]:
            def a(x,y):return f(x,s*y)
            p.line([a(156,89),a(129,132),a(74,160),a(28,168)],buff,2.08)
            for j in range(6):
                x=48+j*22
                y=169-.0039*(x-35)**2
                d=1 if j%2 else -1
                p.poly([a(x-6,y),a(x+5,y+d*12),a(x+32,y-5+d*18),a(x+13,y-3)],sage)
            for x,y in [(9,169),(19,161),(24,178)]:p.oval([*(a(x,y)-6),*(a(x,y)+6)],orange)
    p.oval((247,424,265,442),blue)
    for u in [73,439]:
        for v in [121,659]:
            p.poly([(u-13,v),(u,v-13),(u+13,v),(u,v+13)],orange)
    caps(p,'DRAWING',(256,157),60,pearl,343,bold=1.28,tracking=3.6,serif=True)
    caps(p,'PAPER',(256,232),31,buff,139,tracking=6.7,bold=1.13)
    for k in [-1,1]:
        p.line([(256+98*k,232),(256+155*k,232)],buff,2.3)
        p.oval([*(V(256+86*k,232)-4),*(V(256+86*k,232)+4)],orange)
    caps(p,'48 SHEETS',(256,651),24,pearl,181,tracking=4.16,bold=1.2)
    p.fill((0,0,n,44),'87412d')
    for y in [5,35,40]:p.line([(0,y),(n,y)],'c58149',2)
    return p.image()

@lru_cache
def folio(bound):
    w,h=512,736
    a=wrapper().convert('RGB') if bound else Image.new('RGB',(w,h),'#'+WARM)
    if not bound:
        p=ImageDraw.Draw(a)
        p.rectangle((0,0,w,34),'#944e36')
        p.line((0,29,w,29),'#c88c58',width=2)
        p.line((0,36,w,36),'#c6aa88',width=2)
        for j in range(2,w,7):
            p.line((j,42,j+4,42),'#b9a087',width=1)
    v=np.asarray(a,float)*(1+pulp(w,h)[:,:,None]*(1.36 if bound else .741))
    # UV coordinates in the narrow strip at bottom are the edge of the block.
    rng=np.random.default_rng(453)
    u=rng.uniform(.65,.985,(80,1,1))+rng.normal(0,.022,(80,w,1))
    pages=rgb('fbeacd')*u
    pages[2:7]=rgb('754429')
    pages[7:14]=rgb('ad7847')
    pages[14:16]=rgb('7b4a33')
    pages[74:]=rgb('ede0c0')
    stock=np.clip(np.vstack((v,pages)),0,255).astype('uint8')
    img=Image.fromarray(stock)
    if not bound:img=img.resize((226,361),Image.Resampling.LANCZOS)
    return img.quantize(74 if bound else 39,dither=Image.Dither.NONE)
def pad(bound=False,far=False):
    m=Mesh(paint=None if far else Pixels(folio(bound)),rough=.8)
    w=W+.002
    d=D+.002
    c=V(0,PAD/2,0)
    if far:
        m.box(c,(w,PAD,d),'c5ab84',tones={'Y':'274357' if bound else WARM,'Z':'e3d2af','z':'9b5b39'})
        return m
    sx,sy=V(*m.paint.image().size)/[512,816]
    u=np.array(uvbox(1,1,510,734))*[sx,sy]
    # The side texture runs bottom to top. The spine wraps the back.
    border=np.array(uvbox(4,814,488,-77))*[sx,sy]
    m.box(c,(w,PAD,d),'ffffff',uvs={'Y':u,'Z':border,'X':border,'x':border,'y':[(sx*21,sy*809)]*4,'z':[(sx*21,sy*809)]*4},
          tones={'y':'99643f','z':'83442f'})
    return m

def make(add):
    add('drawing-block','Block of drawing paper','Stationery','art stationery book pad paper sketch tablet drawing paper folio desk artist sketchbook',
        'Forty-eight leaves on a card back. Bound at −Z, facing the seated reader. Lay a loose sheet at Y 10.74 mm.',
        pad,(-19,49),base=('blank','Ready to draw'),states=[
          ('covered','Printed wrapper','Indigo paper cover with a split nib engraved in three colours.',lambda:pad(True)),
          ('distant','Distant','A single box of blank paper and cloth spine.',lambda:pad(False,True))],
        summary='A single 12-triangle box. Front, paper edges and card occupy one opaque material.')
    add('wove-sheet','Ivory drawing paper','Stationery','paper page sheet loose stationery drawing sketch note leaf wove artist tear',
        'Loose ivory leaf, 148 × 210 mm, underside at zero. The short edge at −Z is the top. Thickness 0.19 mm.',
        sheet,(12,46),base=('flat','Flat'),states=[
            ('torn','Torn off','Irregular top edge with a raised lower corner.',lambda:sheet(torn=True,lift=.0059)),
            ('deckle','Deckle edge','Flat with the same torn top edge for stacking.',lambda:sheet(torn=True))],
        summary='Separate recto, verso and edges. The raised corner uses five samples across a 32 mm bend.')
