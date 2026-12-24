"""A flower stalk cut with a knife. The origin fits a separate flower
head. The same attachment works with or without the two leaves. Paths
are authored in millimetres from top to cut. No textures are required.
"""
from mesh import Mesh,mix,unit,blend,tint,V,O,X,Y,Z,basis,circle,rot
import numpy as np
from math import sin,cos,pi,tau

# A shallow bend at the throat, a node under each leaf and a slightly
# oblique cut across the pith. Extra sections shape the node, not the
# long part of the internode. Each section supplies its own pigmentation.
LONG=[
 (0.,0.,0.,2.35,'55602b'),
 (.05,-2.6,-.1,2.47,'69743c'),
 (.22,-6.8,-.72,1.74,'859248'),
 (2.7,-19.,-2.2,1.56,'65803a'),
 (7.4,-37.7,-5.2,1.65,'596628'),
 (8.,-40.,-5.3,2.03,'9e8740'),
 (8.8,-42.,-5.4,1.66,'5f7231'),
 (12.4,-63.,-6.,1.76,'73753a'),
 (12.3,-68.,-5.6,2.33,'978248'),
 (12.,-69.8,-5.3,1.83,'77843b'),
 (10.6,-92.,-3.3,1.94,'637035'),
 (6.6,-140.,-2.3,2.,'78813c'),
 (4.2,-189.,-1.3,2.116,'83633c'),
 (3.8,-194.,-.81,2.241,'71612f')]
SHORT=[
 (0.,0.,0.,2.35,'55602b'),
 (.03,-2.6,-.1,2.47,'69743c'),
 (.17,-6.8,-.68,1.74,'849248'),
 (.61,-12.8,-2.05,1.45,'697a31'),
 (1.2,-22.,-5.68,1.43,'5b7232'),
 (1.6,-32.,-12.5,1.54,'787937'),
 (1.36,-34.,-13.88,1.84,'8a712f'),
 (1.,-36.,-15.5,1.52,'6c7f38'),
 (-.4,-44.5,-24.8,1.52,'546a2f'),
 (-2.1,-52.7,-36.5,1.62,'809041'),
 (-2.26,-54.,-39.85,1.65,'657138')]
def route(short,l):
    s=SHORT if short else LONG
    if not l:return [s[i]for i in [0,1,2,4,5,6,7,8,10]] if short else s
    if short:return [s[i]for i in ([0,2,4,7,10] if l==1 else [0,5,10])]
    return [s[i]for i in ([0,2,5,8,10,12,13] if l==1 else [0,5,8,13])]

def stalk(m,seq,l):
    k=([5,4,3]if len(seq)<=9 and seq[-1][1]>-90 else [6,4,3])[l]
    C=circle(k,phase=.272)
    path=np.array([s[:3]for s in seq],float)*.001
    tangents=np.diff(path,axis=0)
    tangents/=np.linalg.norm(tangents,axis=1,keepdims=True)
    rows=[]
    ref=X
    for i,(_,_,_,r,c)in enumerate(seq):
        v=-Y if i==0 else tangents[-1] if i==len(seq)-1 else unit(tangents[i-1]+tangents[i])
        frame=basis(v,ref)
        ref=frame[:,0]
        n=C@frame[:,:2].T
        op=.417 if i==len(seq)-1 else .0
        pt=path[i]+.001*r*(n*(1.+.051*C[:,:1])+(C[:,:1]*op)*v)
        col=np.array([tint(c,1.04-.164*cs+.099*sn+.041*sin(j*4.+i+.11))for j,(cs,sn)in enumerate(C)])
        rows.append((pt,col,n))
    # Broken colour and a little asymmetry along the lighter edge.
    for a,b in zip(rows,rows[1:]):
        for j in range(k):
            i=(j+1)%k
            def get(h):return [a[h][j],a[h][i],b[h][i],b[h][j]]
            m.face(get(0),get(1),np.sum(get(2),axis=0),norm=get(2))
    top=rows[0][0]
    m.face(top,'707c39',Y)
    # Change the normal sharply at the rind, let the sides stay smooth.
    side=tangents[-1]
    rim=rows[-1][0]
    if l:m.face(rim,'d8b86a',side)
    else:
        p=path[-1]
        inner=mix(rim,p,.261)+side*.00008
        for j in range(k):
            i=(j+1)%k
            m.face([rim[j],rim[i],inner[i],inner[j]],['657033','657033','ad8b43','b49247'],side)
        m.face(inner,'ebce87',side)
    return path

