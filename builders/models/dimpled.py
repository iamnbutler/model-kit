"""A brass tailor's thimble. Recesses are stamped into a height map,
including the closed end. Unwrap the two faces separately. The end has
a spiral of dents right up to the centre of the crown."""
from closework import *
from scipy.spatial import cKDTree
from metalpress import pressing
from build import part
@lru_cache
def stamp():
    w,h=384,128
    y,x=np.mgrid[:h,:w]+.5
    roller=x.copy()
    g=np.random.default_rng(33601)
    freckle=g.normal(size=x.shape)
    scuff=gaussian_filter(freckle,(.59,1.),mode='reflect')
    scuff/=scuff.std()
    base=gaussian_filter(freckle,(5.6,7.1),mode='reflect')
    base/=base.std()
    # The left field wraps the barrel. Rows are staggered like bricks.
    pts=[]
    step=256/26.
    for i in range(8):
        for j in range(-1,28):
            pts.append([(j+(i%2)*.5)*step+g.uniform(-.226,.224),19.+8.61*i+g.uniform(-.119,.119)])
    # A separate spiral die stamps the rounded end. Preserve a small
    # clear patch in the middle of the face.
    for i in range(64):
        q=(i+1)*2.39996322972865
        r=6.11*np.sqrt(i)
        pts.append([324.+cos(q)*r,64.+sin(q)*r])
    dist=cKDTree(pts).query(np.stack([x,y],2))[0]
    dim=1.-ramp(dist,1.,4.3)
    lip=ramp(dist,2.9,3.66)-ramp(dist,3.77,4.74)
    dark=ramp(dim,.54,1.)
    thread=1.-ramp(np.minimum(abs(y-92.),abs(y-103.)),.33,1.22)
    braid=(np.sin((x+1.17*y)*tau*29/256.)+.6*np.cos((x-.74*y)*tau*29/256.))*.56
    ribbon=ramp(y,91.7,94.22)*ramp(y,103.2,100.5)
    ribbon[x>=256]=0.
    thread[x>=256]=0.
    col=rgb('e6b974')+(rgb('a76a37')-rgb('e6b974'))*ramp(base,-2.41,2.11)[:,:,None]
    tone=1.+.021*scuff-.144*dim+.071*lip-.259*dark-.235*thread+.125*braid*ribbon
    z=-.00041*dim+.000038*lip+.000014*freckle+.000009*scuff+.000051*braid*ribbon-.000054*thread
    rough=.345+.086*dim+.046*scuff-.031*lip+.127*thread+.047*base
    # The edge of the rolled field is periodic. Pad it from its far
    # side before evaluating derivatives so it has no shading seam.
    a=normals(z[:,:256],pixel=.056/256,sigma=.446,wrap=True)
    b=normals(z[:,256:],pixel=.016/80,sigma=.49,wrap=False)
    n=Image.fromarray(np.concatenate([np.array(u.convert('RGB')) for u in (a,b)],axis=1))
    n=n.quantize(156,dither=Image.Dither.NONE)
    ao=1.-.156*dim-.071*thread
    orm=matte(rough,ao,metal=.927)
    return quantise(col*tone[:,:,None]),n,orm
def finger(level=0):
    if not level:
        tint1,n,orm=stamp()
        m=Surface(paint=Pixels(tint1),normal=n,orm=orm,rough=.361,occlusion=True,ao=.0032,relief=1.034,repeat=False)
    else:m=Mesh(metal=.714,rough=.422,ao=.003)
    golden,inner,shade,high=('f2dab4','bd974e','9d855f','ffffed') if not level else ('ba8040','8f5c2b','6b4624','f0bd58')
    shape=[(9.45,0,inner,118.),(10.06,0,high,116.),(10.54,.323,golden,114.),(10.78,.914,high,112.),(10.62,1.472,high,109.),
     (10.202,1.849,golden,106.),(10.011,1.875,shade,105.),(9.968,4.56,golden,90.),
     (9.844,4.816,high,87.),(9.73,5.6,golden,84.),(9.17,11.9,high,54.),(8.29,18.92,golden,16.),
     (8.04,20.11,high,10.),(7.41,20.89,high,7.),(6.644,21.24,high,4.),(0.,21.47,golden,0.)]
    back=[(0.,20.58,inner),(6.11,20.26,shade),(7.434,19.71,inner),(7.7,18.56,shade),
         (8.79,10.02,inner),(9.183,1.43,inner),(9.45,0,inner)]
    if level==1:
        shape=[shape[i] for i in (0,1,3,6,8,11,13,15)]
        back=[back[i] for i in (0,2,5,6)]
    if level==2:
        shape=[shape[i] for i in (0,3,11,15)]
        back=[back[i] for i in (0,6)]
    k=[18,12,8][level]
    pressing(m,shape,k,ref=-Z,u=(0,256),crease=.687)
    if not level:
        for p,c,uv,*_ in m.faces:
            if np.min(p[:,1])>.02123:uv[:]=V(324,64)+p[:,[0,2]]*6250.
    a=len(m.faces)
    pressing(m,back,k,ref=-Z,crease=.721)
    if not level:
        for p,c,uv,*_ in m.faces[a:]:uv[:]=V(159,112)+p[:,[0,2]]*375.
    return m
def make(add):
    add('sewing-thimble','Dimpled brass thimble','Tools',
        'thimble tailor sewing tool mending punched brass finger dimple metal embroidery dress needle',
        'A spun brass guard with eight rows of dents around the barrel and a spiral on the tip. Hollow, resting on its rolled edge.',
        finger,(29,38),base=('near','Close'),states=[
            ('room','Room','Plain metal and a rolled lip, still hollow.',lambda:finger(1)),
            ('distant','Distant','A simple glint of brass.',lambda:finger(2))],
        summary='The minute punched pattern comes from a relief map. The barrel leans inward from a 19 mm opening to a lightly domed end.')
