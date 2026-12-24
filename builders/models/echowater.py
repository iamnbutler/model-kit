"""Ripples inside straight-sided 216 mm vessels. A radial impulse
excites independent modes on a finite disc. The wall reflects the wave.
Only the liquid boundary is drawn, so interior hardware below it remains
visible. All calculations are offline. No physics extension at runtime.
"""
from finishset import Finishes,clear
from breeze import add_targets
from metalpress import pressing
from mesh import *
from revolving import split,join,accessor
from build import part
from scipy.special import j0,j1,jn_zeros
PERIOD=4.8
HEIGHT=2.928
RADIUS=.108
G=9.80665
LEVEL=[.027,.043,.092]
COUNTS=[2,3,4]
FIRST=[1.764,1.382,.987]
def water(name):
    return clear(name,ior=1.333,polish=.029,amount=.882,thickness=0.)
def moments(i):
    return np.arange(COUNTS[i])*PERIOD/COUNTS[i]+FIRST[i]
def profile(l):
    return [[0,4.,8.,12.,16.,21.,26.,32.,38.,45.,52.,59.,66.,73.,80.,87.,94.,100.,105.,107.986],
            [0,8.,15.,24.,36.,49.,62.,76.,89.,102.,107.986],
            [0.,104.,107.986]][l]
def ringmesh(l=0):
    rs=profile(l)
    m=Finishes(water('Rainwater'),both=True)
    n=[28,18,10][l]
    lower=None
    for j,r in enumerate(rs):
        a=0. if l==2 else max(0.,r-100.)/8.
        v=.00019*a+.00158*a**3
        u=circle(n if j>=len(rs)-2 else n//2)
        radial=np.column_stack((u[:,0],np.zeros(len(u)),-u[:,1]))
        pts=radial*.001*r+Y*v
        ns=Y-radial*(.02375+.5925*a*a if a>0. else 0.)
        if l==2:ns=Y+radial*(-.18 if j==len(rs)-1 else 0.)
        c=('d3e7e7' if r<103 else 'a2bac0') if j else 'c6d9df'
        if j>0:
            a=len(pts)//len(lower)
            for k in range(len(lower)):
                f=k*a
                if j==1:
                    if r==104.:
                        for d in range(f-a,f):m.face([O,pts[d],pts[d+1]],c,norm=[Y,ns[d],ns[d+1]])
                    else:m.face([O,pts[f-1],pts[f]],c,norm=[Y,ns[f-1],ns[f]])
                elif a==1:m.face([lower[k-1],pts[f-1],pts[f],lower[k]],c,norm=[norm[k-1],ns[f-1],ns[f],norm[k]])
                else:
                    assert a==2
                    for tri,vecs in [
                        ([lower[k-1],pts[f-2],pts[f-1]],[norm[k-1],ns[f-2],ns[f-1]]),
                        ([lower[k-1],pts[f-1],lower[k]],[norm[k-1],ns[f-1],norm[k]]),
                        ([lower[k],pts[f-1],pts[f]],[norm[k],ns[f-1],ns[f]])]:
                        m.face(tri,c,norm=vecs)
        lower=pts;norm=ns
    return m
class Waves:
    def __init__(self,i,l):
        self.i,self.l=i,l
    def glb(self,name):
        i,l=self.i,self.l
        m=ringmesh(l)
        p=m.arrays()[0].astype(float)
        raw=m.glb(name)
        count=[8,5][l]
        k=jn_zeros(1,count)/RADIUS
        # Zero slope at the rim. The dispersion term adds surface
        # tension to the gravity waves. Remove the constant volume mode.
        omega=np.sqrt((G*k+7.29e-5*k**3)*np.tanh(k*(LEVEL[i]-.0034)))
        q=np.linspace(0,RADIUS,1536)
        sigma=.00971 if not l else .0108
        pulse=-.674*np.exp(-.5*(q/sigma)**2)
        modes=j0(k[:,None]*q[None,:])
        amount=(modes@(pulse*q))/((modes**2)@q)/omega
        radius=np.linalg.norm(p[:,[0,2]],axis=1)
        dirs=np.column_stack((p[:,0],np.zeros(len(p)),p[:,2]))/np.maximum(radius,1.e-8)[:,None]
        shapes=[]
        for a,h in zip(k,amount):
            y=j0(radius*a)*h
            slope=-a*j1(radius*a)*h
            shapes.append(dict(POSITION=y[:,None]*Y,NORMAL=-slope[:,None]*dirs))
        # A slow, medium or quick beat. Key at impact and across the
        # following rebounds. The first and last pose match exactly.
        t=np.linspace(0.,PERIOD,337 if not l else 241)
        t=np.unique(np.round(np.r_[t,moments(i)],7))
        dt=(t-FIRST[i]+1.e-9)%(PERIOD/COUNTS[i])
        fade=np.clip(1.-(dt-.854)/.291,0.,1.)
        fall=1.86+(.0131*omega)**2*1.68
        weights=np.sin(dt[:,None]*omega)*np.exp(-dt[:,None]*fall)*fade[:,None]
        weights[np.abs(weights)<1.e-6]=0.
        weights[-1]=weights[0]
        return add_targets(raw,shapes,t,np.round(weights,6),'A drop in a pool')
def make(add):
    add('water-ring','Ripple in a round pan','Kitchen',
        'pot rain meniscus ring circular puddle ripple wave drink water animation reflection liquid',
        'Place the centre of this water surface 27 mm above the base of the retinned saucepan. The lip turns up against the 216 mm bore. Two rings in 4.8 seconds.',
        lambda:Waves(0,0),(32,33),base=('slow','Slow'),states=[
        ('steady','Steady','Three impacts, fill to 43 mm.',lambda:Waves(1,0)),
        ('fast','Quick','Four impacts, fill to 92 mm.',lambda:Waves(2,0)),
        ('room','Slow · room','Two ripples, 27 mm fill.',lambda:Waves(0,1)),
        ('room-steady','Steady · room','Three ripples, 43 mm fill.',lambda:Waves(1,1)),
        ('room-fast','Quick · room','Four ripples, 92 mm fill.',lambda:Waves(2,1)),
        ('distant','Still','Simplified rim for the distant saucepan.',lambda:ringmesh(2))],
        summary='The ripple advances out from the centre and returns from the curved edge. One transmissive draw, driven by a single weights track on the two animated levels.')
