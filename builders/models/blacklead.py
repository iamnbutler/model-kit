"""Hexagonal pencils. A ridge of lacquer stands proud of a carved cone.
The tip and centre of the grip are registered on the same axis as brushes.
"""
from mesh import *
from build import part
from metalpress import pressing
import random
GIRTH=.00392
APOTHEM=GIRTH*cos(pi/6)
NOSE=.0368
def lead(style='cedar',far=False):
    r=GIRTH
    end=-.124 if style!='stub' else -.048
    paint,shade,bright=['b17b43','7f522d','d0a463'] if style=='cedar' else ['414653','292938','555263']
    band='dba857'
    cap='3c302e' if style=='cedar' else '763235'
    core='383438'
    m=Mesh(rough=.52)
    at=Y*APOTHEM
    if far:
        pressing(m,[(0,end*1000,cap),(3.92,end*1000,paint),(3.92,22.,paint),(3.91,22.1,'dba86c'),(1.02,31.2,'7b583d'),(0,36.8,'322b29')],6,
             axis=X,at=at,ref=-Y,phase=pi/6)
        return m
    # Six flat faces. The knife has pared each side back by a different
    # amount. Narrow stripes around the heel are painted, not brass ferrules.
    n=circle(6,pi/6)@basis(X,-Y)[:,:2].T
    q=random.Random(214 if style=='cedar' else 53)
    def ring(x,r=r):return at+n*r+X*np.broadcast_to(np.asarray(x),(6,))[:,None]
    def join(a,b,ca,cb):
        for i in range(6):
            j=(i+1)%6
            m.face([a[i],a[j],b[j],b[i]],[ca,ca,cb,cb],n[i]+n[j])
    back=ring(end,r*.868)
    m.face(back,cap,-X)
    last=back
    for x,c0,c1 in [(.00054,cap,cap),(.009,cap,cap),(.00966,band,band),(.01048,paint,paint),(.01176,band,band),(.018,shade,paint)]:
        u=ring(end+x)
        join(last,u,c0,c1)
        last=u
    sharp=ring([q.uniform(.0184,.0228) for _ in n])
    for j in range(6):
        a=sharp[j-1];b=sharp[j]
        m.face([last[j-1],last[j],b,mix(a,b,.5),a],[paint,paint,bright,bright,bright],n[j-1]+n[j])
    # A slanting bevel reveals the end grain. The blade leaves a small
    # difference in tone between faces even in diffuse light.
    t=ring([q.uniform(.0304,.0317) for _ in n],.001035)
    point=at+X*NOSE
    for j in range(6):
        a=sharp[j-1];b=sharp[j]
        u=t[j-1];v=t[j]
        c=mix(u,v,.5)
        c=c+unit((c-at)*V(0,1,1))*.000103
        side=n[j-1]+n[j]
        # The joint at the lacquer is straight. The split through the
        # wood shows a second draw of the knife.
        mid=mix(a,b,.5)
        skin=tint('e8c089',q.uniform(.887,1.014))
        for row,f in [([a,mid,c,u],1),([mid,b,v,c],.94)]:
            m.face(row,[tint(skin,f),tint(skin,f),'eec58e','f2d296'],side)
        m.face([u,c,point],['48474b',core,'211e23'],side)
        m.face([c,v,point],[core,'4e4743','251f26'],side)
    return m

def make(add):
    add('blacklead','Knife-sharpened drawing pencil','Stationery','lead graphite pencil drawing sketch point artist art cedar pencil wood sharpened',
        'A warm cedar pencil with a dark dipped end and two fine bands. Hexagonal, 160.8 mm long. The graphite point is 36.8 mm from the grip along +X. Grip centre 3.395 mm above the origin.',
        lead,(-21,26),base=('cedar','Cedar'),states=[
            ('slate','Slate grey','Graphite-grey lacquer and a deep red end.',lambda:lead('slate')),
            ('stub','Well used','The short grey pencil retains the same point and grip.',lambda:lead('stub')),
            ('distant','Distant','A clean silhouette for desks in the background.',lambda:lead(far=True))])
