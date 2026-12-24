"""Axisymmetric stampings. Sharp turns get a hard normal break. Round ones
carry the highlight through to the next ring. Forward millimetres.
"""
from mesh import *

def pressing(m,profile,n=16,*,axis=Y,at=O,ref=None,phase=0,u=None,crease=.51,group=None):
    """Ring list (r,h,sRGB[,sheet-y]). Include axis tips for solid parts.
    Radius/height are millimetres. Texture coordinates are pixels. A None
    row is flat vertex colour. Nonzero start/end radii leave a free rim.
    """
    B=basis(axis,ref)
    t=circle(n,phase)@B[:,:2].T
    z=B[:,2]
    pos=[at+(r*t+h*z)*.001 for r,h,*_ in profile]
    tangents=[]
    for a,b in zip(profile,profile[1:]):
        tangents.append(unit(V(b[1]-a[1],a[0]-b[0])))
    for j,(a,b) in enumerate(zip(profile,profile[1:])):
        def norm(k):
            q=tangents[j]
            if 0<=j+k<len(tangents):
                p=tangents[j+k]
                if p@q>crease and abs(q[1])<.998 and abs(p[1])<.998:q=unit(q+p)
            return t*q[0]+z*q[1]
        n0=norm(-1);n1=norm(1)
        for i in range(n):
            k=(i+1)%n
            ps=[pos[j][i],pos[j][k],pos[j+1][k],pos[j+1][i]]
            cs=[a[2],a[2],b[2],b[2]]
            ns=[n0[i],n0[k],n1[k],n1[i]]
            uv=None
            if u and len(a)==4 and len(b)==4 and a[3]!=None and b[3]!=None:
                width=(u[1]-u[0])/n
                uv=uvbox(u[0]+width*i,b[3],width,a[3]-b[3])
            if a[0]==0 or b[0]==0:
                drop=1 if not a[0] else 2
                ps.pop(drop);cs.pop(drop);ns.pop(drop)
                if uv:uv.pop(drop)
            m.face(ps,cs,uv=uv,norm=ns)

def strap(m,path,w,d,c,across=Z,caps=True):
    """A pressed bar bent in a single plane. Outside corners are mitered."""
    p=np.asarray(path,dtype=float)
    v=[unit(np.cross(across,b-a)) for a,b in zip(p,p[1:])]
    right=unit(across)
    rows=[]
    for j,point in enumerate(p):
        a=v[max(0,j-1)]
        b=v[min(len(v)-1,j)]
        side=(a+b)/(1+a@b)
        row=[point+x*right+y*side for x,y in rect(w,d)]
        if rows:
            old=rows[-1]
            for k in range(4):
                ps=[old[k-1],old[k],row[k],row[k-1]]
                m.face(ps,c,np.mean(ps,axis=0)-mix(p[j-1],point,.5))
        rows.append(row)
    if caps:
        m.face(rows[0],c,p[0]-p[1])
        m.face(rows[-1],c,p[-1]-p[-2])
