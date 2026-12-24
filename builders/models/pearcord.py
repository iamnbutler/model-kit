"""Dormant espalier. One continuous surface, one draw. Smaller
branches terminate in the cut itself, with a warm wood colour on the
tip. Use the full trunk and all eight primary arms even at distance.
"""
import pearwood as core,pearwash as cloth
from mesh import V,X,Y,Z,O,unit,rgb,tint
from collections import defaultdict
import numpy as np
from functools import lru_cache
NAME='lb-trained-pear'
STATES=['near','room','distant']
def rows(level):
    raw=core.surface(level)
    t=np.stack([q[0]for q in raw])
    uv=np.stack([q[1]for q in raw])
    hues=np.stack([q[2]for q in raw])
    n=np.stack([q[4]for q in raw])
    bins=defaultdict(list)
    keys=np.unique(np.round(t.reshape(-1,3),8),axis=0,return_inverse=True)[1].reshape(-1,3)
    for j,row in enumerate(raw):
        for k in range(3):bins[(row[3],keys[j,k])].append((j,k))
    a=t[:,[1,2,0]]-t
    b=t[:,[2,0,1]]-t
    weight=np.arctan2(np.linalg.norm(np.cross(a,b),axis=2),np.sum(a*b,axis=2))
    final=np.zeros_like(t)
    for tag,cache in bins.items():
        j,k=np.array(cache).T
        h=unit(np.sum(n[j]*weight[j,k,None],axis=0))
        for i,v in cache:
            q=max(.0,min(1.,(.332-n[i]@h)*.951))
            w=unit((1.-q)*h+q*n[i])
            if w@n[i]<.259:w=n[i]
            final[i,v]=w
    return t,uv,hues,final
@lru_cache
def tree(l=0):
    design=cloth.surface(l)
    t,uv,col,n=rows(l)
    if l>=2:
        # Mean value of the winter bark repeat, including a little
        # lichen. Cut ends retain a warm note against a grey street.
        col=col*(V(.538,.517,.509))
    else:uv*=np.array(design.paint.image().size)
    for p,c,u,b in zip(t,col,uv,n):
        design.face(p*.001,c,uv=u if l<2 else None,norm=b)
    return design
def trunk():return tree(0)
def make(add):
    add('trained-pear','Bare espalier pear','Nature',
        'dormant twig espalier tree winter orchard garden wall fruit pear cordon branch trained leafless',
        'A bare pear in four tiers for a garden wall. Place at the foot of the stem. The crown spans X and faces +Z. All eight principal arms meet the same trunk.',
        trunk,(17.,13.),summary='Long trained limbs and clipped fruit spurs spread to each side of the upright. Each fork runs from the wood into a continuous collar.',
        states=[('room','Along the wall','Four tiers with eight short fruit spurs.',lambda:tree(1)),
                ('distant','At the gate','Keep the central leader and the eight arms.',lambda:tree(2))])
