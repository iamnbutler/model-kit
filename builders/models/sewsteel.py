"""Closed sewing needle with a swaged head and real oval eye.
Eye at local X=Z=0, resting plane at zero for all three variants.
"""
from smallpress import *
from metalpress import pressing
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull
from build import part

def sharp():
    m=Mesh(rough=.259,metal=.858,ao=.00141)
    # Upper and lower flats end at a planar octagon. Pressed cheeks
    # continue to the round shank without a separate intersecting rod.
    y=.406
    xc=1.883
    main='d2d8dd';warm='f4e9e1';steel='97a1ad'
    def edge(r,h):
        t=np.linspace(.5*pi,1.5*pi,7)
        return np.array([[xc,h,r],*[[-1.178+cos(u)*r,h,sin(u)*r] for u in t],[xc,h,-r]])*.001
    def slot(w,h):
        a=np.linspace(.5*pi,1.5*pi,6)
        pts=[[w*cos(u)-.92,h,w*sin(u)] for u in a]
        return np.array(pts+[[-x,h,-z] for x,_,z in pts])*.001
    for s in (1,-1):
        rim=edge(.522,s*y)
        channel=slot(.348,s*y)
        punched(m,rim,[channel],main,s>0)
        def fillet(rows,cc,k,inner=False):
            for i,(a,b) in enumerate(zip(rows,rows[1:])):
                c0,c1=cc[i:i+2]
                for j in range(0 if inner else 1,len(a)):
                    pts=[a[j-1],b[j-1],b[j],a[j]]
                    if (s>0)!=inner:
                        pts.reverse()
                    m.face(pts,[c0,c1,c1,c0],smooth=k)
        fillet([rim,edge(.704,s*.185),edge(.704,-s*.185)] if s>0 else [rim,edge(.704,s*.185)],
               [warm,'f9f6ee',main],12)
        fillet([channel,slot(.245,.282*s),slot(.245,-.282*s)] if s>0 else [channel,slot(.245,.282*s)],
               [main,steel,'838692'],11,True)
    # clockwise viewed along +X
    a=np.array([V(xc,b,c) for b,c in [(y,.522),(.185,.704),(-.185,.704),(-y,.522),(-y,-.522),(-.185,-.704),(.185,-.704),(y,-.522)]])*.001
    q=np.arange(8)*pi/4+.125*pi
    first=np.c_[np.zeros(8),np.cos(q),np.sin(q)]
    def shaft(x,r):return (first*r+X*x)*.001
    path=[a,shaft(3.379,.496),shaft(28.44,.496),shaft(34.02,.336),shaft(39.194,0.)]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        for j in range(8):
            pts=[a[j-1],a[j],b[j],b[j-1]]
            if i==3:pts.pop()
            m.face(pts,main if i<2 else warm,np.mean(pts,axis=0)*[0,1,1],smooth=12)
    return m
def zig():
    # The two tails leave on opposite sides. Distances follow the arc
    # length so a short bend at the eye survives decimation.
    right=[[.53,.74,1.27],[-1.5,.401,3.465],[-5.12,.118,6.1],[-14.,.116,10.4],
      [-23.2,.116,14.6],[-28.46,.116,19.14],[-35.,.116,20.7],[-39.,.116,17.8],[-38.14,.116,13.71],[-34.31,.116,10.786]]
    left=[[.311,.527,-1.46],[-1.13,.223,-3.1],[-5.97,.116,-6.399],
     [-9.624,.116,-11.84],[-16.,.116,-12.61],[-24.6,.116,-8.176],[-31.,.116,-7.21],[-37.,.116,-8.98],
     [-41.94,.116,-13.863],[-42.45,.116,-18.36],[-39.42,.116,-21.07],[-32.98,.116,-21.02],
     [-27.72,.116,-23.92],[-25.5,.116,-29.032]]
    def arc(q,n):
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        pts=CubicSpline(t,q)(np.linspace(0,t[-1],n))
        pts[:,1]=np.maximum(pts[:,1],.116)
        return pts
    return np.vstack([arc(left,27)[::-1],[.422,.61,-.469],[.567,.741,.311],arc(right,23)])*.001
def rest(thread=False,far=False):
    if far:
        m=Mesh(rough=.346,metal=.772)
        pressing(m,[(0,-1.81,'6e737d'),(.594,-1.19,'698194'),(.526,2.79,'eeeae1'),(.502,29.,'c3cccc'),(0,39.194,'faffff')],5,
            axis=X,ref=Y,at=Y*.00049)
        mn=min(a[:,1].min() for a,*_ in m.faces)
        for p,*_ in m.faces:p[:,1]-=mn
        return m
    needle=sharp()
    # Settle on the head and the end of the cylindrical shank.
    phi=rot(81 if thread else 0,X)
    pts=np.vstack([p for p,*_ in needle.faces])@phi.T
    xy=pts[:,0:2]
    spans=ConvexHull(xy).simplices
    q=[(xy[i],xy[j]) for i,j in spans if xy[i,1]<0 and xy[j,1]<0 and (xy[i,0]-.011)*(xy[j,0]-.011)<0]
    (a,b),=q
    k=(b[1]-a[1])/(b[0]-a[0])
    R=rot(-math.degrees(math.atan(k)),Z)@phi
    p=-(np.vstack([p for p,*_ in needle.faces])@R[1]).min()
    if thread:
        paint=Pixels(Image.new('RGB',(32,8),'white'))
        v=np.ones((4,16))
        v[:,9:]=0.
        m=Alloy(paint,matte(.727-v*.458,None,.864*v),ao=.00125)
    else:m=Mesh(rough=needle.rough,metal=needle.metal,ao=needle.ao)
    m.put(needle,Y*p,R)
    if thread:
        t=len(m.faces)
        m.pipe(zig(),.000115,'2e2830',4,ref=Y,caps=True)
        for ps,col,uv,*_ in m.faces[t:]:uv[:]=V(27,5)
    return m
def make(add):
    add('sewing-needle','Tailor’s sharp','Tools',
      'needle eye steel thread black dark sewing mending sewing kit sharp pin embroidery point haberdashery',
      'A hand sewing needle, 41 mm from end to end, lying flat. The origin is under its eye. The point runs towards +X.',
      rest,(-7,57),base=('bare','Bare'),states=[
       ('threaded','Threaded','Turned on its side with two lengths of dark thread through the eye.',lambda:rest(True)),
       ('room','Room','A simple glint. No opening at this scale.',lambda:rest(False,True))],
      summary='The pierced head blends into an eight-sided steel shank and a long tapered point. Thread and steel share one material.')
