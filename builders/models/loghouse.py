"""A compact wood store with a vented floor and a folded zinc top.

Inside, a 1088 mm opening. Floor at 101 mm. The roof discharges at
the back, away from the visitor. Keep both side bearings, footing,
rack floor and slope intact in the two smaller versions.
"""
import ruckwood as wood
from mesh import V,unit,X,Y,Z,O,rect,mix,rgb,tint,blend
from math import sin,cos,pi,tau
import numpy as np

NAME='lb-rick-stand'
H=895.
GRADE=.211
WIDTH=1088.
BED=101.
SPAN=244.
STATES=['near','room','distant']
def height(z):return H+GRADE*z
def square(w,d,r):
    if not r:return rect(w,d)
    return rect(w,d,min(w*.28,d*.28,r))
class Stand:
    def __init__(self,l):
        self.m=wood.foundation(l)
        self.l=l
        self.size=wood.SIZES[l]/512.
    def page(self,i,d):
        a,b,c,t=wood.stretch(i,d,self.l)
        # Boards run in V. The zinc runs in U on the folded return.
        def uv(s,r):
            if i>=16:return self.size*V(a+c*r,b+t*s)
            return self.size*V(a+c*s,b+t*(1.-r))
        return uv
    def board(self,centre,along,across,w,h,dye='fffcf0',idx=1,
              edge=2.774,warp=.0,cliptop=False,ends='',blank='',joint=.901):
        # Sweep the section along the grain. The plate is raked in
        # Y after the cuts, so post tops and the pitched roof meet
        # on the same plane, with no triangular cavity under the cap.
        a=np.asarray(along)
        q=unit(across)
        e=unit(a)
        D=np.linalg.norm(a)
        z=unit(np.cross(q,e))
        assert abs(q@e)<1.e-8 and D>.0 and w>.0 and h>.0
        bevel=self.l==0 and edge>.0
        shape=np.array(square(w,h,edge if bevel else .0))
        k=len(shape)
        def bend(p,t):
            if cliptop and not t:return p
            return p+Y*(warp*p[2])
        def ring(t):
            return np.array([bend(centre+(t-.5)*a+u*q+v*z,t)for u,v in shape])*.001
        lo,hi=ring(0),ring(1)
        for j,(face,dir) in enumerate([(lo,-e),(hi,e)]):
            if str(j)in ends:continue
            uv=self.page(idx if idx>=16 else 24,w)
            ink=dye if idx>=16 else blend('b58054','e0b285',.42)
            self.m.face(face,tint(ink,.931),dir,
                uv=[uv(x/w+.5,y/h+.5)for x,y in shape])
        high=tint(dye,1.)
        for j in range(k):
            m=(j+1)%k
            key='a:b:c:d:'[j] if bevel else 'abcd'[j]
            if key in blank:continue
            # Base colour at long edges and a catch light at bevels.
            scalar=1.139 if key==':' else .979+.032*sin(1.715*idx+j*.276)
            pixels=self.page(idx if idx>=16 else (idx+j//(2 if bevel else 1))%8,D)
            if key==':':u,v=.038,.154
            else:u,v=(1.,.0)if(idx+j)%2 else(.0,1.)
            tone=tint(high,scalar)
            cs=[tint(tone,joint),tone,tone,tint(tone,joint)]
            # sides wind out in x,z section order, with the post grain up
            self.m.face([lo[j],hi[j],hi[m],lo[m]],cs,
                        (shape[j,0]+shape[m,0])*q+(shape[j,1]+shape[m,1])*z,
                        uv=[pixels(u,0),pixels(u,1),pixels(v,1),pixels(v,0)])
    def fasten(self,p,out,lead,r=5.97):
        if self.l:return
        b=unit(out)
        u=unit(lead)
        v=np.cross(b,u)
        xy=np.stack([np.cos(np.arange(6)*tau/6),np.sin(np.arange(6)*tau/6)],1)
        row=xy@np.stack([u,v])
        first=.001*(p+row*r)
        cap=.001*(p+.321*r*b)
        uv=self.page(25,r)
        for j in range(6):
            k=(j+1)%6
            self.m.face([first[j],first[k],cap],
                ['61503d','6f5d43','b7a284'],b,
                uv=[uv(.5+x*.41,.5+y*.41)for x,y in [xy[j],xy[k],(.0,.0)]],
                norm=[unit(b+.454*row[j]),unit(b+.454*row[k]),b])
    def floor(self):
        # The bed boards have their full length in X. At distance the
        # single flat upper face replaces the two narrow slots.
        if self.l<2:
            for j,z in enumerate([-163.,0.,163.]):
                self.board(V(0,87,z),WIDTH*X,Z,159.8,28.,'deded2',j+1,2.532)
            for s in [-1.,1.]:
                self.board(V(s*506.,46.5,0),468.*Z,X,76.,53.,'b1ac9d',3)
            if self.l==0:
                self.board(V(0.,46.,0.),468.*Z,X,68.,54.,'a5a492',2)
                for z in [-188.,188.]:
                    for s in (-1.,1.):
                        self.board(V(251.*s,46.,z),434.*X,Y,49.9,52.,'ae9880',4)
            else:
                for z in [-188.,188.]:
                    self.board(V(0.,46.,z),936.*X,Y,49.9,52.,'ae9880',4,ends='01')
        else:
            self.board(V(0,63.,0),WIDTH*X,Z,486.,76.,'cbb59c',2)
    def jamb(self,s):
        for u in [-1.,1.]:
            x=576.*s
            z=167.*u
            f=18. if not self.l else 0.
            self.board(V(x,.5*(H+f),z),(H-f)*Y,X,64.,88.,
                'e3e0d6',round(3.+s+2*u),3.587,GRADE,True)
            if not self.l:
                self.board(V(x,9.,z),18.*Y,X,66.,90.,'524f40',25,3.587)
                for y in [57.,844.]:
                    self.fasten(V(x,y+(u*27. if y>500. else 0.),211.*u),u*Z,X)
        # Top plate receives the roof and extends past both uprights.
        self.board(V(s*576.,H+27.5,0.),594.*Z,X,62.,55.,
                      '9cbeaa',7,2.61,GRADE)
        if self.l<2:
            # Two opposing edges and a diagonal outside the posts
            # carry the wind load. All three are on the same face.
            for y in [168.,752.]:
                self.board(V(s*620.,y,0.),478.*Z,Y,53.,24.,'bdc5b1',2)
                for z in [-167.,167.]:
                    self.fasten(V(s*632.,y,z),s*X,Y,5.173)
            along=452.*Y+349.*Z
            self.board(V(s*620.,459.,0.),along,unit(np.cross(X,along)),59.,24.,
                          'b6b9a5',6,2.36)
            for v in [-1.,1.]:
                self.fasten(V(s*632.,459.+v*204.,v*158.),s*X,Y)
        else:
            self.board(V(s*620.,459.,0.),452.*Y+349.*Z,unit(349.*Y-452.*Z),59.,24.,
                       'b6b9a5',6)
    def lean(self):
        # Crossrails between the two plates. Two pairs of screws
        # are visible in each length of slate-coloured fascia.
        for s in [-1.,1.]:
            z=s*223.
            self.board(V(0.,H+27.5,z),(WIDTH+2.)*X,Z,47.,55.,'c1cfac',5,2.59,GRADE)
        if self.l<2:
            for s in [-1.,1.]:
                # Standoff blocks keep rear slats behind both end cuts.
                for y in [254.,548.]:
                    self.board(V(s*576.,y,-234.),46.*Z,X,64.,64.,'c1b08f',0,1.937)
            for j,y in enumerate([254.,548.]):
                self.board(V(0.,y,-269.),1216.*X,Y,74.,24.,'988b72',j+1)
        if self.l==0:
            for j in range(5):
                z=(j-2)*126.
                self.board(V(0,H+66.5,z),1312.*X,Z,125.88,23.,'cbcbbd',j,2.14,GRADE)
        else:
            self.board(V(0,H+66.5,0.),1312.*X,Z,629.88,23.,'c1c6ad',2,.0,GRADE,blank='c')
        # Flat lock panels over the deck. Seams face uphill. A
        # turndown on the eaves keeps rain away from the end grain.
        self.board(V(0,H+80.5,0.),1336.*X,Z,640.,5.,'f4fbf4',16,.0,GRADE)
        if self.l<2:
            for s in [-1.,1.]:
                z=s*323.
                self.board(V(0,H+67.,z),1336.*X,Y,32.,6.,'f4fffd',16,.0,GRADE)
                x=s*662.
                self.board(V(x,H+64.,0.),638.*Z,Y,28.,9.,'d5d7be',16,.0,GRADE)
                for j in range(6):
                    self.fasten(V((j-2.5)*234.,height(z)+65.8,326.*s),s*Z,X,4.21)
        for x in (np.linspace(-651.,651.,6)if self.l<2 else []):
            self.board(V(x,H+89.,0.),640.*Z,Y,12.,9.,'c5c9c4',16,2.66,GRADE)
    def finish(self):
        self.floor()
        for s in [-1.,1.]:self.jamb(s)
        self.lean()
        return self.m
def rack(l=0):return Stand(l).finish()
def make(add):
    add('rick-stand','Zinc-roofed wood rack','Furniture',
        'rack shelter lean-to timber wood log stack woodpile firewood garden covered outdoor roof dry storage',
        'A small freestanding wood store. Front towards +Z. The ends of the logs face the visitor. Clear span 1.088 m. The slats are 101 mm above the ground pivot.',
        rack,(35.,17.),summary='Folded zinc drips clear of the back boards. Braces, a slatted floor and a pair of open sides let the wood season.',
        states=[('room','Courtyard','A single deck and square corners.',lambda:rack(1)),
              ('distant','Distant','Open rack with a unified floor and folded cover.',lambda:rack(2))])
