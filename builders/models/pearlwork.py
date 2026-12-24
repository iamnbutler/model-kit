"""Mother-of-pearl buttons. Drill the eyelets first, then seat the two
strands of thread over the recessed face. Through bores on the close
model. Nothing projects behind the mounting plane in a sewn state.
"""
from closework import *
from smallpress import punched
from metalpress import pressing
from build import part
from scipy.ndimage import map_coordinates
@lru_cache
def mother():
    n=104
    y,x=np.mgrid[:n,:n]+.5
    grain=cloud(n,51,[(.611,.224),(.572,.628),(.332,1.021)])
    ear=cloud(n,655,[(.563,20.),(.452,8.94),(.384,4.)])
    roll=plane_field(n,111,[(.544,3.146,22.28),(.314,.7,19.2),(.216,2.16,48.)])
    idx=(.871*x+.495*y+2.71*ear+.34*grain)%n
    v=(-.43*x+.843*y+4.*ear)%n
    lines=map_coordinates(roll,[v,idx],order=1,mode='reflect')
    bands=ramp(.16*grain+ear-.6*lines,-.923,.926)
    iridescence=.5+.5*np.sin(lines*2.29+idx*.117+ear*.612)
    pale=rgb('ffeecc')+(rgb('d7e5dd')-rgb('ffeecc'))*bands[:,:,None]
    pale+=(rgb('efd4cd')-pale)*iridescence[:,:,None]*.78
    height=.000014*grain+.000022*lines+.000016*ear
    value=pale*(1+.01*grain+.042*lines-.014*ear)[:,:,None]
    orm=matte(.312+.022*ear+.011*grain-.037*iridescence,1.,.313)
    return Pixels(quantise(value)),normals(height,.021/n,.57,False),orm
def shell_button(level=0,mounted=False):
    if not level:
        pigment,nr,orm=mother()
        m=Surface(paint=pigment,normal=nr,orm=orm,repeat=False,rough=.283,ao=.0029,relief=.691)
        profile=[(5.12,0.,'ede4ca'),(6.61,.217,'f8f2df'),(6.99,.464,'dfd2bd'),(7.11,1.609,'e9ddcf'),
           (7.089,1.977,'f3e5d2'),(6.89,2.261,'ffffff'),(6.45,2.381,'fffbc5'),(5.81,2.344,'fffafa'),
           (5.427,2.181,'fffcf1'),(4.84,1.721,'e0d6cc'),(4.411,1.623,'eee8cf')]
    elif level==1:
        m=Mesh(rough=.347,metal=.184,ao=.0038)
        profile=[(5.5,0.,'e9d2b4'),(7.11,.45,'e4c9ac'),(7.,2.30,'f3d7bc'),
                 (5.4,2.28,'ffffde'),(4.41,1.625,'e1cfb1')]
    else:
        m=Mesh(rough=.35)
        pressing(m,[(0,0,'d8bd9d'),(6.78,0,'ead7bc'),(6.97,2.13,'ffeddb'),
                  (0,1.63,'caac91')],7,ref=X)
        return m
    if not level:profile=[profile[i] for i in (0,2,3,5,6,7,8,10)]
    n=16 if not level else 10
    k=7 if not level else 5
    pressing(m,profile,n,ref=X,crease=.764)
    def ring(center,r,y,num):
        return (center+np.array([V(r*x,y,-r*z) for x,z in circle(num)]))*.001
    def holes(up):
        x=profile[-1 if up else 0]
        pts=ring(O,*x[:2],n)
        inner=[ring(X*s*2.12,1.132,x[1],k) for s in [-1,1]]
        punched(m,pts,inner,'fffdeb' if up else 'e4d4c7',up)
    for flag in [False,True]:holes(flag)
    for a in [-1,1]:
        h=profile[-1][1]
        lip=[(1.132,h,'f9edde'),(.813,h-.319,'c1b3a4'),(1.132,0.,'ece2cf')]
        pressing(m,lip if not level else [lip[0],lip[-1]],k,ref=X,at=X*.00212*a)
    if mounted:
        for j,k0 in enumerate([-.227,.247]):
            # Individual plies. Inside the shank the thread doubles back
            # through the cloth. Stop at the mounting plane.
            path=np.array([[-2.09,0.],[-2.09,1.335],[-1.71,1.841],[-1.,1.917],
                 [.21,1.938],[1.31,1.907],[1.88,1.742],[2.117,1.295],[2.117,0.]])
            z=k0+np.sin(path[:,0]*1.12)*.239
            if level:path=path[[0,2,5,6,8]];z=z[[0,2,5,6,8]]
            else:path=path[[0,1,2,4,6,7,8]];z=z[[0,1,2,4,6,7,8]]
            m.pipe(np.c_[path,z]*.001,.000223,'332834' if j else '17171a',5 if not level else 4,
                ref=Z,caps=False,smooth=True)
    for p,c,uv,*_ in m.faces:uv[:]=V(52.,52.)+np.c_[p[:,0]+.297*p[:,1],p[:,2]-.317*p[:,1]]*6400
    return m
def make(add):
    add('shell-button','Two-hole shell button','Objects',
        'button pearl shell fastening two holes sewn sewing tiny spare clothes costume stitch polished nacre cream',
        'A slightly cupped shell button, 14.2 mm across. Two drilled eyes run through to a flat back on the mounting plane. Show the face along +Y.',
        shell_button,(18,47),base=('loose','Loose'),states=[
         ('sewn','Sewn','Two strands of near-black thread through the eyelets.',lambda:shell_button(0,True)),
         ('room','Room','Simplified shell, with both openings still clear.',lambda:shell_button(1)),
         ('fast','Stitched at a distance','Black thread in a simple pearl cup.',lambda:shell_button(1,True)),
         ('distant','Distant','A tiny point of light at a fastener.',lambda:shell_button(2))],
        summary='Faint diagonal growth lines and a shift between cream, pink and blue-green across the polished face. One material.')
