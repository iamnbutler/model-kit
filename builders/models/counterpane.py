"""A double counterpane with rounded foot corners. Flat patch at the
centre for a tea tray. The same hem remains outside the mattress at all
distances. Origin on the top face of a 1.5 × 2 m mattress. +Z is foot.
"""
from windrose import *
from build import part
# The bend radius exceeds both the thickness and the rounding of the
# mattress, even after corner pleating. Knot positions are in metres.
U=.663
V0=.912
ROLL=.152
CUT=.294
HEAD=-.418
TOP=.039
TRAY=.301
DARK='356863';BIND='b28a54';IVORY='fbecd2'
def field(l):
    c,n=stars()
    if l:
        k=[512,192,96][l]
        c=c.convert('RGB').resize((k,k),Image.Resampling.LANCZOS).quantize([0,93,43][l],dither=Image.Dither.NONE)
        n=None
    return Ground(paint=Pixels(c),normal=n,rough=.872,relief=.734,ao=.063 if l==0 else .029 if l==1 else 0)
def layout(level=0):
    # Pin the tray patch, use larger cells in the flat fields.
    x=np.array([[-.663,-.589,-.511,-.431,-.351,-.268,-.187,-.092,0,.092,.187,.268,.351,.431,.511,.589,.663],
        [-.663,-.555,-.457,-.351,-.165,.0,.165,.351,.457,.555,.663],
        [-.663,-.516,-.351,0,.351,.516,.663]][level])
    z=np.array([[HEAD,-.341,-.254,-.173,-.089,-.012,.068,.148,.213,.294,.36,.447,.537,.61,.697,.773,.849,V0],
        [HEAD,-.301,-.18,-.041,.068,.205,.366,.537,.648,.713,.813,V0],
        [HEAD,-.171,.068,.301,.537,.77,V0]][level])
    d=np.linspace(0,CUT,[7,5,4][level])[1:]
    return np.r_[-U-d[::-1],x,U+d],np.r_[z,V0+d]
def bend(u,v):
    sx=np.sign(u)
    a=max(0.,abs(u)-U);b=max(0.,v-V0)
    x=u-sx*a;z=v-b
    # Continuous square-to-round mapping cuts the two foot corners.
    du=a*sqrt(1.-.5*(b/CUT)**2)
    dv=b*sqrt(1.-.5*(a/CUT)**2)
    ref=V(x+sx*du,z+dv)
    dist=math.hypot(du,dv)
    phi=min(pi/2,dist/ROLL)
    ax=du/(dist+1.e-13);az=dv/(dist+1.e-13)
    # Bloused sides and fractionally wavier folds at the foot.
    h=max(dist-ROLL*pi/2,0.)
    radius=ROLL*sin(phi)+.044*h
    drop=ROLL*(1.-cos(phi))+h
    sweep=math.atan2(du,dv)
    crease=.0087*sin(11*sweep+.22)+.0038*cos(8*sweep-.74)
    flutter=crest(u,v)
    fold=ramp(dist,.014,.261)
    val=fold*(.69*flutter+.78*crease)
    d=radius+val
    bend=V(sx*ax*sin(phi),cos(phi),az*sin(phi))
    base=V(x+d*sx*ax,TOP-drop,z+d*az)
    base[1]+=fold*(.0037*sin(9.13*u+6.71*v)+.0024*cos(17.1*v+u))
    fluff=.0084+.44*flutter+.006*cos(u*8.21+.62*v)*sin(v*8.+u*1.63)
    free=ramp(max((abs(u)-.357)*1.2,abs(v-TRAY)-.232),.013,.219)
    heading=.008*sin(7.17*u+.61)+.0056*cos(17.8*u-2.91)
    hem=ramp(v-HEAD,.0,.122)
    soft=TOP+max(.0,fluff)*free*(1.-.48*fold)+heading*(1.-hem)
    if v<-.212:base[2]+=(1.-hem)*(.009*cos(5.79*u)+.0072*sin(11.768*u))
    # Seat the underside on the mattress along the central field.
    thick=TOP-.012*min(dist/.2,1.)-.005*free*(.52+.48*cos(v*9.42))
    if v<-.231:thick=min(thick,soft-.001)
    outside=base+bend*(soft-TOP)
    inside=outside-bend*thick
    return ref,outside,inside
def crest(x,z):
    a=.0111*sin(17.18*x-13.49*z+.409*cos(6.7*z+4.8*x))
    b=.006*cos(31.76*x+18.9*z+.437*sin(x*14.34+3.29))
    c=.004*sin(57.76*z+4.69*x)
    return a+b+c
def pane(level=0):
    l=level
    m=field(l)
    u,v=layout(l)
    grid=np.asarray([[bend(x,z)[0]for z in v] for x in u])
    a=np.asarray([[bend(x,z)[1:]for z in v] for x in u])
    s=m.paint.image().width
    uv=(grid+V(.1536,.297))*s/SIZE
    count=len(u)-1
    rows=len(v)-1
    for i in range(count):
        for j in range(rows):
            k=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            for f,indices in [(0,k),(1,k[::-1])]:
                q=[a[x,z,f] for x,z in indices]
                t=[uv[x,z] for x,z in indices]
                if not f:m.face(q,'f9f0db',uv=t,smooth='print')
                else:m.face(q,'c4b8a9',uv=t,smooth='lining')
    edge=[(i,0) for i in range(count)]+[(count,j) for j in range(rows)]+[(i,rows) for i in range(count,0,-1)]+[(0,j) for j in range(rows,0,-1)]
    # Two parallel binding colours. The print's lightest plain patch
    # supplies a common cloth response on the bias binding too.
    bands=[0,.72,1] if not l else [0,1]
    for j,nxt in enumerate(edge):
        last=edge[j-1]
        def at(idx,f):return mix(a[idx][1],a[idx][0],f)
        for k,(lo,hi) in enumerate(zip(bands,bands[1:])):
            p=[at(last,lo),at(last,hi),at(nxt,hi),at(nxt,lo)]
            m.face(p,DARK if k==0 else BIND,uv=uvbox(.249*s,.114*s,1.,2.),smooth='edge')
    return m
def make(add):
    add('pinwheel-quilt','Four star counterpane','Textiles',
        'quilt bedding blankets bed double star wheel counterpane cloth patchwork cotton applique embroidery spread',
        'A pieced quilt with running stitches, a biased green binding and a rounded foot. Origin at the centre of a 1.5 × 2 m mattress top. The foot points along +Z.',
        pane,(33,42),base=('near','Close'),states=[
        ('room','Room','A smaller print and simpler hem.',lambda:pane(1)),
        ('distant','Distant','Fewer facets for a bed seen through a door.',lambda:pane(2))],
        summary='An unbroken 614.4 mm print repeat follows the cloth into the drop. Rest a small breakfast tray at (0, 39, 301) mm.')
