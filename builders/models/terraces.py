"""Two metre room grid. Front centre street pivot. 240 mm thick walls.
The clear ground floor is six by eight metres. Cap it with a stacking storey.
"""
from mesh import *
from mortar import white,yardstone,facade,stone,grit
from finish import Pixels
from colors import *
from build import part
import random

W,D=3.238,8.48
sill=.24
opening=3.04
lift=3.24
course=3.
def lines(m,origin,right,w,h,palette,*,style='render',skip_e=False):
    # Outer and inner faces, with separate UVs. Interior bays retain the
    # standard 2.80 m headroom. Omit all closed ends and hidden wall caps.
    a=origin; b=origin+right*w
    axis=np.cross(right,Y)
    thickness=.238 if abs(axis[0])>.5 else .24
    j=axis*thickness
    facade(m,a,right,w,h,palette,style)
    facade(m,b-j,-right,w,h,'faefd9','render',flip=True)
    for pt,sgn in [(a,-1),(b,1)]:
        if skip_e:continue
        m.face([pt,pt+Y*h,pt+Y*h-j,pt-j],tint(palette,.84),right*sgn,uvbox(12,15,22,231))
def wallblock(m,bottom,h,style,shade,full=True):
    # One closed loop. No doubled returns or foundation faces beneath it.
    for orig,d,w in [(V(-W,bottom,0),X,W*2),(V(W,bottom,0),-Z,D),
                      (V(W,bottom,-D),-X,W*2),(V(-W,bottom,-D),Z,D)]:
        facade(m,orig,d,w,h,shade,style)
def plate(m,y,w,total,style='sandstone',up=1,tone=white):
    k=round(total/3.6)
    for i in range(k):
        for x in [-w*.5,w*.5]:
            u,v,r,h=(260,4,248,248) if style=='sandstone' else (14,14,240,236)
            m.plane(V(x,y,-total*(i+.5)/k),w,total/k,tone,Y*up,X,uvbox(u,v,r,h))
def ground(kind='return',style='render'):
    m=Mesh(ao=.215,paint=yardstone(),rough=.87)
    wallblock(m,0,.24,'block','dbd6d4')
    m.plane(V(0,0,-D/2),W*2,D,'806754',-Y)
    plate(m,.24,W,D,tone='deb992')
    if kind=='blank':
        lines(m,V(-W,sill,0),X,2*W,2.8,white,style=style)
    else:
        # Quoins border the 5.84 m front opening.
        for s in (-1,1):
            a=V(-W if s<0 else 2.92,sill,0)
            facade(m,a,X,W-2.92,2.8,'fff6e9','sandstone',splits=1)
            lo=V(s*2.92,sill,0)
            m.face([lo,lo+Y*2.8,lo+Y*2.8-Z*.24,lo-Z*.24],white,-X*s,uvbox(14,14,24,235))
            facade(m,V(s*3 if s<0 else 2.92,sill,-.24)+X*(.08 if s<0 else .08),-X,.08,2.8,white)
    # Side insets are closed by any 2 m interior bay, set back 18 cm.
    for side in (-1,1):
        cut=kind=='return' and side==-1 or kind=='reverse' and side==1
        x=W*side
        pairs=[(0.,.24),(2.24,4.24),(6.24,D)] if cut else [(0.,D)]
        for a,b in pairs:
            o=V(x,sill,-(a if side==1 else b)); r=-Z*side
            if b-a>.25:
                facade(m,o,r,b-a,2.8,white,style)
            else:
                m.face([o,o+r*(b-a),o+r*(b-a)+Y*2.8,o+Y*2.8],white,X*side,uvbox(260,4,25,248))
            lo=max(.24,a);hi=min(D-.24,b)
            if hi>lo:facade(m,V(3*side,sill,-(hi if side==1 else lo)),-r,hi-lo,2.8,'ffeacc',flip=True)
            for z,sg in ((a,1),(b,-1)):
                if z in (0,D):continue
                p=V(x,sill,-z);v=X*(-side*.238)
                m.face([p,p+v,p+v+Y*2.8,p+Y*2.8],white,sg*Z,uvbox(14,14,20,236))
    # Rear entry for a handcart. Frame is compatible with two metre room bays.
    for a,b in [(-W,1),(3,W)]:
        w=b-a
        if w>1:facade(m,V(b,sill,-D),-X,w,2.8,'f5eac8',style)
        else:
            p=V(b,sill,-D)
            m.face([p,p-X*w,p-X*w+Y*2.8,p+Y*2.8],white,-Z,uvbox(260,4,24,248))
        if a<1:facade(m,V(-3,sill,-D+.24),X,4,2.8,'ffeacc')
        x=a if a==3 else b
        o=V(x,sill,-D)
        m.face([o,o+Z*.24,o+Z*.24+Y*2.8,o+Y*2.8],white,X*(1 if x==1 else -1),uvbox(14,14,21,235))
    plate(m,3.04,W,D,'render',-1,'fff4db')
    # An exposed rim hides wall thickness from above in the cutaway view.
    for z in (-.12,-D+.12):m.plane(V(0,lift,z),W*2,.24,'f6dcc3',Y,X,uvbox(6,405,239,23))
    for x in (-3.119,3.119):m.plane(V(x,lift,-D/2),.238,D-.48,'f6dcc3',Y,X,uvbox(6,405,24,100))
    wallblock(m,3.04,.2,'cut','eddece')
    # Coping and a narrow painted drip below. Mount the blind in front.
    for z,s in [(0,1),(-D,-1)]:
        stone(m,(0,3.177,z+.064*s),(6.472,.124,.128),'faeddf',skip='z' if s==1 else 'Z')
        m.box((0,3.097,z+.041*s),(6.46,.044,.082),'564d46',skip='Yz' if s==1 else 'YZ')
    return m

