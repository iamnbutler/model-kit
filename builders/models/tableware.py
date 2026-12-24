"""Hotel service. A shallow side plate with a flat well and matching silver."""
from mesh import *
from colors import *
from build import part
from layout import placed
from joinery import grain
import random

bone='fff5da'
steel='bcc6d0'
silver='f5ede0'
sterling='e1dbcb'
nickel='8494a1'

def striped(far=False):
    # Paint both rings across an 8-pixel register. The cheap state retains the print.
    tape=Paint(8,128,ss=4)
    for y,w,c in [(32,10,cobalt),(65,4,blue)]:
        tape.fill((0,y-w/2,7,y+w/2),c)
    m=Mesh(ao=.011,rough=.318,paint=tape)
    n=12 if far else 18
    line=[(59,0,'d5b487'),(65,5,bone),(83,6,bone),(110,18,ivory),(113,21,bone),(112,24,cream),
        (102,23,ivory),(93,13,bone),(84,9,bone)]
    if far:line=[line[i] for i in [0,2,5,6,8]]
    rows=[]
    for r,h,c in line:rows.append(([V(x*r,h,z*r)*.001 for x,z in circle(n)],c,r))
    start=2 if far else 5
    for j,((a,c,r0),(b,d,r1)) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            k=(i+1)%n
            v,w=13+(112-r0)*4.57,13+(112-r1)*4.57
            pts=[a[i],b[i],b[k],a[k]]
            t=[(4,v),(4,w),(4,w),(4,v)] if start<=j<start+2 else None
            m.face(pts,[c,d,d,c],uv=t,smooth='base' if j<start-1 else 'lip' if j<start else 'well')
    m.face(rows[0][0],rows[0][1],-Y)
    m.face(rows[-1][0],bone,Y)
    return m

def spine(m,rings,n=6,ends=True):
    # Run the long axis down Z. Y is the height of a section's centre.
    rows=[]
    for z,x,y,w,h,c in rings:
        ps=[V(x+a*w,y+b*h,z)*.001 for a,b in circle(n,pi/2)]
        rows.append((ps,c))
    for (a,c),(b,d) in zip(rows,rows[1:]):
        for i in range(n):
            j=(i+1)%n
            m.face([a[i],a[j],b[j],b[i]],[c,c,d,d])
    if ends:m.face(rows[0][0],rows[0][1],-Z)
    m.face(rows[-1][0],rows[-1][1],Z)

def knife():
    m=Mesh(rough=.412,metal=.284,ao=.008)
    spine(m,[(-109,-2.8,1.7,1.9,.75,silver),(-106,-2.3,1.56,7,.85,silver),
        (-97,-1,1.26,11.8,1.26,steel),(-68,-1.6,2.43,12,1.14,sterling),
        (-22,.2,4.88,9.4,1.45,silver),(-7,3.2,5.43,5.6,1.85,nickel),(6,1.4,5.65,4.2,2.3,steel)],6)
    spine(m,[(2,0,5.7,5,4.6,bronze),(5,0,5.8,7.7,5.5,gilt),(9,0,5.6,7.7,5.6,brass),
         (10,0,5.6,7.3,5.4,gold),(11,0,5.4,7.4,5.3,sand),(16,0,5.4,7.3,5.1,bone),
         (58,1,5.41,7.9,5.41,bone),(88,-.6,5.74,9.2,5.74,'f7deb4'),
         (99,-.7,5.94,9.7,5.94,bone),(105,-1,5.88,7.5,4.7,straw)],8)
    for z in [.023,.085]:
        m.cylinder((0,.009,z),(0,.0115,z),.00155,brass,6,caps=(False,True))
    return m

def spoon():
    m=Mesh(rough=.29,metal=.638,ao=.009)
    n=12
    rows=[]
    for r,h,c in [(.36,0,nickel),(.78,.003,steel),(1,.0097,silver),(.93,.0098,silver),(.66,.0032,steel),(.29,.0013,sterling)]:
        rows.append(([V(x*r*.0144*(1-z*.22),h,z*r*.022-.047) for x,z in circle(n)],c))
    for k,((a,c),(b,d)) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            j=(i+1)%n
            m.face([a[i],b[i],b[j],a[j]],[c,d,d,c],smooth='in' if k>2 else 'out' if k<2 else None)
    m.face(rows[0][0],nickel,-Y)
    m.face(rows[-1][0],sterling,Y)
    spine(m,[(-29,0,8.6,1.9,.74,nickel),(-23,0,9.8,2.21,.95,silver),(-6,0,10.24,2.44,1.35,sterling),
       (32,0,5.95,3.6,1.3,steel),(51,0,2.56,6.21,1.61,silver),(57,0,1.71,6.5,1.71,silver),
       (64,0,1.44,4.7,1.44,steel),(67,0,1.38,1,1,silver)],6)
    return m

