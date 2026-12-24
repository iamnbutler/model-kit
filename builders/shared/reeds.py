"""The pivot is the local origin and the centre of a brass rivet.
Static fan and performance variants use exactly the same hand positions.
"""
from pleat import *
from damask import panel_uv,WOOD,BRASS,russet
from smallpress import Alloy
from metalpress import pressing

SEAT=.01035
ANTIQUE='cb9146'
WHITE='ffffff'
ROSE='763c27'
DARK='402722'
HUB=.0037

def axial(j):
    return (j-N*.5)*ZSTEP

def blade(j=None,guard_sign=0,coarse=False):
    """Front, back and edge strips of a carved reed. Each narrows and
    inclines towards the next. The blind ends touch the innermost fold.
    """
    if guard_sign:
        rows=[(-.0086,-.0029,.0029),(-.0067,-.00544,.00544),
              (.0091,-.00672,.0064),(.018,-.00576,.00559),
              (.051,-.00613,.00382),(.107,-.00796,.00074),
              (.2337,-.01742,.00089),(.241,-.0174,.00086),
              (.24355,-.01424,-.00164)]
        if coarse:rows=[rows[i] for i in [0,1,3,5,7,8]]
    else:
        rows=[(-.00703,-.00304,.00304),(-.00414,-.00567,.00567),
              (.006,-.00567,.00567),(.024,-.00376,.00376),
              (.072,-.00221,.00221),(.10362,-.00368,.00368),
              (.10469,-.00128,.00128),(INNER,-.000174,.000174)]
        if coarse:rows=[rows[i] for i in [0,2,5,7]]
    m=Mesh()
    last=None
    def uv(y,a):
        tt=(y-rows[0][0])/(rows[-1][0]-rows[0][0])
        if guard_sign:return (41+715*tt,744+44*a)
        return (41+715*tt,799+37*a)
    for i,(y,left,right) in enumerate(rows):
        if guard_sign:
            z=guard_sign*SEAT
            h=np.interp(y,[-1,.026,.104,.22,.246],[.00135,.00123,.00105,.00137,.001139])
        else:
            k=np.clip((y-.018)/(INNER-.018),0,1)
            z=axial(j)*(1.-k+k*INNER/OUTER)
            h=.000541-.00035*k
        a=V(left,y,z)
        b=V(right,y,z)
        q=np.array([a-Z*h,b-Z*h,b+Z*h,a+Z*h])
        if i==0:m.face(q,DARK,-Y)
        else:
            for k,v in enumerate([-Z,X,Z,-X]):
                pts=[last[k],last[(k+1)%4],q[(k+1)%4],q[k]]
                if k%2:
                    m.face(pts,'ba8756' if k==1 else '7c4629',v,uv=[WOOD]*4)
                else:
                    shift=int(k==2)
                    m.face(pts,WHITE,v,uv=[uv(ya,shift),uv(ya,1-shift),uv(y,1-shift),uv(y,shift)])
        last=q
        ya=y
    m.face(last,'c7975a',Y,uv=[WOOD]*4)
    return m

def metal(m,far=False):
    start=len(m.faces)
    # The spindle is common to the stack. The outer head is domed over a
    # two-step washer. The pressed head on the reverse is almost flush.
    m.cylinder(-SEAT*Z,SEAT*Z,.00252,DARK,10 if not far else 6,caps=False)
    for s in [-1,1]:
        profile=[(0,11.57,DARK),(4.51,11.57,ANTIQUE),(4.55,11.91,'a96e39'),
                 (4.27,12.24,'e9c481'),(3.41,12.3,'e8b563'),(3.1,12.3,'996439'),
                 (3.01,12.65,'dbaf6d'),(2.34,13.31,'ffd18e'),(1.13,13.73,'fddc93'),(0,13.81,'cf9e4e')]
        if far:profile=[profile[i] for i in [0,1,3,9]]
        pressing(m,profile,7 if far else 14,axis=s*Z)
    for p,c,uv,*_ in m.faces[start:]:uv[:]=BRASS

def binding(m,direction,angle):
    # The last rib has a narrow turned silk hem. It slips in a channel
    # underneath each batten. Its return faces close the bright slit
    # between silk and wood in the edge-on view. It turns with the reed.
    def hem(r):
        a=unitrad(angle)*r
        root=a+Z*(direction*.5*N*ZSTEP*r/OUTER)
        lip=a+side(angle)*(.000764*r/OUTER)+direction*Z*.00952
        return root,lip
    a,b=hem(INNER)
    c,d=hem(OUTER)
    for s in [-1,1]:
        m.face([a,b,d,c],'c79653' if s>0 else '775231',s*side(angle),uv=[BRASS]*4)

def facets(t):
    ids,f,stations=faces(div=1)
    p=shape(t,1)[tuple(f.transpose(2,0,1))]
    if t!=1:reference=shape(1,1)[tuple(f.transpose(2,0,1))]
    else:reference=p
    v=normal(np.cross(p[:,1]-p[:,0],p[:,3]-p[:,0]))
    return ids,p,reference,v

class Fan(Alloy):
    def __init__(self,t,design=russet,level=0):
        self.angle=t
        self.marks=[]
        super().__init__(*design(),rough=.58)
        metal(self,level>0)
        self.r0=len(self.faces)
        for j in range(N+1):
            a=radial(j,t)
            self.marks.append(len(self.faces))
            self.put(blade(j,coarse=level>0),R=rot(-np.degrees(a),Z))
            if j in [0,N]:binding(self,1 if j else -1,a)
        for s in [-1,1]:
            a=guard(t) if s==1 else radial(0,t)
            self.marks.append(len(self.faces))
            self.put(blade(guard_sign=s,coarse=level>0),R=rot(-np.degrees(a),Z))
        self.marks.append(len(self.faces))
        ids,p,reference,v=facets(t)
        for i,(j,q,r,n) in enumerate(zip(ids,p,reference,v)):
            self.face(q,WHITE if j<2 else 'dfb567',
               uv=panel_uv(r,j==1) if j<2 else [BRASS]*4,norm=n)
    def followers(self):
        # Gather one compact movement group for each dynamic vertex, even
        # across UV seams where positions may be duplicated in the GLB.
        p,n,c,tex,f=self.arrays()
        cuts=np.cumsum([0]+[len(p)-2 for p,*_ in self.faces])
        groups=np.full(len(p),-1)
        for j,(a,b) in enumerate(zip(self.marks,self.marks[1:])):
            ii=f[cuts[a]:cuts[b]].reshape(-1)
            assert all(groups[ii]==-1)
            groups[ii]=j
        tail=f[cuts[self.marks[-1]]:].reshape(-1,6)
        ids=tail[:,[0,1,2,5]]
        assert all(groups[ids.ravel()]==-1)
        return p,n,groups,ids
