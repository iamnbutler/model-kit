"""Whole-cloth pattern from four pieced stars. The dots are short
running stitches. Piece boundaries are tucked into a tangent normal
map. Draw at the final patch size. The repeat is 614.4 mm.
"""
from pavers import *
from scipy.ndimage import gaussian_filter as blur
from scipy.ndimage import map_coordinates
SIZE=.6144
BONE='f2dec2';EGG='fff4db';PUTTY='ccae80'
INK='234d53';FOREST='39685f';JADE='4c8880';SAGE='8faa88'
PINK='d98058';CLAY='b34e34';BERRY='94362d';CORN='f3b557';BLUE='376480'
@lru_cache(None)
def stars():
    n=512
    p=Paint(n,n,ss=2,bg=EGG)
    seams=Paint(n,n,ss=2,bg='000000')
    def patch(points,c):
        p.poly(points,c)
        seams.line([*points,points[0]],'ffffff',1.35)
    def join(a,b,c):
        d=np.linalg.norm(b-a)
        n=max(2,round(d/5.4))
        step=(b-a)/n
        for j in range(n):
            q=a+j*step
            p.line([q+.17*step,q+.76*step],c,1.17)
    for j in range(2):
        for i in range(2):
            m=V(128+i*256,128+j*256)
            a,b,c,d=[(INK,JADE,CLAY,CORN),(BERRY,PINK,FOREST,JADE),
                     (CLAY,PINK,INK,SAGE),(FOREST,JADE,BERRY,CORN)][i+2*j]
            def point(x,y):return m+V(x,y)
            patch([point(-125,-125),point(125,-125),point(125,125),point(-125,125)],a)
            patch([point(-119,-119),point(119,-119),point(119,119),point(-119,119)],BONE)
            for ang in np.arange(4)*pi/2:
                u=V(cos(ang),sin(ang));v=V(-sin(ang),cos(ang))
                def xy(x,y):return m+u*x+v*y
                # Star points assembled from overlaid right triangles.
                patch([xy(0,49),xy(-54,49),xy(-54,107)],a)
                patch([xy(0,49),xy(54,49),xy(54,107)],b)
                patch([xy(0,49),xy(-54,107),xy(54,107)],EGG)
                patch([xy(-107,107),xy(-54,107),xy(-54,54)],b)
                patch([xy(-107,107),xy(-54,54),xy(-107,54)],c)
                patch([xy(0,67),xy(-10,83),xy(0,94),xy(10,83)],d)
                join(xy(-109,112),xy(109,112),a)
                join(xy(-48,55),xy(-48,93),EGG)
                join(xy(-101,95),xy(-98,62),EGG)
                join(xy(-5,52),xy(-46,96),d)
                # Contrast patches have a tiny printed chamomile sprig.
                for loc in [xy(-88,73),xy(-32,64),xy(36,68)]:
                    for k in range(5):
                        t=tau*k/5
                        q=loc+V(4*cos(t),4*sin(t))
                        p.oval([q-2.27,q+2.27],BONE)
                    p.oval([loc-2.54,loc+2.54],CORN)
            # Square centre patch and the eight small petals of a wheel.
            patch([point(-49,-49),point(49,-49),point(49,49),point(-49,49)],a)
            patch([point(0,-49),point(49,0),point(0,49),point(-49,0)],b)
            for k in range(8):
                t=k*pi/4
                u=V(cos(t),sin(t));v=V(-sin(t),cos(t))
                def pt(x,y):return m+u*x+v*y
                p.poly([pt(8,0),pt(17,7),pt(27,6),pt(32,1),pt(27,-5),pt(18,-7)],EGG if k%2==0 else BONE)
                p.line([pt(9,0),pt(17,1),pt(26,0)],c,1.43)
                if k%2:join(pt(47,-3),pt(59,-3),d)
            p.oval([m-10,m+10],c)
            p.oval([m-6,m+6],CORN)
    y,x=np.mgrid[:n,:n]
    warp=cloud(n,927,[(.43,4.72),(.973,25.2)])
    weft=cloud(n,316,[(.54,5.2),(.84,23.9)])
    x=x+.808*warp
    y=y+.764*weft
    def move(c):return map_coordinates(c,[y,x],order=1,mode='grid-wrap')
    creases=move(np.asarray(seams.image().convert('L'),float)/255)
    relief=-.00178*blur(creases,1.1,mode='wrap')-.00568*blur(creases,4.37,mode='wrap')-.0134*blur(creases,10.7,mode='wrap')
    field=cloud(n,730,[(.642,.535),(.38,1.31),(.26,10.8)])
    colour=np.dstack([move(x) for x in np.asarray(p.image().convert('RGB'),float).transpose(2,0,1)])
    colour*=np.clip(1.011+.043*field+.028*warp+.012*weft-.166*creases,.704,1.14)[:,:,None]
    detail=np.sin(x*pi-.67*weft)*np.sin(y*pi-.68*warp)
    rise=relief+.000126*detail+.000091*field
    return quantise(colour),normals(rise,SIZE/n,.437,True)
