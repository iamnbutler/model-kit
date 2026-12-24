"""A continuous fork holds a trained lateral to the leader.

Give a fork three bearing rings. Each plane must be a support plane
of their convex hull. Remove the polar caps, retaining the collar.
Reuse each rim in the next extrusion. Every root, limb and fruit
spur belongs to one indexed surface, including the remote proof.
"""
from mesh import Mesh,unit,X,Y,Z,V,rgb,tint,blend
from pearframe import *
from scipy.spatial import ConvexHull
from dataclasses import dataclass
from itertools import combinations
from math import acos,tan,tau
from collections import defaultdict,Counter

def axes(direction):
    z=unit(direction)
    a=unit(Z-z*(Z@z))
    return np.stack([a,np.cross(z,a)])
def count(level,branch):
    return [[8,5,4],[6,4,3],[3,3,3]][level][branch.order]
def take(p,normal,r,n):
    u=np.arange(n)*tau/n
    return p+np.column_stack([np.cos(u),np.sin(u)])@axes(normal)*r
@dataclass
class Rim:
    axis:object
    centre:object
    radius:float
    loop:object
    k:int
    val:float
    @property
    def n(self):return len(self.loop)
    def uv(self,i,start):
        return V(i/self.n+.041*self.k,(start+self.val)/377.+.12*self.k)
def rim(node,d,r,branch,v,level):
    return Rim(d,node,r,take(node,d,r,count(level,branch)),
               branch.key,v)
def joint(p,q,r,stem,height,level):
    # The old wood is slightly heavier below the branch collar. The
    # same construction works for a small spur on a very thin twig.
    u=unit(q.at-p)
    v=unit(r-q.at)
    w=unit(q.twig.cuts[0].at-q.at)
    dirs=np.array([-u,v,w])
    angles=[acos(np.clip(a@b,-1.,1.))for a,b in combinations(dirs,2)]
    radius=q.r
    margin=1.092
    sep=max(radius,q.twig.radius)*margin/tan(min(angles)*.5)+.303
    a=rim(q.at-sep*u,u,radius*1.056,stem,height-sep,level)
    b=rim(q.at+sep*v,v,radius*.979,stem,height+sep,level)
    c=rim(q.at+sep*w,w,q.twig.radius,q.twig,sep,level)
    gap=min(np.min((R.centre-W.loop)@d)
            for i,(R,d)in enumerate(zip([a,b,c],dirs))for j,W in enumerate([a,b,c])if j!=i)
    assert gap>.0,(stem.key,gap,sep,radius,q.twig.radius)
    return a,b,c
def surface(level):
    stem=plant(level)
    meshes=[]
    rings=[]
    blocks=[]
    def add(points,uv,col,g):
        t=np.array(points)
        assert len(t)==3 and len(uv)==3
        normal=unit(np.cross(t[1]-t[0],t[2]-t[0]))
        meshes.append([t,np.array(uv),np.array(col),g,normal])
    def tone(r,i):
        p=r.loop[i%r.n]
        key=r.k
        b=.963+.095*sin(p[1]*.018+p[0]*.014+key*.919)+.063*cos(i%r.n*2.615)
        base='baa688'if r.radius>12. else('c2a181' if r.radius>6. else 'b5784e')
        if r.centre[1]<86.:b*=.597+.418*(r.centre[1]/86.)
        return tint(base,b)
    def end(r,sgn):
        uv=(r.loop-r.centre)@axes(r.axis).T/191.+V(.376,.489)
        for i in range(1,r.n-1):
            ids=[0,i,i+1]if sgn>0 else [0,i+1,i]
            add(r.loop[ids],uv[ids],[tint('f2bf8d',.931)]*3,('tip',r.k))
    def span(a,b):
        assert a.n==b.n
        ds=b.centre-a.centre
        blocks.append(np.linalg.norm(ds))
        assert ds@(a.axis+b.axis)>.0,(a.k,a.centre,b.centre)
        for j in range(a.n):
            k=(j+1)%a.n
            pts=np.array([a.loop[j],a.loop[k],b.loop[k],b.loop[j]])
            col=np.array([tone(a,j),tone(a,k),tone(b,k),tone(b,j)])
            uv=np.array([a.uv(j,.0),a.uv(j+1,.0),b.uv(j+1,.0),b.uv(j,.0)])
            for i in ([0,1,2],[0,2,3]):add(pts[i],uv[i],col[i],'bark')
    def yoke(stems):
        space=np.vstack([s.loop for s in stems])
        hues=np.vstack([[tone(s,i)for i in range(s.n)]for s in stems])
        zones=np.repeat(np.arange(3),[s.n for s in stems])
        cap=ConvexHull(space)
        n=0
        for ids,eq in zip(cap.simplices,cap.equations):
            if len(set(zones[ids]))==1:continue
            q=space[ids]
            if np.cross(q[1]-q[0],q[2]-q[0])@eq[:3]<0.:ids=ids[::-1]
            u=np.argmax(abs(eq[:3]))
            uv=space[ids][:,[(u+1)%3,(u+2)%3]]*.00449
            add(space[ids],uv,hues[ids],'bark')
            n+=1
        assert n==len(space)+2,(n,len(space))
    def draw(start,branch,here):
        trail=start
        h=.0
        points=[here]+branch.nodes()
        rings.append((branch.key,start))
        for j,q in enumerate(branch.cuts,1):
            p=points[j-1]
            h+=np.linalg.norm(q.at-p)
            if q.twig:
                A,B,C=joint(p,q,points[j+1],branch,h,level)
                span(trail,A)
                yoke((A,B,C))
                draw(C,q.twig,q.at)
                trail=B
            else:
                d=unit(q.at-p)
                if j+1<len(points):d=unit(d+unit(points[j+1]-q.at))
                other=rim(q.at,d,q.r,branch,h,level)
                span(trail,other)
                trail=other
        end(trail,1)
    first=rim(FOOT,Y,stem.radius,stem,.0,level)
    end(first,-1)
    draw(first,stem,FOOT)
    return meshes
