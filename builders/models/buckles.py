"""Tiny solid brass furniture. Millimetre profiles. An oval wire frame
with a rolled outer end. Origin in the plane of the bottom flat. Length
along X. The leather running under it may be up to 16 mm wide.
"""
from smallpress import rim,band
from mesh import *
from metalpress import pressing
from build import part
DULL='9d662e'
RUBBED='c9964d'
EDGE='ebb961'
BRIGHT='fbd58a'
SHADOW='6f4826'
def buckle(level=0):
    m=Mesh(metal=.844,rough=.321,ao=.0036)
    if level==0:
        rows=[(24.73,19.78,4.08,0,DULL),
           (26.71,21.74,5.03,.61,RUBBED),
           (27.2,22.23,5.24,1.45,EDGE),
           (26.48,21.52,4.99,2.43,BRIGHT),
           (24.97,20.,4.22,2.95,EDGE),
           (23.07,18.14,3.27,2.55,RUBBED),
           (22.19,17.27,2.84,1.67,DULL),
           (22.49,17.55,3.,.49,SHADOW),
           (23.53,18.58,3.49,0,DULL)]
    elif level==1:
        rows=[(26.17,21.26,4.78,0,DULL),(27.2,22.23,5.24,1.45,EDGE),
            (25.,20.1,4.2,2.95,BRIGHT),(22.19,17.27,2.8,2.,RUBBED),(22.86,17.98,3.1,0,SHADOW)]
    else:
        rows=[(27.,22.,3.4,0,DULL),(27.,22.,3.4,2.8,BRIGHT),(22.,17.,2.1,2.8,EDGE),(22.,17.,2.1,0,SHADOW)]
    rings=[(rim(w,d,r,y,steps=[3,1][level]) if level<2 else np.array([V(x,y,z) for x,z in rect(w,d)])*.001) for w,d,r,y,c in rows]
    for j,(a,b) in enumerate(zip(rings,rings[1:]+rings[:1])):
        band(m,a,b,[rows[j][-1],rows[(j+1)%len(rows)][-1],rows[(j+1)%len(rows)][-1],rows[j][-1]],group='cast' if not level else None)
    if level==2:
        m.box((-.0027,.00144,0),(.00231,.00246,.0184),EDGE,skip='Zz')
        m.box((.0044,.00202,0),(.0155,.00166,.00185),RUBBED,skip='Xx')
        return m
    m.cylinder(V(-.00271,.00149,-.00917),V(-.00271,.00149,.00917),.00115,RUBBED,8 if not level else 4,caps=False,smooth=True)
    if not level:
        profile=[(1.34,-6.64,DULL),(1.572,-6.04,EDGE),(1.577,-5.12,RUBBED),(1.426,-4.85,DULL),
             (1.536,-4.61,RUBBED),(1.536,4.62,EDGE),(1.426,4.85,DULL),(1.577,5.12,EDGE),
             (1.572,6.07,RUBBED),(1.34,6.66,DULL)]
        pressing(m,profile,8,axis=Z,at=V(.01231,.001625,0),ref=Y)
    # Lapped wire tongue. One free end comes to rest on the roller.
    pts=np.array([[-2.1,2.895],[-3.07,3.16],[-4.27,2.67],[-4.49,1.36],[-4.1,.842],
            [-2.29,.976],[-.831,1.46],[1.533,2.39],[7.89,2.63],[10.18,3.6],
            [11.75,4.036],[13.51,3.962]])
    radius=np.array([.692,.798,.799,.753,.654,.828,.921,.94,.893,.891,.901,.533])
    if level:pts=pts[[1,2,4,6,8,10,11]];radius=radius[[1,2,4,6,8,10,11]]
    m.pipe(np.c_[pts,pts[:,0]*0]*.001,radius*.001,EDGE,6 if not level else 4,ref=Z,smooth=True)
    return m
def make(add):
    add('roller-buckle','Brass shoe buckle','Objects',
        'metal brass buckle roller fastening shoe belt sandal heel gold pin haberdashery seamstress',
        'A rounded brass frame taking a 16 mm strap. A curled pin rests against the roller. Long axis along +X, back face on the ground.',
        buckle,(-29,48),base=('close','Close'),states=[
          ('room','Room','Plain wire at the outer end. Keep the curled tongue.',lambda:buckle(1)),
          ('distant','Distant','A squared-off glint of metal with a real opening.',lambda:buckle(2))])
