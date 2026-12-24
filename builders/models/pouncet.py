"""Tools for transferring a line. A steel pin and a small muslin bag.
The pin rests on its head and shoulder. The end is just off the table.
"""
from mesh import *
from finish import Surface,Pixels,matte
from metalpress import pressing
from pavers import cloud,ramp
from floors import quantise
from wove import pulp
from build import part
import random

END=37.24
def stem(inhand=False,far=False):
    if far:
        m=Mesh(rough=.286,metal=.4)
    else:
        spec=np.zeros((32,4))
        spec[16:]=.817
        m=Surface(rough=.227,paint=Paint(8,32),orm=matte(.19+spec*.062,metal=spec),repeat=False)
    # A tiny collar retains the head on the shank. Last two rows of the
    # metal taper are the two ends of its long ground point.
    w,a,b,c='f5e4c8','eadaaf','bea685','9f8762'
    profile=[(0,-39.13,b,4),(.874,-38.92,a,6),(1.62,-38.26,a,7),(1.91,-37.68,w,8),
             (2.001,-END,w,9),(1.914,-36.55,w,9),(1.41,-35.917,a,9),
             (1.04,-35.62,b,10),(.604,-35.39,c,12),(.606,-35.18,'c79c4e',22),
             (.451,-35.1,'e3bb73',22),(.329,-35.1,'836543',23),
             (.329,-34.741,'b8b7ae',23),(.329,-4.47,'c5c9c9',24),(.215,-2.63,'c4c7c8',24),
             (0,0,'ecece7',24)]
    if far:profile=[profile[i] for i in [0,4,8,11,13,15]]
    n=6 if far else 10
    pressing(m,profile,n,axis=X,ref=-Y,u=(2,6),crease=.432)
    if not inhand:
        # Solve the line through the lowest pearl and the start of the taper.
        slope=math.atan2(.329-2.001,END-4.47)
        R=rot(math.degrees(slope),Z)
        at=-R@V(-END*.001,-.002001,0)
        for p,_,_,ns,h,_ in m.faces:
            p[:]=at+p@R.T
            ns[:]=ns@R.T
            h[:]=h@R.T
    return m
@lru_cache
def muslin(dusted=True):
    n=256
    y,x=np.mgrid[:n,:n]+.5
    a=tau*76*x/n
    b=tau*71*y/n
    weave=.034*(np.sin(a)+np.cos(b))+.078*np.sin(a*.5)*np.sin(b*.5)
    speck=pulp(n,n,583)
    irregular=cloud(n,499,[(.24,.6),(.37,3.13),(.46,7.6),(.414,24)])
    c=rgb('efe6cf')*(1+weave[:,:,None]+1.91*speck[:,:,None]+.016*irregular[:,:,None])
    if dusted:
        # Ground charcoal works out of the cloth at the lowest point.
        fade=(1-ramp(y+14*irregular+172*speck,41,131))
        charcoal=rgb('332e29')*(1+.041*irregular[:,:,None])
        patch=fade*(.876+.057*irregular)+.12*ramp(irregular-.051,1.0,1.8)
        c+=(charcoal-c)*np.clip(patch,0,1)[:,:,None]
    c[:12,:12]=rgb('ffffff')
    return Pixels(quantise(c))
def cord(m,far):
    # Carried tight against the neck. Each of the two turns is tucked
    # beneath the crossover, with a pair of cut ends.
    if far:
        return
    def pos(t,k):return .001*V(6.95*sin(t),28.81+k*1.08+.538*sin(t+.41),6.95*cos(t))
    for i in range(2):m.pipe([pos(tau*j/16,i) for j in range(16)],.000764,['8e3b28','bc6b46'][i],5,ref=Y,closed=True,caps=False)
    p=lambda *t:[np.array(v)*.001 for v in t]
    m.pipe(p((-2.4,28.8,6.23),(-1.3,30.11,7.8),(.12,30.26,8.16),(2.12,28.38,8.4),(4.8,25.5,10.7),(7.,23.1,14.46),
             (11.8,18.4,17.77),(13.91,15.86,18.31)),.000721,'985337',5)
    m.pipe(p((2.32,30.14,6.26),(.61,29.35,7.86),(-.481,28.6,8.46),(-2.012,26.94,9.54),(-4.1,24.21,12.98),
             (-6.7,23.09,13.8),(-8.27,20.82,16.29)),.000727,'a85939',5)
    m.pipe(p((1.48,28.62,6.97),(2.46,30.74,7.8),(1.4,31.43,8.67),(-.426,30.91,9.3),(-2.65,29.13,8.2),
             (-1.8,28.31,6.91)),.000853,'bc6440',5)
