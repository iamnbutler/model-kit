"""Offline, in metres. Free hems in the lower opening of a sash.
The curtain is cut on the straight. Stiffness in the return stitches and
a few retained crease lines keep the gatherings at the top. The open
window drives the motion. No wind, time or solver is needed for placement.
"""
from draping import *
from pavers import ramp
FLOW=6.8125
ROD=.203
BROW=2.527
SILL=.762
TOP=.042
HEM=1.838
NX=32
NY=18
TICKS=218
SPANS=4
U=np.linspace(0.,1.,NX+1)
VECT=np.linspace(0.,1.,NY+1)
INSIDE=.394
OUTSIDE=.906
def mounts(side):
    # Eight rings. Each pair takes a reverse fold.
    return [side*(INSIDE+.064*j)for j in range(9)]
def festoon(side):
    s=side
    x=INSIDE+(OUTSIDE-INSIDE)*U
    coord=U*tau*4
    z=ROD+.0375*np.sin(coord)*(.93-.084*np.sin(U*tau+.691*side))
    first=np.column_stack([s*x,np.zeros_like(U)-TOP,z])
    first[:,1]+=.002*np.cos(coord*2)-.002
    span=np.r_[0,np.linalg.norm(np.diff(first,axis=0),axis=1).cumsum()]
    q=Quilt(span[-1],HEM,NX,NY,bend=.041,shear=.349)
    vert=q.index
    q.ref[:,0]=np.tile(span,NY+1)
    q.ref[:,2]+=HEM*.5
    for j,h in enumerate(VECT):
        # A slightly lengthened hem makes room for a small flare.
        a=first.copy()
        a[:,1]-=HEM*h
        a[:,0]+=s*h*.039*(U-.253)
        a[:,2]+=h*.007*np.sin(tau*U+.35*s)
        q.p[vert[j]]=a
    q.links.clear()
    for u,v,k,c in [(1,0,.998,.986),(0,1,.9995,.999),
                    (1,1,.478,.442),(-1,1,.478,.442),(0,2,.368,.166),(0,3,.071,.044),
                    (2,0,.037,.037),(4,0,.018,.018)]:
        i=vert[:NY+1-v,max(0,-u):NX+1-max(0,u)]
        j=vert[v:,max(0,u):NX+1+min(0,u)]
        d=np.linalg.norm(q.ref[i]-q.ref[j],axis=2)
        if u in (2,4):d=np.linalg.norm(q.p[i]-q.p[j],axis=2)
        q.stitch(i,j,d,extension=k,compression=c)
    q.pin(vert[0])
    q.uv[:,0]=np.tile(span/span[-1],NY+1)
    q.uv[:,1]=np.repeat(VECT,NX+1)
    if side<0:q.f=q.f[:,::-1].copy()
    return q
def normals(p,f):
    t=p[f]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    A=np.zeros_like(p)
    for i in range(3):np.add.at(A,f[:,i],n)
    return A/np.maximum(1.e-14,np.linalg.norm(A,axis=1,keepdims=True))
@lru_cache
def flow(side):
    q=festoon(side)
    # 128 physics frames per second. The force is held for four frames.
    sub=4
    dt=FLOW/(TICKS*sub)
    relax=dict(step=dt,sub=7,drag=.974,maximum=.00721,floor=-3.)
    q.relax(160,**relax)
    cloth=[]
    height=q.uv[:,1];u=q.uv[:,0]
    for j in range(TICKS*3):
        phase=(j%TICKS)*tau/TICKS
        lift=ramp(height,.478,.766)*(.89-.329*u)
        gust=(.499+.255*np.cos(phase*2.0-2.21)+.146*np.cos(phase*3.0-1.24)+.114*np.sin(phase*5.+.29*side))
        twist=phase*4.-3.22*height+s_offset(side,u)
        wind=lift*(.18+3.06*gust+.617*np.sin(twist)+.22*np.sin(twist*1.96+u*2.04))
        xwind=lift*(.342*np.sin(phase*3.-1.73*height)+side*.182*np.cos(twist))
        q.v+=sub*dt*(Z*wind[:,None]+X*xwind[:,None])
        q.relax(sub,**relax)
        if j>=2*TICKS:cloth.append(q.p.copy())
    arr=np.array(cloth)
    assert np.isfinite(arr).all() and np.max(abs(arr))<3.
    return arr
def s_offset(side,u):return side*.659-1.4*u
def cut(a,l):
    sx,sy=(1,2,4)[l],(1,2,6)[l]
    rows=np.arange(0,NY+1,sy)
    # Pick the actual tips of each fold in the smallest copy.
    cols=np.arange(0,NX+1,sx) if l!=2 else np.r_[0,np.arange(2,NX,4),NX]
    ids=np.arange((NX+1)*(NY+1)).reshape(NY+1,NX+1)[np.ix_(rows,cols)].ravel()
    u,v=len(cols)-1,len(rows)-1
    q=Quilt(1.,1.,u,v)
    q.uv=a.uv[ids]
    q.f=q.f[:,::-1] if a.p[0,0]<0 else q.f
    return ids,q
def pair(l=0):
    tiles=[];tex=[];faces=[];off=0
    for s in (-1,1):
        ids,q=cut(festoon(s),l)
        frames=flow(s)[:,ids]
        tex.append(q.uv)
        tiles.append(frames)
        faces.append(q.f+off)
        off+=len(ids)
    p=np.concatenate(tiles,axis=1)
    return p,np.vstack(faces),np.vstack(tex)