def ground_far():
    src=ground()
    # Omit the hidden interior and surround. Keep the footprint, the high
    # ground course, the trim and the four cut-outs for the front and doorways.
    m=Mesh(paint=src.paint,rough=.863)
    for face in src.faces:
        p,c,uv,norm,n,sm=face
        if np.allclose(p[:,2],0) and n@Z>.999 or np.allclose(p[:,2],-D) and n@Z<-.999 or any(
             np.allclose(p[:,0],k*W) and k*n@X>.999 for k in [-1,1]):
            m.faces.append(face)
    m.paint=Pixels(src.paint.image().convert('RGB').resize((128,128),Image.Resampling.LANCZOS).quantize(96,dither=Image.Dither.NONE))
    for f in m.faces:f[2][:]*=.25
    return m

def upper(style='render',far=False):
    m=Mesh(ao=.22,paint=yardstone(),rough=.88)
    wallblock(m,0,course,style,white)
    m.plane(V(0,0,-D/2),6,8,'baa58e',-Y)
    plate(m,course,W,D,tone='b3a488')
    if not far:
        # Dressed alternating end stones on both elevations. Never wider than
        # the lot, so a shared party wall can meet its neighbour directly.
        rng=random.Random(61)
        if style!='brick':
            for j in range(9):
                for s in (-1,1):
                    w=.283 if j%2 else .417
                    x=(W-.01-w*.5)*s
                    for z,t in [(0,1),(-D,-1)]:
                        stone(m,(x,(j+.5)*.3,z+.013*t),(w,.292,.026),'fff9ec',skip='z' if t==1 else 'Z',rng=rng)
        else:
            for z,t in [(0,1),(-D,-1)]:
                stone(m,(0,.088,z+.025*t),(W*2-.017,.155,.05),'f6ead2',skip='z' if t==1 else 'Z',rng=rng)
        for z,t in [(0,1),(-D,-1)]:
            stone(m,(0,2.935,z+.043*t),(W*2-.01,.114,.086),'fff7e2',skip='z' if t==1 else 'Z',rng=rng)
            m.box((0,2.854,z+.03*t),(W*2-.014,.047,.06),'766453',skip='z' if t==1 else 'Z')
    if far:
        tiny=yardstone().image().convert('RGB').resize((128,128),Image.Resampling.LANCZOS)
        m.paint=Pixels(tiny.quantize(colors=96,dither=Image.Dither.NONE))
        for f in m.faces:f[2][:]*=.25
    return m
