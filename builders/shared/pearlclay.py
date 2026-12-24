"""Join thrown work to a pulled spout or grip, in millimetres.

Rims have a start at phase zero. Keep texture seams out of the
connectivity test. A separate island is allowed to turn over on
the sheet. No coincident caps inside a joint and no hidden plug
at the spout. Resolve winding on the resulting clay surface.
"""
from mesh import V,X,Y,Z
import numpy as np
from scipy.interpolate import PchipInterpolator
from collections import defaultdict
from dataclasses import dataclass
from math import pi,tau,sin,cos,atan2,sqrt,hypot,radians

def unit0(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-15)
@dataclass(frozen=True)
class Ring:
    xyz:object
    u:object
    @property
    def n(self):return len(self.u)
    def at(self,i):return self.xyz[i%self.n]
    def phase(self,i):return float(self.u[i%self.n]+i//self.n)
def ring(x,u=None):
    p=np.asarray(x,float)
    a=np.arange(len(p),dtype=float)/len(p) if u is None else np.array(u)
    assert p.shape==(len(a),3)and np.all(np.diff(a)>0)
    return Ring(p,a)
def turn(n,r,y):
    if not r:return ring([V(.0,y,.0)])
    t=np.arange(n)*tau/n
    return ring(np.column_stack((r*np.cos(t),np.full(n,y),r*np.sin(t))))
def oval(x,y,angle,w,h,n):
    # Cross section in the plane of the pull. Keep the zero
    # meridian at the front of the pot along the whole run.
    s=radians(angle)
    a=V(-sin(s),cos(s),.0)
    t=np.arange(n)*tau/n
    return ring(V(x,y,.0)+np.outer(np.cos(t),Z*w)+np.outer(np.sin(t),a*h))
def diagonal(q):
    # Maximize the worst triangle quality in each quadrangle.
    p=np.array([x for x,t in q])
    a,b,c,d=p
    def area(x,y,z):
        u=y-x;v=z-x
        return np.linalg.norm(np.cross(u,v))/(np.dot(u,u)+np.dot(v,v)+np.dot(v-u,v-u))
    f=min(area(a,b,c),area(a,c,d))
    g=min(area(a,b,d),area(b,c,d))
    return g>f+1.e-10
class Clay:
    def __init__(self):
        self.tri=[]
        self.closed=False
    def add(self,group,tile,*points):
        assert not self.closed
        if len(points)==4:
            a,b,c,d=points
            if diagonal(points):b,c,d,a=points
            self.add(group,tile,a,b,c)
            self.add(group,tile,a,c,d)
            return
        assert len(points)==3
        p,u=map(np.array,zip(*points))
        self.tri.append((p,u,group,tile))
    def band(self,lo,hi,tile,group,v=.0,w=1.,omit=()):
        # Join adjacent circular sections, with a transition
        # between angular resolutions at the shoulder or neck.
        if lo.n==1 or hi.n==1:
            x,y,s,t=(lo,hi,v,w)if lo.n==1 else(hi,lo,w,v)
            assert y.n>2
            for j in range(y.n):
                a,b=y.phase(j),y.phase(j+1)
                self.add(group,tile,(x.at(0),((a+b)*.5,s)),
                        (y.at(j),(a,t)),(y.at(j+1),(b,t)))
            return
        if lo.n==hi.n:
            for j in range(lo.n):
                if j in omit:continue
                def pt(r,i,t):return (r.at(i),(r.phase(i),t))
                self.add(group,tile,pt(lo,j,v),pt(hi,j,w),pt(hi,j+1,w),pt(lo,j+1,v))
            return
        assert not omit
        i=j=0
        while i<lo.n or j<hi.n:
            a,b=lo.phase(i+1),hi.phase(j+1)
            move=(j==hi.n or (i<lo.n and a<=b+1.e-7))
            also=(i==lo.n or (j<hi.n and b<=a+1.e-7))
            row=[(lo.at(i),(lo.phase(i),v)),(hi.at(j),(hi.phase(j),w))]
            if also:
                j+=1
                row.append((hi.at(j),(b,w)))
            if move:
                i+=1
                row.append((lo.at(i),(a,v)))
            self.add(group,tile,*row)
    def close(self):
        if self.closed:return self
        edges=defaultdict(list)
        p=np.stack([v[0]for v in self.tri])
        xyz,f=np.unique(p.reshape(-1,3).round(6),axis=0,return_inverse=True)
        f=f.reshape(-1,3)
        for i,face in enumerate(f):
            assert len(set(face))==3,(i,p[i])
            for a,b in zip(face,np.roll(face,-1)):
                edges[(min(a,b),max(a,b))].append((i,1 if a<b else -1))
        adj=defaultdict(list)
        for pair,polys in edges.items():
            if len(polys)!=2:raise AssertionError((xyz[list(pair)],polys))
            (a,p0),(b,q0)=polys
            adj[a].append((b,-p0*q0))
            adj[b].append((a,-p0*q0))
        sense={0:1}
        todo=[0]
        while todo:
            i=todo.pop()
            for j,u in adj[i]:
                if j in sense:assert sense[j]==u*sense[i]
                else:
                    sense[j]=u*sense[i]
                    todo.append(j)
        assert len(sense)==len(f)
        self.euler=len(xyz)-len(edges)+len(f)
        vols=np.einsum('ij,ij->i',np.cross(p[:,0],p[:,1]),p[:,2])/6.
        sign=np.array([sense[x]for x in range(len(f))])
        self.volume=abs(float(vols@sign))
        sign*=1 if vols@sign>0 else -1
        for i in np.flatnonzero(sign<0):
            x,u,g,h=self.tri[i]
            self.tri[i]=x[::-1],u[::-1],g,h
        self.closed=True
        return self
    def arrays(self):
        self.close()
        p,uv,groups,tiles=zip(*self.tri)
        return np.stack(p),np.stack(uv),np.array(groups),np.array(tiles)
    def normals(self):
        t,uv,g,_=self.arrays()
        edge=np.roll(t,-1,axis=1)-t
        direc=unit0(edge)
        a,b=direc,-np.roll(direc,1,axis=1)
        angles=np.arccos(np.clip((a*b).sum(-1),-1.,1.))
        normal=unit0(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
        kinds=np.unique(g,return_inverse=True)[1]
        p=np.column_stack((t.reshape(-1,3).round(6),np.repeat(kinds,3)))
        _,ids=np.unique(p,axis=0,return_inverse=True)
        acc=np.zeros((np.max(ids)+1,3))
        np.add.at(acc,ids.ravel(),(angles[:,:,None]*normal[:,None,:]).reshape(-1,3))
        return unit0(acc)[ids.reshape(-1,3)]
    def into(self,material,boxes):
        t,u,g,names=self.arrays()
        dirs=self.normals()
        for p,w,name,n in zip(t,u,names,dirs):
            x,y,width,height=boxes[name]
            coords=w*[width,-height]+[x,y+height]
            material.face(p*.001,'ffffff',uv=coords,norm=n)
        return material

class Belly:
    """Patch corners from a rectangular latitude grid onto an oval.

    The adjusted vertices stay on the smooth generating profile.
    Both sides share the exact cut edges. The old rectangular patch
    and any unused interior vertices are discarded.
    """
    def __init__(self,n,profile):
        self.n=n
        self.omit=defaultdict(set)
        self.loops=[turn(n,r,y)for r,y in profile]
        self.ys=np.array([y for r,y in profile])
        self.rad=PchipInterpolator(self.ys,[r for r,y in profile])
    def hole(self,side,first,last,w,cy,a,b):
        n=self.n
        c=0 if side>0 else n//2
        assert side in (1,-1)and n%2==0 and (last-first)%2==0
        lead=(last-first)//2
        links=[]
        drawn=set()
        for j in range(first,last+1):
            for i in range(c-w,c+w+1):
                if j<last and i<c+w:self.omit[j].add(i%n)
                if j not in (first,last)and abs(i-c)!=w:continue
                phi=atan2((j-first-lead)/lead,(i-c)*side/w)
                f=(phi/tau)%1.
                z=a*cos(phi);y=cy+b*sin(phi)
                r=float(self.rad(y))
                x=side*sqrt(r*r-z*z)
                p=V(x,y,z)
                t=self.loops[j]
                t.xyz[i%n]=p
                u=atan2(z,x)/tau
                t.u[i%n]=u+round((i%n)/n-u)
                assert (j,i%n)not in drawn
                drawn.add((j,i%n))
                links.append((f,p))
        seq=sorted(links,key=lambda row:row[0])
        return ring([p for q,p in seq],[q for q,p in seq])
    def join(self,d,tile,group):
        rails=(self.ys-self.ys[0])/(self.ys[-1]-self.ys[0])
        for j,(a,b)in enumerate(zip(self.loops,self.loops[1:])):
            d.band(a,b,tile,group,rails[j],rails[j+1],self.omit[j])
