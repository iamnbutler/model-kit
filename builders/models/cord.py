"""Brown paper parcel. End folds and crossed packing string. Local millimetres."""
from greaseproof import paper
from mesh import *
from colors import *
from finish import Pixels
from impostors import six

def brown():
    texture=paper(224,763,'c5874f','c5874f').convert('RGB')
    texture=Image.blend(texture,Image.new('RGB',texture.size,'#cc9057'),.31)
    ImageDraw.Draw(texture).rectangle((0,0,12,12),fill='#ffffff')
    m=Mesh(paint=Pixels(texture.quantize(160,dither=Image.Dither.NONE)),rough=.826,ao=12.4)
    # Fold a sleeve round the box. Pinch it under each run of string.
    profile=[(0,-112),(0,-4),(0,112),(4,116),(61,116),(120,116),(124,112),
        (124,-5),(124,-112),(120,-116),(55,-116),(4,-116)]
    rows=[]
    for i,(x,expand,t) in enumerate([(-163,-.04,.855),(-8,-.53,.916),(139,.39,1),(163,-.72,.905)]):
        row=[]
        for j,(y,z) in enumerate(profile):
            k=expand*(1 if j%3==1 else .62)
            y=0 if y==0 else y+(k if y>90 else 2*sin(i*5+j))
            z=z+np.sign(z)*k+(.9*cos(j+.78*i) if abs(z)>5 else 0)
            if y==0 and abs(z)<5:y=.39
            row.append(V(x,y,z))
        if rows:
            first=rows[-1]
            for j in range(len(row)):
                p=[first[j-1],first[j],row[j],row[j-1]]
                # Keep the end folds and corners darker, without baking a light direction.
                n=np.mean(p,axis=0)*V(0,1,1)-Y*62
                f=1 if j in [4,5,10,11] else 2
                uv=[(112+a*.608,117+(b-62 if f==1 else c)*.778) for a,b,c in p]
                c=[tint('fffefe',g) for g in [last,last,t,t]]
                m.face(p,c,n,uv=uv)
        rows.append(row);last=t
    # Creased inset flaps are a single surface with a narrow seam.
    for sx,row in [(-1,rows[0]),(1,rows[-1])]:
        x=163*sx
        def panel(points,colour):
            m.face(points,colour,X*sx,uv=[(114+q[2]*.818,176-q[1]) for q in points])
        a=V(x+sx*2.54,59,-53.1);b=V(x+sx*2.37,59,55)
        c=a+V(1.2*sx,3.4,3);e=b+V(1.2*sx,4.1,-5)
        for j in [9,10,11,0]:panel([a,row[j-1],row[j]],'e2c9aa' if j!=11 else 'cdb79d')
        for j in range(3,7):panel([b,row[j-1],row[j]],'e6ccae' if j!=5 else 'd2b095')
        panel([row[0],row[1],a],'f7eddf')
        panel([a,row[1],b],'fff9f1')
        panel([b,row[1],row[2]],'f8ece0')
        panel([row[6],b,e],'dccaba')
        panel([row[6],row[7],e],'f4e8d9')
        panel([row[7],row[8],c],'f4e8d9')
        panel([row[7],c,e],'fffdfb')
        panel([row[8],a,c],'dccaba')
        panel([a,b,e,c],'94694d')
    # Coarse jute laid over the creases. The under-runs are pressed into
    # the paper by the weight, with a common flat seat.
    thread='f8de99'
    paths=[
        [(-8,125.78,-112.86),(-8,121.26,-118.16),(-8,4,-117.46),(-8,-1.26,-112),
         (-8,-1.26,112),(-8,4,117.8),(-8,121.648,118.19),(-8,125.78,112.79)],
        [(-163.06,126.05,-7),(-164.82,124.19,-7),(-168.03,62,-7),(-165.11,.67,-7),(-163.16,-1.26,-7),
         (-14,-1.21,-7),(-10,.12,-7),(-6,.12,-7),(-2,-1.21,-7),(163.16,-1.26,-7),(165.11,.67,-7),(168.03,62,-7),(164.82,124.19,-7),(163.06,126.05,-7),(1,126.31,-7),(-8,129.1,-7),(-17,126.33,-7)]]
    for j,ps in enumerate(paths):
        radii=np.full(len(ps),1.72)
        if j:radii[5:9]=[1.54,.21,.21,1.54]
        m.pipe(ps,radii,thread,4,ref=Z if j else X,closed=True,phase=.7854)
    pivot=V(-8,129,-7)
    # Two differently sized returns of a slipped knot, neither perfectly flat.
    for k in [-1,1]:
        path=[(-1,3,1),(14,9,5),(34,13,9),(47,10,9),(49,7,5),(44,5,1),(27,5,-3),(12,4,-2),(2,2,-1)]
        path=[pivot+rot(-19)@V(x*k*(1 if k==1 else .74),y+(k-1)*.98,z*k) for x,y,z in path]
        m.pipe(path,1.63,'fbe4a3',3,caps=False)
        tail=[(-2,1,0),(7,1,8),(19,-1,15),(28,-1.36,32),(39,-1.97,38)]
        m.pipe([pivot+V(x*k,y,z*k*(.79 if k<0 else 1)) for x,y,z in tail],
            [1.81,1.86,1.65,1.62,1.56],'e8c378',3)
    m.lathe(pivot,[(4.6,-3),(5.6,1),(3.1,5)],6,'cea564',smooth=True)
    low=min(p[:,1].min() for p,*_ in m.faces)
    return Mesh(paint=m.paint,rough=m.rough,ao=.0124).put(m,-Y*low*.001,scale=.001)
def light():
    return six(brown(),[-.163,0,-.116],[.163,.127,.116],density=283,q=3,fill='c1834d')
def make(add):
    add('tied-parcel','Brown paper parcel','Containers','post cargo delivery parcel twine string shopping package station wrapped knot kraft',
        'A 33 by 23 cm parcel with pressed end folds and a loose string bow. Centre of the base at the origin. Long edge along X.',
        brown,(-33,29),states=[('distant','Distant','String and folded ends baked onto a plain twelve-triangle box.',light)])
