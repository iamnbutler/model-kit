"""Sixteen small handmade tiles in a square repeat. A continuous base
course carries the section. The thin bedding, crowned glaze and trowel
marks live in the normal, occlusion and roughness maps together.
"""
from pavers import Ground,ramp,cloud
from finish import *
from floors import flooring_orm,quantise
from build import part
from scipy.ndimage import map_coordinates
SIDE=.488
D=.013
PAPER='f7f1da';LAKE='2e5479';PALE='819ba1';INDIGO='224468';OCHRE='ca7d37';YELLOW='f0be62'
def drawing():
    p=Paint(512,512,3,PAPER)
    rnd=np.random.default_rng(23)
    for row in range(4):
        for cx in range(4):
            ox,oy=128*cx,128*row
            for x,y,a,b in [(0,0,1,1),(0,128,1,-1),(128,128,-1,-1),(128,0,-1,1)]:
                def pt(q,r):return V(ox+x+q*a,oy+y+r*b)
                p.line([pt(5,18),pt(7,17),pt(10,13),pt(15,9),pt(19,7)],PALE,2.4)
                p.poly([pt(5,5),pt(13,5),pt(10,8),pt(7,11),pt(5,12)],INDIGO)
                p.poly([pt(10,13),pt(14,12),pt(21,21),pt(15,18)],LAKE)
                for q,r in [(8,23),(24,8)]:
                    t=pt(q,r)
                    p.oval([t-1.9,t+1.9],OCHRE)
            if not (row==0 and cx%2==1 or row==3 and cx%2==0):continue
            mid=V(ox+64,oy+64)+rnd.normal(size=2)*1.174
            phi=rnd.uniform(-.235,.236)
            def pt(x,y):
                return mid+x*V(cos(phi),sin(phi))+y*V(-sin(phi),cos(phi))
            p.line([pt(-9,39),pt(-3,31),pt(1,16),pt(2,5),pt(-1,-18)],LAKE,3)
            for i,(x,y,dx,dy,w) in enumerate([(0,21,-27,-18,6),(1,12,28,-15,7),(-2,29,25,-9,5),(-1,3,-25,-17,4),
                                                (-1,-15,-21,-15,6),(-1,-16,22,-14,5),(-2,-15,3,-25,6.8)]):
                shape=[]
                for t in [0,.22,.53,.77,1.,.78,.57,.27]:
                    s=1. if len(shape)<4 else -.68
                    v=s*w*sin(t*pi)
                    shape.append(pt(x+t*dx+v*dy/27,y+t*dy-v*dx/27-5.4*sin(pi*t)))
                p.poly(shape,[PALE,LAKE,INDIGO][(i+cx)%3])
                p.line([pt(x,y),pt(x+.48*dx,y+.48*dy-5.23),pt(x+.845*dx,y+.845*dy-3)],PAPER,1.18)
            for x,y,r in [(0,-14,5.2),(-24,14,3.2),(28,6,3.2)]:
                q=pt(x,y)
                p.oval([q-r,q+r],OCHRE)
                p.oval([q-V(.9,1.1)-r*.48,q-V(.9,1.1)+r*.48],YELLOW)
    return p.image().convert('RGB')
@lru_cache(None)
def pattern():
    n=512
    y,x=np.mgrid[:n,:n]+.5
    d=cloud(n,551,[(.62,1.08),(.44,5.2),(.31,15.)])
    e=cloud(n,90,[(.19,.69),(.29,3.2),(.71,18.22)])
    f=cloud(n,688,[(.67,.54),(.367,3.11)])
    u=x+.55*d+.327*e;v=y+.64*e+.27*d
    du=64-np.abs(u%128.-64.);dv=64-np.abs(v%128.-64.)
    radius=3.2
    a=radius-np.hypot(np.maximum(0,radius-du),np.maximum(0,radius-dv))
    dist=np.where((du<radius)&(dv<radius),a,np.minimum(du,dv))
    glaze=ramp(dist,1.4,2.84)
    roundover=ramp(dist,.96,5.45)
    crown=(1-(du-64.)**2/4096)*(1-(dv-64.)**2/4096)
    tooth=cloud(n,251,[(.61,.74),(.34,2.2)])
    plate=np.asarray(drawing(),float)
    pigment=np.dstack([map_coordinates(a,[v-.5,u-.5],order=1,mode='grid-wrap') for a in plate.transpose(2,0,1)])
    value=np.random.default_rng(527).uniform(.94,1.046,(4,4))[np.int32(v//128)%4,np.int32(u//128)%4]
    body=pigment*(value+.026*d+.016*e+.011*f-.068*(1-ramp(dist,3.,11.)))[...,None]
    grout=rgb('c3aa85')*(1.+.096*tooth)[...,None]
    color=grout+(body-grout)*glaze[...,None]
    relief=.00189*roundover+glaze*(.00026*e+.000051*d+.00023*crown)+.00007*tooth*(1.-glaze*.89)
    gloss=.738*(1.-glaze)+glaze*(.276+.041*d+.036*f+.033*e)
    return quantise(color),normals(relief,SIDE/n,.593),flooring_orm(gloss,.684+.316*roundover)
def bank(level=0):
    im,n,o=pattern()
    if level:
        im=im.convert('RGB').resize(([174,96][level-1],)*2,Image.Resampling.LANCZOS).quantize(70,dither=Image.Dither.NONE)
        n=o=None
    m=Ground(rough=.38,paint=Pixels(im),normal=n,orm=o,occlusion=o is not None,repeat=True,relief=.694)
    s=im.width
    trim=uvbox(0.,s*.38,s,.027*s)
    m.box(V(SIDE,SIDE,D)*.5,(SIDE,SIDE,D),'ffffff',uvs={'Z':uvbox(0,0,s,s),'Y':trim,'y':trim,'X':trim,'x':trim},
          tones={'Y':'f0e2be','X':'dcc3a2','x':'d5bc99','y':'b89e7a','z':'b58967'})
    return m
def course(n=3,level=0):
    return [part('blue-sprig',SIDE*j,0.,0.,state=[None,'room','distant'][level]) for j in range(n)]
def make(add):
    add('blue-sprig','Blue sprig splashback','Architecture',
        'kitchen tile tilework square washroom bathroom splashback porcelain blue enamel glaze flower herb plant sprig wall pattern',
        'Four runs of four hand-painted 122 mm tiles. Origin on the wall at the lower left. Link bays on the 488 mm grid. Finished face towards +Z.',
        bank,(31.,12.),base=('near','Close'),states=[
        ('room','Room','Pigment and grout only.',lambda:bank(1)),('distant','Distant','A tiny repeating colour map.',lambda:bank(2))],
        summary='One 12-triangle box. The full 512 px repeat includes the relief of the glaze and the bedding. A 13 mm projection from the wall.')
    add('blue-course','Sprig tile frieze','Architecture','tiles wall ceramic splashback kitchen sink blue plant',
        'Three square panels in a 1.464 m course. One shared mesh and glaze.',course(),(21.,11.))
