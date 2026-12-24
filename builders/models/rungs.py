"""A potter's tall stool. A lower rail on the far side and a broad high
rest on the front let both the painter and somebody on a bench find a rung.
"""
from mesh import *
from pinework import stock,aged,plank,PITCH,WHITE
from metalpress import pressing

SEAT=.64;STEP=.351
def cut(m,at,axis,length,ref,profile,n,phase=0,offset=0):
    # Axial UVs. The turned work shares the seat's lengthwise beech grain.
    axis=unit(axis)
    tool=basis(axis,ref)
    d=circle(n,phase)@tool[:,:2].T
    tex=m.tile/PITCH
    pos=[at+axis*y+rad*d for y,rad,c in profile]
    for j,(p,q) in enumerate(zip(pos,pos[1:])):
        y,r,c=profile[j]
        yy,R,C=profile[j+1]
        g=object() if abs(yy-y)<.0001 else 'shaft'+str(at)
        for i in range(n):
            k=(i+1)%n
            u0=offset+.118*i/n
            u1=offset+.118*(i+1)/n
            uv=np.array([(y,u0),(y,u1),(yy,u1),(yy,u0)])*tex
            m.face([p[i],p[k],q[k],q[i]],[c,c,C,C],uv=uv,smooth=g)

def seat(m,far):
    n=12 if far else 24
    profile=[(.155,.595),(.17,.601),(.17,.637),(.162,SEAT)] if far else [
        (.156,.595),(.164,.598),(.169,.607),(.169,.614),(.166,.6153),(.166,.6181),
        (.169,.619),(.169,.632),(.166,.637),(.159,SEAT)]
    a=0
    rad=circle(n,pi/n)@np.stack([X,-Z])
    rows=[r*rad+h*Y for r,h in profile]
    for j,(p,q) in enumerate(zip(rows,rows[1:])):
        strip=.002 if j==4 and not far else np.linalg.norm(q[0]-p[0])
        for i in range(n):
            k=(i+1)%n
            uv=uvbox(i*4*m.tile/n,(a+.0245)/PITCH*m.tile,4*m.tile/n,m.tile*strip/PITCH)
            color='906542' if j in (3,4) and not far else 'efcea4'
            m.face([p[i],p[k],q[k],q[i]],color,uv=uv,smooth=('lip',j>4) if j not in (3,4) else None)
        a+=strip
    for i,sg in [(0,-1),(-1,1)]:
        row=rows[i]
        m.face(row,'f2dfbd' if sg>0 else 'c7a379',sg*Y,uv=[V(p[0],p[2])*m.tile/PITCH for p in row])

def point(i,j,y):
    span=.143-.058*y/.60
    return V(i*span,y,j*span)
def stool(far=False):
    m=stock(aged(),far,.643)
    m.ao=.048 if not far else .0
    seat(m,far)
    def leg(i,j):
        a=point(i,j,0);b=point(i,j,.635)
        axis=unit(b-a)
        length=np.linalg.norm(b-a)
        parts=[(.0,.0182,'b8977a'),(.353,.021,'d4b393'),(length,.024,'e5be99')] if far else [
            (0,.016,'8d624b'),(.005,.0195,'9e7053'),(.016,.0189,'b78c62'),(.111,.0168,'d3ac85'),(.145,.0219,'cb9f79'),
            (.184,.0219,'cba379'),(.193,.0192,'ddb38d'),(.292,.0184,'d3a378'),(.333,.022,'cf9e76'),(.387,.022,'caa37d'),
            (.393,.017,'e2ae7a'),(.466,.0161,'e8bb84'),(.523,.0201,'dda773'),(.557,.0232,'c19572'),(.583,.0241,'bf926c'),(length,.024,'d6b178')]
        start=len(m.faces)
        cut(m,a,axis,length,X,parts,5 if far else 7,offset=.054*i-.018*j)
        # The foot is sawn level after splaying.
        foot=[]
        for ps,_,_,_,_,_ in m.faces[start:]:
            which=((ps-a)@axis)<.00015
            if not which.any():continue
            ps[which,1]=0.
            foot.extend(ps[which])
        foot=np.unique(foot,axis=0)
        center=foot.mean(0)
        order=np.argsort(np.arctan2(foot[:,2]-center[2],foot[:,0]-center[0]))
        m.face(foot[order],'744728',-Y)
        if not far:
            # A visible wedged tenon. The upper face follows the grain.
            x,y,z=point(i,j,.634)
            m.cylinder((x,.639,z),(x,.6404,z),.012,'64412c',7,caps=(False,True))
            m.box((x,.6406,z),(.0028,.0006,.0161),'d49953',R=rot(i*j*32),skip='y')
    for i in (-1,1):
        for j in (-1,1):leg(i,j)
        for y in [.178,.462]:
            a,b=point(i,-1,y),point(i,1,y)
            r=.0128 if y<.2 else .0109
            L=np.linalg.norm(b-a)
            cut(m,a,Z,L,X,[(0,r,'c2956f'),(L,r,'c2956f')],5 if far else 7)
        y=.144 if i<0 else .207
        a,b=point(-1,i,y),point(1,i,y)
        plank(m,(a+b)*.5,(b[0]-a[0],.029,.027),color='caa583',radius=0 if far else .004,skip='xX')
    a,b=point(-1,1,STEP),point(1,1,STEP)
    plank(m,(a+b)*.5,(b[0]-a[0],.032,.046),color='deb588',radius=0 if far else .0058,skip='xX')
    if not far:
        for i in (-1,1):
            a=point(i,1,STEP)
            m.cylinder(a+Z*.014,a+Z*.0246,.00473,'704531',6,caps=(False,True))
    return m

def make(add):
    add('rung-stool','High stool with a footrest','Furniture','tall high stool painter turned wood rung footrest dowel seat potter studio chair bar wooden',
        'A round seat at 640 mm and splayed legs with a pair of side rails. The broad front rung is at 351 mm. The top of the lower rung is at 221.5 mm.',
        stool,(25,18),base=('close','Close'),states=[
        ('distant','Distant','Simplified legs and rails with the same points of contact.',lambda:stool(True))],
        summary='One draw with the grain laid along each turning. Shares the worktable’s beech textures.')
