"""Square-bottom paper bag. Fold the two pleats toward each other, close the
mouth and roll the top toward +Z. The underside of the rolled paper also catches light.
"""
from pavers import cloud,ramp
from finish import Pixels
from floors import quantise
from mesh import *
from shapely import Polygon,constrained_delaunay_triangles
from colors import *
import random

@lru_cache(None)
def paper(n=192,seed=349,colour='f1d69b',stripe='9b3528'):
    y,x=np.mgrid[0:n,0:n]+.5
    u=x/n;v=y/n
    grain=cloud(n,seed,[(.76,.31),(.55,1.4),(.43,5.1)])
    spots=cloud(n,seed+1,[(.64,8.31),(.72,3.33)])
    wash=cloud(n,seed+2,[(.47,4.1),(.86,24.31)])
    q=random.Random(seed)
    fibers=0.
    # A few long stress lines with a light edge and a dark return.
    for j in range(44):
        a=q.uniform(-pi,pi)
        f=u-q.random();g=v-q.random()
        d=f*cos(a)+g*sin(a)+grain*.00068
        along=(f*sin(a)-g*cos(a))/q.uniform(.043,.362)
        w=d/q.uniform(.0037,.016)
        fibers+=np.exp(-w*w-along*along)*w*q.uniform(-38,38)
    ink=abs(u-.5)+grain*.00082+.00072*spots
    face=np.maximum(ramp(ink,.401,.406)*(1-ramp(ink,.439,.442)),ramp(ink,.373,.377)*(1-ramp(ink,.38,.385)))
    face*=np.clip(.94+grain*.049+spots*.031,.19,1)
    col=rgb(colour)*(1-face[:,:,None])+rgb(stripe)*face[:,:,None]
    col+=(grain*4+wash*5+spots*2+fibers-23*ramp(-grain,1.48,2.4))[:,:,None]
    return quantise(col)

def sheet(m,ps,uv,c,normal):
    m.face(np.asarray(ps)/1000,c,normal,uv=np.asarray(uv)*m.paint.pixels.width)
def bag(opened=False,far=False):
    texture=paper()
    if far:texture=texture.convert('RGB').resize((64,64),Image.Resampling.LANCZOS).quantize(64)
    m=Mesh(paint=Pixels(texture),rough=.869,ao=.033,both=True)
    # height, half width, depth/2, side inset, shift in X and Z, widthwise tension, light.
    rows=[(0,100,79,0,0,0,0,.808),
          (19,103,77,2,-.4,.7,4,.963),
          (63,102,76,10,1.3,.76,7,1),
          (104,105,72,21,-1,.95,6.8,.987)]
    if opened:
        rows+=[(167,104,71,16,2,.87,7,.94),(203,104,70,12,-2,1.94,7,1),
               (263,109,72,14,-.91,1.2,8.1,1)]
    else:
        rows+=[(149,107,48,48,1.6,1.28,7.6,.891),
               (185,104,11,69,-1,1.21,2,.77),
               (201,105,1.8,71,-2,.74,.4,.884)]
    if far:rows=[rows[i] for i in [0,3,5,6]]
    xx=[-1.,0,1.] if far else [-1.,-.563,.052,.537,1.]
    rings=[]
    for j,(h,w,d,inset,dx,dz,bulge,b) in enumerate(rows):
        end=j==len(rows)-1
        faces={}
        for k in [-1,1]:
            edge=[]
            for i,g in enumerate(xx):
                noise=sin(g*17+j*1.27+k*2.6)
                bump=bulge*(.93+.49*noise)*(1-g*g)
                skew=(2.1*g+1.7*noise)*(j/(len(rows)-1))**2 if h else 0
                if h and not end:skew+=5*noise*(1-g*g)
                if end:skew=4.57*g+(0 if not opened else 3.1*k)*sin(g*6+.8)
                edge.append((V(dx+g*w,h+skew,dz+k*(d+bump)),
                             V(.5+.482*g,.977-.95*(h+skew)/265),
                             tint('fff9f2',b*(1+.033*noise))))
            faces[k]=edge
        sides={}
        for k in [-1,1]:
            def edge(q):return faces[q][0 if k==-1 else -1]
            middle=V(dx+k*(w-inset),h+(k*4.57*(1-inset/w) if end else 1.41*k if h else 0),dz)
            sides[k]=[(p,V(.5+.242*i,.977-.95*p[1]/265),c)
            for i,(p,c) in enumerate([(edge(-1)[0],edge(-1)[2]),
                (middle,tint('e5cbab',b*(.74 if inset>21 else .972))),
                (edge(1)[0],edge(1)[2])],-1)]
        ring=([faces[k] for k in [-1,1]]+[sides[k] for k in [-1,1]])
        if rings:
            for f,edge in enumerate(ring):
                low=rings[-1][f]
                for i in range(len(edge)-1):
                    pts=[low[i],low[i+1],edge[i+1],edge[i]]
                    if (j+i+f)%2:pts=pts[1:]+pts[:1]
                    sheet(m,*zip(*pts),[-Z,Z,-X,X][f])
        rings.append(ring)
    sheet(m,[[-100,0,-79],[100,0,-79],[100,0,79],[-100,0,79]],uvbox(.13,.09,.65,.78),'decbbf',-Y)
    if opened:return m
    # Folded-over lip. A ribbon rolled from the near rim, its two ends pressed flat.
    old=[p for p,v,c in rings[-1][1]]
    back=[p for p,v,c in rings[-1][0]]
    # The seal follows the footprint of the top pleat. A rectangular cap here
    # would bridge over both gussets, leaving two open triangular pockets.
    outline=back+[rings[-1][3][1][0]]+old[::-1]+[rings[-1][2][1][0]]
    contour={(x,z):V(x,y,z) for x,y,z in outline}
    for t in constrained_delaunay_triangles(Polygon(list(contour))).geoms:
        ps=[contour[q] for q in list(t.exterior.coords)[:-1]]
        sheet(m,ps,[(.5+.482*(x+2)/105,.21+.003*z) for x,y,z in ps],ivory,Y)
    for j,(h,d,w,b) in enumerate([(2,5,0,.985),(-1,10,0,1),(-32,35.57,-2,.974),(-35,34.7,-2,.816)]):
        if far and j in [0,3]:continue
        p=[p0+V(w*x,h+.9*sin(6*x+.4)*j,d+(.74*cos(4*x-.1)-.86*x)*j) for x,p0 in zip(xx,[p for p,v,c in rings[-1][1]])]
        for i in range(len(xx)-1):
            sheet(m,[old[i],old[i+1],p[i+1],p[i]],
                uvbox(.5+xx[i]*.482,.187-j*.032,(xx[i+1]-xx[i])*.482,.035 if j!=2 else .145),
                tint('fffefa',b),[Y,Y+Z,Z,-Y][j])
        old=p
    return m

def make(add):
    add('bun-bag','Striped paper bag','Containers','bakery paper bag groceries roll parcel goods lunch bread folded gusset flour',
        'A flower bun fits through the wide mouth. Base centre pivot. The rolled lip faces forward.',
        bag,(36,21),base=('folded','Folded down'),states=[
            ('open','Open','An empty, standing bag. Red stripes mark the two edges.',lambda:bag(True)),
            ('distant','Distant','Closed and pressed flat at the top for a display or a van shelf.',lambda:bag(False,True))])
