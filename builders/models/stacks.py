"""Tapered longitudinal kiln stacks with a roof-plane foot, soot and flashings."""
from dormer import *
from mortar import coursework

foot=.958
foot_y=crown-foot*slope
def stackpaper():
    p=Paint(160,288)
    paste(p,coursework(139,271,31,20,['914f3e','874938','964537','af5e43','975341'],'ae947d',2781,bond=True),15,11)
    return p

def tall(far=False):
    m=Mesh(paint=stackpaper(),rough=.854,ao=.093 if not far else 0)
    a=.278
    b=.472
    h=1.976
    end=h+.132
    for s in (-1,1):
        # Horizontal beds of brickwork run across the broken bottom course.
        def quad(A,B,t,w,c,d,uv=None):
            m.face([A+Y*w(A[0]),B+Y*w(B[0]),B+Y*t,A+Y*t],c,d,uv)
        l=V(-a,0,b*s);r=V(a,0,b*s)
        qa=V(s*a,0,-b);qb=V(s*a,0,b)
        D=lambda p:12+115*(h+slope*p)
        quad(l,r,h,lambda x:-x*slope,white,s*Z,[(17,D(-a)),(98,D(a)),(98,12),(17,12)])
        quad(qa,qb,h,lambda x:-x*slope,white,s*X,uvbox(16,12,137,D(s*a)-12))
        if far: continue
        A=a+.032; B=b+.027
        H0=lambda x:-slope*x
        # Scribed apron, a folded hem, stepped upstand and dark corners.
        for x1,x2,d in [(V(-A,0,s*B),V(A,0,s*B),Z*s),(V(s*A,0,B),V(s*A,0,-B),s*X)]:
            quad(x1,x2,.598,H0,'4f5257',d)
            y0=x1+H0(x1[0])*Y
            y1=x2+H0(x2[0])*Y
            q=np.array([y0,y1])
            delta=d*.063-Y*d[0]*slope*.063
            m.face([q[0]+.078*Y,q[1]+.078*Y,q[1]+delta,q[0]+delta],'79777b',Y+X*slope)
            if abs(d[2]):
                for y in q:
                    v=np.sign(y[0])*.063
                    m.face([y+Y*.078,y+delta,y+X*v-Y*slope*v],'73747b',Y+X*slope)
            m.face([x1+Y*.598,x2+Y*.598,x2*V(a/A,1,b/B)+Y*.598,x1*V(a/A,1,b/B)+Y*.598],zinc,Y)
        for f in [(.61,.047,.032,'774231'),(1.784,.068,.034,'bd7147'),(1.912,.069,.079,'6c4735')]:
            if s==1:m.box((0,f[0],0),(2*a+f[2],f[1],2*b+f[2]),f[3])
    m.box((0,(h+end)*.5,0),(.723,.132,1.106),'ac896a')
    for i,t in enumerate([.604,.819]):
        v=V(0,end,(-.242 if i else .242))
        profile=[(.186,0),(.151,t)] if far else [
               (.19,0,'9a5f43'),(.191,.088,'b96d49'),(.147,.132,'8a4b38'),
               (.124,t-.199,'b96748'),(.143,t-.164,'985136'),(.124,t-.135,'c77b53'),
               (.129,t-.079,'b96b47'),(.164,t-.045,'9d523f'),(.164,t,'704539'),(.104,t,'563734'),(.104,t-.232,pitch)]
        m.lathe(v,profile,6 if far else 8,'aa593e',smooth=not far,caps=(False,far))
        if not far:m.face([v+V(u*.104,t-.232,z*.104) for u,z in circle(8)],pitch,Y)
    if far:
        m.paint=Pixels(m.paint.image().convert('RGB').resize((64,112),Image.Resampling.LANCZOS).quantize(88,dither=Image.Dither.NONE))
        for f in m.faces:f[2][:]*=(.4,112/288)
    return m

def make(add):
    add('loft-stack','Tall brick stack on a pitch','Architecture','gabled slope verge pantile loft chimney fireplace smoke flue pots kiln brick tile roof',
        'Two ribbed chimney pots over a stepped crown. Set the foot at X 0.958, Y 2.8343 on the oak gable, or turn it halfway round on the far pitch.',
        tall,(36,18),states=[('distant','Distant','Fewer courses and plain pots.',lambda:tall(True))])