def paddle():
    m=Mesh(ao=.019,paint=grain(),rough=.763)
    # A tongue is cut out at the grip. Leave a real hole through the wood.
    x0=.191
    corners=[V(-.242,0,-.154),V(.138,0,-.154),V(.151,0,-.139),V(.151,0,-.058),V(.171,0,-.039),V(.236,0,-.039),
         V(.255,0,-.02),V(.255,0,.02),V(.236,0,.039),V(.171,0,.039),V(.151,0,.058),V(.151,0,.139),V(.138,0,.154),
         V(-.242,0,.154),V(-.256,0,.14),V(-.256,0,-.14)]
    center=V(x0,0,0)
    def uv(ps):return [(132+p[0]*425,71+p[2]*74) for p in ps]
    # The paddle body and grip meet on a straight line. Triangulate the two
    # horizontal faces as a constrained polygon to keep the concave grip tidy.
    from shapely import constrained_delaunay_triangles
    from shapely.geometry import Polygon
    eye=[center+V(.012*x,0,.012*z) for x,z in circle(10)]
    shape=Polygon([(x,z) for x,_,z in corners],[[(x,z) for x,_,z in eye]])
    for g in constrained_delaunay_triangles(shape).geoms:
        for y,c,side in [(0,oak,-Y),(.024,'e4b06e',Y)]:
            ps=[V(x,y,z) for x,z in list(g.exterior.coords)[:-1]]
            m.face(ps,c,side,uv(ps))
    for pts in (corners,eye[::-1]):
        for p,q in zip(pts,pts[1:]+pts[:1]):
            m.face([p,p+Y*.024,q+Y*.024,q],oak,uv=uvbox(34,119,min(206,np.linalg.norm(q-p)*1043),20))
    return m

def make(add):
    add('rim-plate','Blue line side plate','Kitchen','plate morning breakfast dinner side blue rim hotel dish china porcelain',
        'A pair of cobalt lines on warm hotel china, with a flat well 9 mm above the table.',
        striped,(26,42),states=[('distant','Distant','A reduced profile for stacks and tables across the room.',lambda:striped(far=True))])
    add('butter-knife','Bone-handled butter knife','Kitchen','breakfast knife table butter cutlery silver handle butter spread kitchen',
        'A broad, blunt silver blade in a riveted handle. The handle points towards +Z.',knife,(59,49))
    add('salt-spoon','Small silver spoon','Kitchen','tea salt coffee silver spoon sugar egg cutlery plate kitchen',
        'A dished bowl, a curved stem and a flared handle, sized for breakfast eggs and salt.',spoon,(64,43))
    add('bread-paddle','Bread board','Kitchen','cutting board bread bakery wooden paddle board baker wood grain handle',
        'A thin board with a finger hole in the grip. Place a loaf 24 mm above the counter.',paddle,(33,42))
    add('eggs-and-toast','Egg and toast','Food','breakfast toast blue rim plate egg silver spoon kitchen morning butter knife',
        'A brown egg in a sprigged cup, toast, butter and the cracked shell beside a knife and spoon.',
        [part('rim-plate'),*placed('buttered-toast',-.005,.009,0,12),*placed('soft-boiled',-.133,0,-.094),
         part('butter-knife',.143,0,.006,-8),part('salt-spoon',-.146,0,.037,4),
         part('shell-cap',-.143,0,-.046,34),part('bread-crumbs',.068,.009,.004,-5,.47)],(12,55))
    add('loaf-and-board','Bread for the table','Food','bread sandwich tin half loaf sliced board baker tray breakfast crumbs',
        'A cut loaf on a paddle with two slices and a little spray of crumbs.',
        [part('bread-paddle'),part('tin-loaf',-.137,.024,-.04,81),
         part('tin-slice',.064,.024,-.003,-12,state='fresh'),part('tin-slice',.067,.04,.01,7,state='fresh'),
         part('bread-crumbs',-.031,.024,.072,44),part('butter-knife',-.106,.024,.111,83)],(33,33))