def bag(dusted=True,far=False):
    m=Mesh(paint=None if far else muslin(dusted),rough=.854,ao=.0086 if not far else .006)
    # Ring radius, height, depth of gathers, sheet y, cloth shade.
    rows=[(0,0,0,18,'e2dfd9'),(11.71,0,.22,33,'fcf9f3'),
          (15.85,1.48,.67,49,'ffffff'),(19.46,6.21,.97,66,'f4eee4'),
          (20.23,11.68,1.46,76,'faf8f4'),(18.43,17.71,2.01,94,'fffcf7'),
          (14.24,22.31,2.15,112,'ece9e2'),(9.94,25.48,1.48,127,'f6eee7'),
          (7.22,27.32,.87,140,'dccfc0'),(6.53,28.72,.38,144,'c7b8a5'),
          (6.67,30.51,.36,151,'d8c9b5'),(8.63,32.34,1.192,167,'faeee5'),
          (12.16,35.28,2.13,190,'f1e8dd'),(14.4,40.13,2.98,213,'fdfaf3'),
          (14.84,43.57,3.38,231,'fffefb'),(13.97,43.51,3.28,231,'e9deca'),
          (10.48,35.74,2.13,190,'dbd2c2'),(5.76,31.16,.31,173,'a2927d'),(0,31.12,0,173,'5a4632')]
    if far:
        rows=[rows[i] for i in [0,1,3,4,6]]+[
            (7.2,27.75,.35,144,'ddcbbb'),(7.53,27.76,.35,144,'99412b'),
            (7.69,30.88,.35,144,'a55836'),(7.61,31,.35,145,'ddcbbb'),
            (14.84,43.57,2.12,231,'fffbef'),(7.13,35.74,.85,190,'baa286'),
            (0,32.12,0,173,'927758')]
    n=10 if far else 28
    last=None
    for j,(r,y,g,u,col) in enumerate(rows):
        t=np.arange(n)*tau/n
        q=np.sin((3 if far else 7)*t+.62+.81*y/43.57)+.41*np.sin(4*t+.124)+.24*np.sin(2*t+.34)
        high=ramp(np.asarray(y),31.,42.)
        q+=high*.23*np.sin(t*5+y*.37)
        fold=np.sin(3*t+.423)-.81*np.cos(2*t-.61)
        R=r+g*q
        H=y+high*3.51*fold+min(y,2)*g*.088*np.cos(t+.11)
        drift=(y/45.)**2
        pos=.001*(np.sin(t)[:,None]*R[:,None]*X+np.cos(t)[:,None]*R[:,None]*Z+
                  H[:,None]*Y+(-2.3*X+Z)*drift)
        if not r:pos[:]=.001*(y*Y+(-2.3*X+Z)*drift)
        if far:
            c=blend('534a47','dfceb3',ramp(np.array(y),0,16)) if dusted and y<23 else rgb(col)
        else:c=rgb(col)
        shade=1-np.clip(-q,0,1.3)*g*.049
        colors=shade[:,None]*c if r else np.tile(c,(n,1))
        if last is not None:
            was,lo,ts=last
            for i in range(n):
                k=(i+1)%n
                pts=[was[i],was[k],pos[k],pos[i]]
                tone=[lo[i],lo[k],colors[k],colors[i]]
                tex=uvbox(256*i/n,u,256/n,ts-u)
                if j==1 or r==0:
                    idx=1 if j==1 else 2
                    for q in [pts,tone,tex]:q.pop(idx)
                group=1 if j==1 else 2 if y<=43.57 and r!=13.97 and j<len(rows)-(2 if far else 4) else 3
                m.face(pts,tone,uv=tex,smooth=group)
        last=pos,colors,u
    cord(m,far)
    return m

def make(add):
    add('pearl-pin','Pearl-headed pin','Tools','pin needle steel pearl sewing dress transfer pricking pattern making pinning haberdashery',
        'A long steel dress pin lying loose on a table. Pearl head above the origin. The point lies along +X.',
        stem,(-19,31),base=('loose','Lying down'),states=[
          ('point','At the point','Point at the origin. The shaft runs back along −X. Centre of the pearl at −37.24 mm.',lambda:stem(True)),
          ('distant','Distant','A simple light head on a six-sided shank. Same resting pose.',lambda:stem(False,True))],
        summary='One closed surface. Surface roughness and metallic maps separate the head from the steel shank.')
    add('pounce-bag','Muslin pounce bag','Tools','transfer pounce charcoal sketch dust pattern pottery chalk sewing cloth bag cord muslin',
        'A small bundle of powdered charcoal in muslin. Tied twice with russet cord. Centre of the bottom at zero.',
        bag,(26,26),base=('charcoal','Charcoal'),states=[
          ('clean','Clean','Fine pale cloth without charcoal staining.',lambda:bag(False)),
          ('distant','Distant','Ten sides and a dark foot. The tie becomes a single band.',lambda:bag(True,True))],
        summary='The cloth and knot share a single material. A flat heel for contact with the paper.')