def blade(m,node,heading,tilt,size,roll,l,mirror=1):
    # Keep part of each petiole visible from the front. Maroon catches
    # the light at the point where the stalk branches away from the bud.
    Q=rot(heading)@rot(-tilt,X)
    f=Q@Z
    u=Q@rot(roll,Z)@X
    n=unit(np.cross(f,u))
    o=node+size*(.84*f+.55*Y)
    start=node+size*(8.7*f+5.9*Y)
    origin=node+size*(16.2*f+8.8*Y)
    if l<2:
        pts=[o,start,origin]
        if l==1:pts=[o,origin]
        m.pipe(pts,[.00109,.00086,.00061] if not l else [.00116,.00085],
               ['68452a','8b7132','75853b']if not l else ['75562c','839646'],[4,3][l],caps=False)
    else:m.cylinder(node,origin,(.00127,.00096),"697238",3,caps=False)
    groups=[object(),object()]
    knots=[0,1,2,3,4,5,6,7,8,9,10]
    if l==1:knots=[0,1,3,5,7,9,10]
    elif l==2:knots=[0,3,5,8,10]
    t=np.array([0.,.057,.164,.289,.363,.51,.589,.731,.797,.915,1.])
    wide=np.array([.69,10.28,15.27,18.44,17.29,16.65,13.68,11.31,7.4,3.9,.0])
    vein=['5c7534','829342','849649','8c9e46','93a44c','9eac50','a0a94d','a2aa59','a4ad57','a1a655','9ea358']
    dark=['415224','365127','45662b','46702e','446a2a','53772f','567530','658036','677e31','838d37','9ea358']
    center=[]
    edges=[[],[]]
    for i in knots:
        s=t[i]
        y=6.8*sin(pi*s)-12.*s*s
        c=origin+size*(f*(56.*s)+n*y+u*(mirror*(4.5*s**2+1.71*sin(1.87*pi*s))))
        center.append(c)
        for j,sign in enumerate((-1.,1.)):
            w=wide[i]*(1.+.094*sign*mirror)
            back=(.245+.042*sign)*w
            if i in [3,5,7]:back+=2.1
            # One edge makes a shallower scallop than the other.
            cup=-(.28+.088*sign+.163*sin(3*pi*s-.93*sign))*w
            edges[j].append(c+size*(w*sign*u+cup*n-f*back))
    for j,edge in enumerate(edges):
        sign=(-1.,1.)[j]
        for k,(i,z)in enumerate(zip(knots,knots[1:])):
            colors=[vein[i],vein[z],tint(dark[z],.98+.115*sign),tint(dark[i],.98+.115*sign)]
            pts=[center[k],center[k+1],edge[k+1],edge[k]]
            if z==10:pts.pop(2);colors.pop(2)
            m.face(pts,colors,n,smooth=groups[j])
    # A broad leaf set on two faces. No back-to-back copies or alpha cutout.
    if not l:
        for j in range(2):
            a=mix(start,origin,.79)
            b=center[2]+(.003+.0014*j)*n
            c=mix(edges[j][1],center[1],.54)-.0031*n
            m.face([a,c,b],['677635','92592a','75833a'],n)
def branch(level=0,short=False):
    m=Mesh(rough=.72,both=not short,ao=.0048 if not level else .0)
    stalk(m,route(short,level),level)
    if not short:
        blade(m,np.array(LONG[5][:3])*.001,-118.,24.,.00094,17.,level)
        blade(m,np.array(LONG[8][:3])*.001,51.,14.,.001096,-27.,level,-1)
    return m
def make(add):
    add('cut-stem','Stem for a cut flower','Nature','pedicel leaves stalk blade buttonhole bouquet sprig flower cut stems vase plant hibiscus',
       'A slender jointed stem with fluted green leaves and a pale cut end. Place a bloom at the origin facing +Y. The lower stem reaches 194 mm below the joint.',
       branch,(-37,32),base=('long','Two leaves'),states=[
        ('room','Two leaves from a distance','The same bend and leaf tips, with fewer folds.',lambda:branch(1)),
        ('distant','Simple sprig','Flat green values and a two-leaf silhouette for a distant vase.',lambda:branch(2)),
        ('crook','Buttonhole','A short, gently curved stem with a bevelled cut and a single node.',lambda:branch(0,True)),
        ('light','Light buttonhole','The short bend in five sections.',lambda:branch(1,True)),
        ('sweep','Distant buttonhole','Two lengths of stem sharing the same end points.',lambda:branch(2,True))],
        summary='One draw per stem with vertex pigments. The short stalk bends down and towards −Z.')
