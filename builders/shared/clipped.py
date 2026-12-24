"""A few cut profiles for an evergreen a street or two away.
Orthographic projection straight from the close mesh. Colour and
coverage only. Keep the top contour in the sky for a raking view,
and at least one overhead section for bird's-eye views.
"""
from yewbed import *
from mesh import Mesh
from PIL import Image
from redaril import bleed
from functools import lru_cache
HEIGHT=4.481
BREADTH=2.367
FRAME=[(304,256,75,172),(126,128,40,92)]
def poses(l):
    count=3 if l==3 else 2
    for j in range(count):
        a=180*j/count
        yield lens(a,.0,HEIGHT*.5,(BREADTH,HEIGHT))
    yield lens(.0,90.,2.416,(BREADTH,BREADTH))
def cuts(l):
    a,b,w,h=FRAME[l-3]
    for j,c in enumerate(poses(l)):
        if np.dot(c.eye,Y)>.8:
            x0=0;y0=h+7
            width=height=b-h-10
            yield (x0+3,y0,width,height),c
        else:yield (3+(w+6)*j,3,w,h),c
@lru_cache
def foliage(l):
    w,h,_,_=FRAME[l-3]
    image=Image.new('RGBA',(w,h))
    for (x,y,u,v),cam in cuts(l):
        p=print_model().image(cam,u,v,4 if l==3 else 5)
        image.paste(p,(x,y))
    return bleed(image,.137 if l==3 else .151)
# A small upper cut closes the view between the crowns. Its rim
# sits low. A full-height cone would add a second, stiff crown
# in profile just behind the printed outline.
APEX=[2.249,2.397]
EDGE=[1.083,1.164]
WIDTH=[.891,.946]
CORRUGATE=[.277,.219]
def stand(l=3):
    m=Mesh(rough=.768,paint=Pixels(foliage(l)),both=True,cut=True)
    for j,((x,y,w,h),c)in enumerate(cuts(l)):
        def face(poly):
            p=[c.focus+c.h*(u*c.width)+c.up*((v-.5)*c.height)for u,v in poly]
            uv=[V(x+(.5+u)*w,y+(1.-v)*h)for u,v in poly]
            # The curved normal avoids one broad shade on an entire
            # face of the crown. Keep the base of the trunk vertical.
            normals=[unit(c.eye+c.h*(1.117*u)+c.up*(.396*v)) for u,v in poly]
            m.face(p,'ffffff',side=c.eye,uv=uv,norm=normals)
        if c.eye@Y>.8:
            # A tent of small sectors, tapered to a lower branch
            # at the outside. Avoid a horizontal edge as seen from
            # the path. Preserve the cut from the axial projection.
            k=8 if l==4 else 12
            radius=.478 if l==4 else .496
            ring=[np.array([cos(t),sin(t)]) for t in np.arange(k)*tau/k+.029]
            peak=V(-.0124,APEX[l-3],-.074)
            for q,t in zip(ring,ring[1:]+ring[:1]):
                def foot(r):
                    height=EDGE[l-3]+CORRUGATE[l-3]*r[0]*(1.-4.*r[1]*r[1])+.062*r[1]
                    return radius*c.width*WIDTH[l-3]*(c.h*r[0]+c.up*r[1])+height*Y
                def tex(r):return V(x+w*(.5+radius*r[0]),y+h*(.5-radius*r[1]))
                a,b=foot(q),foot(t)
                uv=[tex(np.array([.0,.0])),tex(q),tex(t)]
                m.face([peak,a,b],'ecf0e7',side=Y,uv=uv,smooth='upper')
            continue
        if l==4:
            face([(-.5,.0),(.5,.0),(.5,1.),(-.5,1.)])
        else:
            stats=[(.0,.084),(.077,.084),(.122,.5),(.725,.5),(1.,.21)]
            for (v,q),(b,f)in zip(stats,stats[1:]):
                face([(-q,v),(q,v),(f,b),(-f,b)])
    return m
