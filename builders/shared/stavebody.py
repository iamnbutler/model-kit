"""Open coopered oak tub. Dimensions below in mm. The iron returns
are parts of the stave profile, with no second barrel inside. Four
bands at hand distance. The lip, bore and centre of the tap register
in all reductions. Sloping staves retain the same central flat.
"""
from __future__ import annotations
from mesh import V,O,X,Y,Z,unit,rgb,blend,tint,mix
from math import sin,cos,tau,pi
from dataclasses import dataclass
from itertools import chain
from functools import cached_property
import numpy as np
import coopers as kit
WIDTH=512.
WATER=752.
THROAT=241.
TAP=168.
MOUTH=800.
BASE,END=96.,239.
STAVES=(16,12,8,7)
NAME='lb-oak-rain-butt'
ARCH=[(0.,255.),(56.,266.),(96.,272.),(239.,291.),(277.,294.),(402.,300.),
      (555.,293.),(593.,290.),(714.,271.1),(752.,266.),(800.,260.)]
INSIDE=[(34.,236.),(96.,249.),(239.,268.),(404.,277.),(601.,265.9),
        (WATER,THROAT),(MOUTH,235.4)]
HOOPS=[(56.,96.),(239.,277.),(555.,593.),(714.,752.)]
def measure(y,void=False):
    x,r=zip(*(INSIDE if void else ARCH))
    return np.interp(y,x,r)
def directions(n):
    a=(np.arange(n)-.5)*(tau/n)
    return np.stack([np.sin(a),np.zeros(n),np.cos(a)],axis=1)/cos(pi/n)
def profile(l):
    # Rows as (height, radius to flat, wrap, brightness). The wrap
    # specifies the band *leading up to* the row. No hidden floating
    # belt, heel or interior lining.
    if l==3:
        # Below thirteen pixels high, keep six broad rings. The
        # throat still takes a 241 mm apothem fill. Leave enough
        # weight for the brass silhouette on the sunny side.
        return [(0.,248.,'wood',.866),(392.,287.,'wood',1.038),
            (800.,253.,'lip',1.),(800.,234.,'cap',.912),
            (WATER,THROAT,'inner',.691),(34.,236.,'inner',.374)]
    full=not l
    path=[]
    def row(y,r,tag='wood',value=1.):
        path.append((y,r,tag,value))
    if not l:
        row(7.,231.,value=.63)
        row(.0,234.,'cap',.85)
        row(.0,250.5,'cap',.87)
        row(4.5,measure(4.5),'cap',.9)
    else:row(.0,measure(0.),value=.83)
    for j,(bottom,top) in enumerate(HOOPS if full else ()):
        if j==2:row(402.,measure(402.),value=1.025)
        row(bottom,measure(bottom),value=.731)
        row(bottom+3.36,measure(bottom+3.36)+5.84,'iron-',.951)
        row(top-2.781,measure(top-2.781)+5.84,'iron',1.055)
        row(top,measure(top),'iron+',.974)
    if l==1:
        for y in (96.,239.,402.,555.,735.):
            row(y,measure(y)+(2.9 if y not in (402.,555.)else .58))
    elif l==2:
        for y in (202.,511.):
            row(y,measure(y)-.92)
    if full:
        row(796.,measure(796.),'lip',.986)
        row(800.,256.33,'cap',1.013)
        row(800.,239.,'cap',1.)
        row(796.,measure(796.,True),'cap',.866)
    else:
        row(MOUTH,measure(MOUTH),'lip')
        row(MOUTH,measure(MOUTH,True),'cap',.866)
    row(WATER,THROAT,'inner',.734)
    if full:row(601.,measure(601.,True),'inner',.606)
    if l<2:row(404.,measure(404.,True),'inner',.51)
    if l<2:
        row(END,measure(END,True),'inner',.415)
        row(BASE,measure(BASE,True),'inner',.379)
    row(34.,measure(34.,True),'inner',.338)
    return path

