"""Test dips. The same field controls thickness, pigment and gloss.
No photographs, gradients of scene light or environment in the colour.
Use 8 small patches on the same sheet for the complete family."""
from closework import *
from scipy.spatial import cKDTree
from colors import *
from shapely.geometry import Polygon
import shapely
from build import part
from metalpress import pressing
OXIDES=[
('oyster','e9e2bd','efe9d6','a79c7e'),('straw','eeae39','fcd17c','894321'),
('iron','b95a2b','ef9253','652214'),('oxblood','8d2022','d94236','420e19'),
('ash','a5cbaf','d2deae','499992'),('copper','287571','6fa771','144543'),
('sky','5e9cc2','afc2d0','295f98'),('cobalt','214684','3d7fb6','141d44')]
STEP=48
BUFSIZE=384
@lru_cache(None)
def samples():
    n=BUFSIZE
    y,x=np.mgrid[:n,:n]+.5
    index=np.minimum(7,(x//STEP).astype(int))
    u=x%STEP
    d=cloud(n,321,[(.56,.36),(.51,.83),(.32,2.26)])
    stain=cloud(n,368,[(.391,2.13),(.346,4.61),(.483,12.33)])
    drift=plane_field(n,19,[(.533,.67,2.86),(.39,2.,6.73),(.29,1.45,24.)])
    fall=plane_field(n,667,[(.62,.61,9.24),(.49,1.83,27.84),(.416,1.77,5.42)])
    q=np.random.default_rng(431)
    sample=np.empty((1600,2))
    sample[:,0]=q.uniform(-16,n+22,1600)
    sample[:,1]=q.uniform(-20,179,1600)
    grid=np.stack([x+.43*stain+.16*d,y+.63*drift+.26*d],axis=2)
    gap=cKDTree(sample).query(grid,k=2)[0]
    crazing=1.-ramp(gap[:,:,1]-gap[:,:,0],.19,1.37)
    # First dip has an uneven neck. After drying, another dip pools at
    # the lower edge and over three ridges impressed into the wet body.
    body=rgb('ddbe94')*(.96+.047*stain+.043*d+.025*drift)[:,:,None]
    dots=ramp(-d-stain*.24,1.42,2.76)
    body-=dots[:,:,None]*V(92,84,74)
    marks=np.zeros_like(y)
    for i in range(3):
        for j in range(3):
            w=np.hypot(x%STEP-9-i*2.64,y-14.-2.97*j-.077*d)
            marks+=np.where(i+3*j<=index,1.-ramp(w,.62,1.18),0.)
    body*=(1.-.624*marks[:,:,None])
    low=y-35.-.23*(u-22.)*np.cos(1.61*index)-.67*d-1.31*stain-1.93*fall
    wet=ramp(low,0.,1.53)
    second=ramp(y+.87*drift+1.41*stain-1.513*fall,64.93,68.51)
    waves=y-56.+.23*u+.165*d-1.21*drift
    cuts=sum(np.exp(-((waves-c)/1.12)**2)for c in [0.,8.,16.])
    bloom=ramp(fall*.63+.729*drift+.89*stain,.378,1.84)
    burn=ramp(.49*stain+.44*d-.416*drift,1.01,2.01)
    rim=np.exp(-((u-6.4)/1.69)**2)+np.exp(-((u-41.6)/1.69)**2)+np.exp(-((y-95.8)/2.21)**2)
    pooled=np.clip(.437*second+.484*bloom+.27*cuts+.42*rim+.11*d+.55*burn,0.,.983)
    a,b,c=[np.array([rgb(row[i])for row in OXIDES])[index]for i in (1,2,3)]
    col=a+(c-a)*pooled[:,:,None]
    wash=np.clip(.55*(1.-second)+.12*fall+.084*stain+.028*d+.08*drift-.11*cuts,0.,1.)
    col=col+(b-col)*wash[:,:,None]
    net=crazing*(.86-bloom*.54)
    col*=(1.-.184*net+.052*d-.137*dots)[:,:,None]
    colour=body+(col-body)*wet[:,:,None]
    relief=.000041*d+.000066*stain-.00021*dots-.00085*marks-.001173*cuts
    relief+=wet*(.00071+.000061*drift+.000071*fall+.00038*pooled-.00022*net+.00034*second-.00017*rim)
    rough=.791+.083*stain+.058*d
    rough+=(.116+.071*bloom+.054*cuts+.125*burn+.052*net+.08*rim+.066*d-rough)*wet
    metal=0*x
    ao=1.-.324*marks-.241*cuts-.21*dots
    # Use the upper 128 pixels only, including a brass stud island.
    sel=y>110
    colour[sel]=255
    relief[sel]=0
    metal[sel]=.886
    rough[sel]=.318
    ao[sel]=1.
    def half(a):return np.round(a[:128].reshape(64,2,192,2).mean((1,3))*23)/23
    return quantise(colour[:128]),normals(relief[:128],.00198,.491,False),matte(half(rough),half(ao),half(metal))

def body(l=0):
    img,n,o=samples()
    if l:
        n=None
        img=img.convert('RGB').resize((192,64),Image.Resampling.LANCZOS).quantize(127,dither=Image.Dither.NONE)
    m=Surface(paint=Pixels(img),normal=n,orm=o,repeat=False,occlusion=True,rough=.44,ao=.021)
    m.k=1 if not l else .5
    m.l=l
    return m
def slip(m,index,at=O,angle=0.):
    # Origin at the centre of the hook hole. A little broken arris
    # catches the light. The perforation stays open at room distance.
    ring=[(-30,21),(31,21),(39,12),(39,-135),(32,-144),(-34,-144),(-39,-136),(-39,12)]
    sides=10 if not m.l else 6
    well=circle(sides,pi/2+pi/sides)*7.4
    turn=rot(angle,Z)
    def lift(p,z):return at+.001*(turn@V(*p,z))
    def uv(p):return m.k*V(STEP*index+24+p[0]/2.061,19.4-p[1]/1.87)
    def centre(points,z,c,hint,reverse=False):
        poly=Polygon(points,[well])
        for a in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
            v=np.array(a.exterior.coords)[:3]
            uv0=[uv(p)for p in v]
            if reverse:uv0=[(t[0],m.k*33.+(t[1]-.5*m.k)*.712) for t in uv0]
            m.face([lift(p,z)for p in v],c,hint,uv=uv0)
    narrow=[(x*.953,(y+61.5)*.976-61.5) for x,y in ring] if not m.l else ring
    centre(narrow,5.,'ffffff',Z)
    centre(ring,-5.,'debea8',-Z)
    for i,b in enumerate(ring):
        a=ring[i-1];r=narrow[i-1];s=narrow[i]
        h=turn@np.cross(Z,V(*(V(*b)-V(*a)),0.))
        edge=3.4 if not m.l else 5.
        m.face([lift(a,-5),lift(b,-5),lift(b,edge),lift(a,edge)],'edddcc',h,uv=[uv(a),uv(b),uv(b),uv(a)])
        if not m.l:
            m.face([lift(a,edge),lift(b,edge),lift(s,5.),lift(r,5.)],'ffffff',Z,uv=[uv(a),uv(b),uv(s),uv(r)])
    for i,b in enumerate(well):
        a=well[i-1]
        m.face([lift(a,-5.),lift(b,-5.),lift(b,5.),lift(a,5.)],'ad846e',turn@V(*(-a-b),0.),uv=[uv(a),uv(b),uv(b),uv(a)])
def chip(index,l=0):
    m=body(l)
    slip(m,index)
    # Loose tests carry only their own ink, height and roughness pages.
    def single(im):
        if im is None:return
        dx=im.width//8
        return im.crop((index*dx,0,(index+1)*dx,im.height))
    m.paint=Pixels(single(m.paint.image()))
    m.normal=single(m.normal)
    m.orm=single(m.orm)
    for _,_,uv,*_ in m.faces:uv[:,0]-=STEP*index*m.k
    return m
PINS=[-.441+.126*i for i in range(8)]
ROLL=[-4.,3.,7.,-1.5,5.,-7.,2.,-5.]
def hanging(l=0):
    m=body(l)
    for i,x in enumerate(PINS):
        a=ROLL[i]
        y=.0074*cos(pi/(6 if l else 10))-.00355
        slip(m,i,V(x,0.,.049)-y*rot(a,Z)@Y,a)
        start=len(m.faces)
        pressing(m,[(0,0,'704733'),(3.55,0,'906040'),(3.55,57.,'bb7b3b'),(7.86,58.5,'dea75e'),
                    (8.,61.,'b67533'),(6.4,62.6,'db9648'),(0.,63.1,'fcc674')] if not l else [
                (0,0,'784a34'),(3.55,0,'c49144'),(3.55,58.,'af7241'),(8,58.,'ffbf61'),(8,62,'dd9042'),(0.,62,'e8a34c')],
                8 if not l else 6,axis=Z,at=X*x,phase=pi*.5+radians(a))
        for _,_,uv0,*_ in m.faces[start:]:uv0[:]=(157*m.k,119*m.k)
    return m
def make(add):
    add('oxide-test','Dip test on stoneware','Tools','sample ceramic colour glaze firing kiln test glaze pottery tile slip cobalt green red iron',
        'Each dip deepens toward the foot. Three scoring lines and a punched code in the raw clay. Pivot inside the suspension hole, with the marked surface toward +Z.',
        lambda:chip(7),(18,11),base=('cobalt','Cobalt'),
        states=[(key,key.capitalize(),'Same cut tile with a different oxide wash.',lambda j=j:chip(j)) for j,(key,*_)in enumerate(OXIDES[:-1])],
        summary='The thickness of the double dip, mottling and fine crazing affect both the pigment and the specular response.')
    add('dip-line','Eight hanging glaze trials','Tools','sample ceramic kiln slip pottery test tile colour cobalt oxide iron row studio glaze workshop',
        'Eight different glaze tests on brass pins. Align the pivot with a wall or the face of a rail, 441 mm to either outside pin. +Z faces the room.',
        hanging,(19,14),states=[('room','Room','Lighter samples on the same centres.',lambda:hanging(1))],
        summary='All eight tests and their supports share one material and one draw. Choose a single colour with Dip test on stoneware.')
