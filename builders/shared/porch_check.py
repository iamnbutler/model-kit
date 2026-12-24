"""Edge intersections between the cloth and chair surfaces."""
from fit import intersections
from support import geometry
import numpy as np

EPS=.00000045
def bounds(t):return np.array([t.min((0,1)),t.max((0,1))])
def mm(t,n=2):return np.round(t*1000,n)
def clip(a,b,eps=EPS):
    if not len(a):return a
    return a[((a.min(1)<b[1]+eps)&(a.max(1)>b[0]-eps)).all(1)]
def meet(a,b,eps=EPS):
    if not len(a)or not len(b):return np.empty((0,3))
    h=clip(a,bounds(b),eps)
    g=clip(b,bounds(a),eps)
    if not len(h)or not len(g):return np.empty((0,3))
    return np.vstack((intersections(h,g,eps),intersections(g,h,eps)))