class Tub:
    def __init__(self,level):
        self.m=kit.material(level)
        self.l=level
        self.n=STAVES[level]
        self.q=directions(self.n)
        self.size=kit.NATIVE[level]
        self.rng=np.random.default_rng(443)
        self.root=cos(pi/self.n)
        self.lip=self.rng.uniform(-2.99,3.26,self.n)
        if level>=2:self.lip[:]=0.
        self.gain=np.array([1.042,.88,1.073,.939,1.034,.881,1.036,.938,.937,1.021,.896,1.081,.89,1.124,.871,1.064])
        self.slots=np.array([3,7,5,4,2,1,6,0,4,1,3,5,7,2,0,6])
        self.walls={}
        self.ends=[]
    def face(self,p,c,d=None,uv=None,normal=None,smooth=None):
        p=np.asarray(p)
        if uv is None:uv=kit.DARK
        if np.isscalar(uv):
            if uv in (kit.GOLD,kit.BLUE)and len(p)==4:
                x=uv+19.*sin(.684*len(self.m.faces))
                uv=np.array([[x-19.,484.],[x+18.,485.],[x+17.,506.],[x-17.,505.]])
            else:uv=np.tile([float(uv),kit.IRIS],(len(p),1))
        self.m.face(p*.001,c,d,np.asarray(uv)*self.size/WIDTH,norm=normal,smooth=smooth)
    def ring(self,y,r):return self.q*r+Y*(y+(self.lip if y>=795. else np.zeros(self.n)))[:,None]
    def disk(self,row,up,tone):
        # A convex disk with a zigzag diagonal strip, one affine UV.
        p=row
        uv=np.array([256.,191.])+p[:,[0,2]]*[.727,.677 if not self.l else .17]
        j=0;k=len(row)-1
        while k-j>=2:
            if (k-j)%2:
                a=[j,j+1,k];j+=1
            else:
                a=[j,k-1,k];k-=1
            self.face(p[a],tint('e4ceb3',tone),up,uv[a])
    def pigment(self,i,p,band):
        if band.startswith('iron'):
            shade=1.-.053*cos(4.*pi*i/self.n)
            return np.repeat((V(255.,251.,239.)*shade)[None],len(p),axis=0)
        c=V(240.,248.,244.) if i%3==0 else V(252.,240.,224.)if i%3==1 else V(239.,242.,233.)
        v=(.824+.176*np.clip(p[:,1]/129.,0.,1.))[:,None]
        return c*self.gain[i]*v
    def tex(self,i,p,band):
        u=np.array([0,1,1,0])
        alpha=np.array([0,0,1,1])
        if band.startswith('iron'):
            # Stagger the lap, reverse the wet edge on alternate
            # hoops and shift the scale of the bloom at each join.
            j=int(np.argmin(abs(np.mean(p[:,1])-np.mean(HOOPS,axis=1))))
            d=(i-[10,1,14,0][j])%self.n
            pick=1.-u if ((i+j)*7)%5<2 else u
            if d:
                a=119.+(97.*d+171.*j+51.*i*j)%276.
                x=a+pick*(79.+11.17*(d%3))
            else:x=6.+pick*112.
            y=kit.DENT-(alpha if j%2 else 1.-alpha)*(kit.DENT-kit.LEAD)
            if band=='iron-':y=kit.DENT-alpha*1.3
            if band=='iron+':y=kit.LEAD+1.3-alpha*1.3
        else:
            edge=(1.31 if self.l==0 else 1.55 if self.l==1 else 2.284)
            x=self.slots[i]*64.+edge+(64.-2.*edge)*(u if i<8 else 1.-u)
            y=kit.TOP+(kit.FOOT-kit.TOP)*(1.-p[:,1]/MOUTH)
            if band=='cap':
                y=kit.SUN+(kit.RAIN-kit.SUN)*alpha
            if band=='inner':
                x=np.roll(x,2)
        return np.stack([x,y],axis=1)
    def build(self):
        path=profile(self.l)
        rings=[self.ring(*p[:2])for p in path]
        self.disk(rings[0],-Y,.782)
        for a,b,lo,hi in zip(path,path[1:],rings,rings[1:]):
            band=b[2]
            for i in range(self.n):
                j=(i+1)%self.n
                p=np.stack([lo[i],lo[j],hi[j],hi[i]])
                stain=self.pigment(i,p,band)
                uv=self.tex(i,p,band)
                c=np.clip(stain*np.array([a[3],a[3],b[3],b[3]])[:,None],0.,255.)
                if i==0 and min(a[0],b[0])<TAP<max(a[0],b[0]) and (self.l<3 or b[0]>a[0]):
                    void=a[0]>b[0]
                    k=[3,2,1,0]if void else[0,1,2,3]
                    self.walls[void]=(p[k],uv[k],c[k])
                    continue
                # Average normals across the curved planks. Leave the
                # corners and lips of the individual staves readable.
                smooth=None
                if band in ('wood','inner','lip'):smooth=(i,'inner'if band=='inner'else 'wood')
                if band.startswith('iron'):smooth=(a[0],b[0])
                self.face(p,c,None,uv,smooth=smooth)
        self.disk(rings[-1],Y,.401)
        assert len(self.walls)==(1 if self.l==3 else 2)
        return self
