"""One little russet tie. Stretch along Z, size the opening along
Y, keep the strap width on X. The narrow end towards -Z goes round
the wire. The broader curve fits the living wood without pinching.
Geometry in mm. One continuous torus, all colour on the vertices.
"""
from mesh import Mesh,V,X,Y,Z,rgb,unit,tint,blend
from scipy.spatial import ConvexHull
from math import sin,cos,pi,tau
import numpy as np
from functools import lru_cache
WIDTH=12.1
NAME='lb-orchard-tie'
@lru_cache
def inner():
    p=[]
    for z,r in [(-49.5,3.394),(49.5,10.473)]:
        for j in range(10):
            a=tau*(j+.5)/10.
            p.append(V(r*cos(a),z+r*sin(a)))
    q=np.array(p)
    return q[ConvexHull(q).vertices]
def section():
    p=inner()
    e=np.roll(p,-1,axis=0)-p
    n=np.column_stack([e[:,1],-e[:,0]])/np.linalg.norm(e,axis=1)[:,None]
    h=np.sum(n*p,axis=1)
    return p,n,h
def build():
    p,n,h=section()
    b=np.array([np.linalg.solve(n[[i-1,i]],h[[i-1,i]]+1.966)for i in range(len(h))])
    # Heavy reinforcing collar at the terminal on the outside of
    # the curve. The lining remains unbroken beneath the turn.
    edge=.5*WIDTH
    def pt(x,s):return V(x,*s)*.001
    m=Mesh(rough=.818)
    for j in range(len(p)):
        a=p[j-1];z=p[j]
        v=b[j-1];w=b[j]
        tone=1.+.137*sin(j*1.71)
        near=min(a[1],z[1])>55.
        rust=tint('8e4b2b' if near else '96613d',tone)
        face=[pt(-edge,v),pt(-edge,w),pt(edge,w),pt(edge,v)]
        m.face(face,rust,V(0.,*n[j-1]))
        m.face([pt(-edge,a),pt(edge,a),pt(edge,z),pt(-edge,z)],'633f2d',-V(0.,*n[j-1]))
        for sign in (-1.,1.):
            x=edge*sign
            m.face([pt(x,a),pt(x,z),pt(x,w),pt(x,v)],
                ['764832','72442e','bf8453','d1935f'],X*sign)
    return m
def make(add):
    add('orchard-tie','Russet training tie','Materials',
      'belt loop strap leather orchard fruit tree binding tie espaliers trellis wire vineyard band',
      'A tapered strip for a single branch. The opening runs along Z, with the small return on the negative side. Scale Y and Z independently. Keep the 12.1 mm width on X.',
      build,(66.,27.),summary='A leather loop with a narrow lining, cut edges and a stronger outer turn. Use with a pair of wires, a branch or a garden cane.')