def step_far():
    m=Mesh(ao=.12,rough=.86)
    for y,h,d,w in [(.0495,.099,.98,2.154),(.1695,.141,.698,2.062)]:
        m.box((0,y,d/2),(w,h,d),'af9474',tones={'Y':'d6b889'},skip='yz')
    return m
def step():
    p=Paint(256,128)
    grit(p,(0,0,255,127),('aa9782','c9b69d'))
    m=Mesh(ao=.184,rough=.86,paint=p)
    rng=random.Random(71)
    # 2.16 m wide stoop with a slightly cupped, worn front, and clipped corners.
    def slab(y0,y1,w,a,b,bevel,sag,col):
        pts=[(-w,a),(w,a),(w,b-bevel),(w-bevel,b),(.36,b-.006),(.16,b-.009),(-.18,b-.008),(-w+bevel,b),(-w,b-bevel)]
        ring=[(x,y1-(1 if i in (4,6) else 1.41 if i==5 else 0)*sag,z) for i,(x,z) in enumerate(pts)]
        edge=[(x*(1+.008/w),y-.012,z+.009 if z>a else z) for x,y,z in ring]
        base=[(x,y0,z) for x,y,z in edge]
        # Explicit triangles keep the shallow dish below the lip.
        c=V(0,y1-sag*.51,(b+a)*.5)
        for i,r in enumerate(ring):
            j=(i+1)%len(ring)
            pts=[c,r,ring[j]]
            m.face(pts,col,Y,uv=[(128+x*104,6+94*(b-z)) for x,y,z in pts])
            if i==0:continue
            n=ring[i]+np.array(ring[j])-2*c
            m.face([r,ring[j],edge[j],edge[i]],tint(col,1.04),n+Y*.45,uvbox(rng.uniform(9,90),17,114,2))
            m.face([base[i],base[j],edge[j],edge[i]],tint(col,.877),n,uvbox(rng.uniform(8,84),31,141,19))
    slab(0,.099,1.074,0,.984,.078,.002,'e9dece')
    slab(.099,.24,1.027,0,.696,.063,.004,'fff7dd')
    return m
def make(add):
    add('street-shell','Ground floor with shop opening','Architecture','terrace shopfront corner artisan passage 2m room street shell walls floor',
        'Street-centre pivot. Fit a 5.84 m frontage and two 2 m bays along the left return. Add a rear door on X 2. Interior floor at 24 cm. Stack the next floor at 3.24 m.',
        ground,(-34,19),base=('left','Left return'),states=[
            ('right','Right return','The side openings face +X. The yard door stays on X 2.',lambda:ground('reverse')),
            ('middle','Mid terrace','Blank sides fit between neighbours on a 6.48 m pitch.',lambda:ground('middle')),
            ('brick','Brick walls','Red brick party walls and yard elevation. No side openings.',lambda:ground('middle','brick')),
            ('distant','Distant left return','A hollow skin around the entrance and side openings, for closed exterior views.',ground_far)])
    add('upper-storey','Limewash with dressed quoins','Architecture','terrace upper house stackable facade ashlar plaster brick street',
        'Three-metre upper floor on a 6.48 by 8.48 m lot. Hang windows at Z zero and −8.48. The flat sides allow another house on the same pitch.',
        upper,(-32,21),base=('lime','Limewash'),states=[
            ('brick','Fired brick','A running bond with a stone string course.',lambda:upper('brick')),
            ('stone','Coursed stone','Staggered sandstone with long and short corner stones.',lambda:upper('sandstone')),
            ('distant','Distant','Limewash only. Use with the simple sash card.',lambda:upper(far=True))])
    add('high-step','Worn stone doorstep','Architecture','step threshold worn stone stoop stair terrace entrance shop',
        'A wide two-rise stoop. Align the back edge with the wall. The landing is 24 cm high and wears into a shallow hollow.',
        step,(24,29),states=[
            ('distant','Distant','Two simple stone runs with the same rise.',step_far)])
