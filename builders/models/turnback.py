"""A loose length of striped linen folded back over the counterpane.
Use the feet and contact lines of the actual fabric. Both sides visible.
"""
from counterpane import *
from facing import Fabric,rumple
OFF='f4e8cc';TEAL='47756f';BLUE='587c85'
def cotton(level=0):
    w,h=348,256
    p=Paint(w,h,ss=2,bg=OFF)
    for v in [7,19,22,231,238,251]:p.line([(0,v),(w,v)],'d1bc94',.83)
    for v,d,c in [(217,1.5,TEAL),(223,3.6,TEAL),(228,1.4,BLUE),(239,1.77,'c08958')]:
        p.line([(0,v),(w,v)],c,d)
    for j in range(58):
        p.line([(j*6.,241.3),(j*6.+2.9,241.)],'be9564',.914)
    y,x=np.mgrid[:h,:w]
    dye=np.array(p.image().convert('RGB'),float)*rumple(x,y,.671)[:,:,None]
    image=quantise(dye)
    if level:image=image.convert('RGB').resize((108,84),Image.Resampling.LANCZOS).quantize(33,dither=Image.Dither.NONE)
    return Fabric(image,.347/image.width,level,rough=.841)
def folded(u):
    ref,outer,inner=bend(u,HEAD)
    edge=outer[2]
    up=unit(outer-inner)
    amp=float(ramp(abs(u),.602,.824))
    lo=mix(inner,inner*V(1.,0.,1.),1.-amp)
    def pt(v,h):return mix(lo,outer,h)+up*amp*.009+Z*v
    seats=[pt(-.006,0.),pt(-.024,.075),pt(-.031,.326),pt(-.032,.69),
            pt(-.024,.971),pt(-.014,1.09),pt(.017,1.162)]
    v0=HEAD+.213+.018*sin(u*7.2+1.4)+.0041*sin(38.*u)
    for i,(v,w) in enumerate([(HEAD+.071,0.),(HEAD+.126,.24),(v0-.042,.62),(v0-.022,.85),(v0,1.)]):
        q=bend(u,v)[1]
        cr=.0057*math.sin(21*u+2.48*v)+.003*math.sin(35*u-11.*v)
        amount=.014+.003*cos(12.*u+7.*v)+cr*.41
        if i==3:amount+=.003
        if i==4:amount-=.003
        seats.append(q+up*(amount+amp*.009))
    return np.array(seats)
def fold(level=0):
    l=level
    m=cotton(l)
    x=layout(l)[0]
    # Do not hide the binding of the quilt down both sides.
    x=x[1:-1]
    rows=[[0,1,2,3,4,5,6,7,8,9,10,11],[0,1,3,5,6,7,9,11],[0,2,5,7,9,11]][l]
    v=[.036,.085,.137,.19,.236,.272,.358,.496,.668,.812,.895,.982]
    size=V(*m.paint.image().size)
    def sew(u):
        return [(p,size*V((u+.036)/.347,v[i]))for i,p in enumerate(folded(u))if i in rows]
    prev=sew(x[0])
    for u in x[1:]:
        line=sew(u)
        for j in range(1,len(rows)):
            p,uv=zip(prev[j-1],prev[j],line[j],line[j-1])
            m.face(p,'fffaf0',uv=uv,smooth='fold')
        prev=line
    return m
def layered(l=0):
    s=[None,'room','distant'][l]
    return [part('pinwheel-quilt',state=s),part('linen-turn',state=s)]
def make(add):
    add('linen-turn','Turned sheet','Textiles','cloth linen sheet fold turn bed white green embroidery stripe top',
        'A pressed fold of double bed linen with woven green lines. Drapes over a four star counterpane. Origin on the mattress top, at its centre.',
        fold,(32,27),base=('near','Close'),states=[
        ('room','Room','Lighter hem and grain.',lambda:fold(1)),
        ('distant','Distant','Thin sheet in broad folds.',lambda:fold(2))])
    add('turned-quilt', 'Stars under linen', 'Textiles',
        'quilt sheet folded bed textile linen patchwork embroidery low-poly',
        'Tuck a striped sheet over a pieced spread. Drop at the centre of a 1.5 × 2 m mattress top. Head at −Z.',
        layered(0), (33.0, 31.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Tuck a striped sheet over a pieced spread. Drop at the centre of a 1.5 × 2 m mattress top. Head at −Z.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', layered(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', layered(2)),
        ])
