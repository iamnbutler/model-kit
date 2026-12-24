"""A matched pair of rounds, real sizes. Pocket end of the ferrule at
grip + 3 mm. The labelled grip in the local frame is immediately above
the origin. Keep the near and shelf versions on the same bearing points.
"""
from finish import *
from metalpress import pressing
from build import part
import random

@lru_cache
def sable_skin():
    w,h=64,512
    q=random.Random(96)
    p=Paint(w,h,ss=4,bg='ffffff')
    # Light on the varnish and the nickel comes from the engine. The
    # following are marks in the finish, not axial reflections.
    p.grad((0,14,w,282),'f3dfce','fff7ed')
    for i in range(133):
        x=q.uniform(0,w)
        y=q.uniform(13,275)
        length=q.uniform(7,85)
        color=q.choice(['d1a996','e8ccaf','ffe9cb','f7e6d7','e6bfae','f7ccad','f8e6d2'])
        p.line([(x,y),(x+q.uniform(-.46,.46),min(277,y+length))],color,q.uniform(.23,1.1))
    for i in range(49):
        x,y=q.uniform(0,64),q.uniform(85,242)
        p.line([(x,y),(x-.5,y+q.uniform(.76,2.8))],q.choice(['b78377','e6cbbc','fff8cc']),.58)
    # Two burnt registrations and a ring of brass dust beneath the shellac.
    for y,color,width in [(44,'75433b',4),(51,'a37162',1.66),(218,'7b483e',2.6),(224,'704037',1.47),(227,'fdc684',2.22)]:
        p.line([(0,y),(w,y)],color,width)
    p.fill((0,286,w,385),'fcf8ea')
    for i in range(49):
        y=q.uniform(290,381)
        x=q.uniform(-10,61)
        p.line([(x,y),(x+q.uniform(4,29),y+q.uniform(-1,.2))],q.choice(['d5c9bb','e3dacc','f9f7f3','f7e7dd']),.52)
    for y in [305,329,365,369]:
        p.line([(0,y),(w,y)],'837061',1.12)
    p.fill((0,389,w,h),'f5e6de')
    for i in range(96):
        x=q.uniform(0,w); y=q.uniform(388,419)
        p.line([(x,y),(x+.35,449),(x+q.uniform(-3.4,1.7),q.uniform(447,515))],
               q.choice(['ad8c77','c3b0a3','e8d5cb','bd9c8b','fdf8ee','ffddc1']),q.uniform(.42,1.14))
    a=np.ones((h//2,4))*.354
    b=np.zeros_like(a)
    b[142:193]=.844
    a[142:193]=.261
    for i in [152,164,182,184]:a[i]=.44
    a[194:]=.573
    return p,matte(a,metal=b)

# Radius, distance behind or ahead of the pinch, sRGB, vertical coordinate.
# Two unbroken rests keep even the softer hair clear of the bench.
def spec(mop=False):
    if mop:
        return (4.85,-151.,32,59.,'ad693d','8c492d','5c3021','ead1a2','c29c66')
    return (3.48,-135.,24,43.,'78442d','603123','40231f','e6d5bd','b68a62')
def grip(mop=False):return Y*spec(mop)[0]*.001
def tip(mop=False):return grip(mop)+X*spec(mop)[3]*.001
def sable(mop=False,wet=False,far=False,table=False):
    r,a,b,c,red,mid,brown,bright,brass=spec(mop)
    if far:
        m=Mesh(rough=.47)
        pressing(m,[(0,a,brown),(.58*r,a+.67,mid),(r,-37,red),(r,3,mid),(r*.98,3.1,brass),
                    (r*.68,b,bright),(.69*r,b+.2,'352420'),(0,c,'14213e')],6,
                 at=grip(mop),axis=X,ref=-Y,crease=.72)
        return m
    paint,orm=sable_skin()
    m=Surface(paint=paint,orm=orm,repeat=False)
    L=c-b
    hair=['704329','30221e','211619'] if not wet else ['283e71','192957','132046']
    # Extend the nickel a little beyond a shallow seat in the wood. The
    # heel is rounded so the hand can run up the whole length of the handle.
    profile=[
        (0,a,brown,18.),(.435*r,a+.35,mid,19),(.58*r,a+1.34,red,23),
        (.62*r,a+5,red,30),(.942*r,-66.1,mid,143),
        (r,-37,red,199),(r,-12.5,red,235),(.968*r,2.8,brown,272),
        (.985*r,2.8,'8d643b',293),(r,3,bright,296),(r,5.31,bright,303),
        (.951*r,5.58,brass,306),(.951*r,6.64,brass,309),
        (r,6.92,bright,312),(.962*r,10.13,bright,320),(.934*r,10.25,brass,323),
        (.928*r,11.24,brass,327),(.947*r,11.41,bright,330),
        (.699*r,b-.71,bright,369),(.701*r,b-.183,bright,375),(.669*r,b,brass,379),
        (.61*r,b,'5e4535',382),(.584*r,b-.16,'37271d',397),
        (.618*r,b+.41,'472f22',401),(.697*r,b+L*.277,hair[0],426),
        (.587*r,b+L*.512,hair[1],454),(.304*r,b+L*.738,hair[2],476),
        (.074*r,c-.94,hair[1],497),(0,c,hair[2],504)]
    # Keep the wear bands in the middle tier. The texture stays identical
    # so all three materials can share it between the two sizes and loads.
    if table:profile=[profile[i] for i in [0,2,5,6,7,9,12,13,19,21,23,24,26,28]]
    pressing(m,profile,6 if table else (12 if mop else 10),at=grip(mop),axis=X,ref=-Y,u=(.3,63.7),crease=.55)
    return m

def make(add):
    for mop in (False,True):
        radius,a,b,c,*_=spec(mop)
        name='Round sable wash brush' if mop else 'Sable miniature brush'
        slug='sable-mop' if mop else 'sable-point'
        add(slug,name,'Tools','brush round paintbrush watercolor sable wash metal wood painting watercolour pottery pigment art fine',
            ('A full belly tapering to a long point. ' if mop else 'A narrow point for fine strokes. ')+
            f'Ground below the grip is zero. Grip at Y {radius:g} mm, tip {c:g} mm along +X and tail {-a:g} mm along −X. {c-a:g} mm overall.',
            lambda m=mop:sable(m),(-24,28),base=('clean','Clean'),
            states=[('loaded','Cobalt','Bristles charged with indigo blue.',lambda m=mop:sable(m,True)),
                    ('table','Table','Single crimp and six-sided wood. Keeps the finish and resting height.',lambda m=mop:sable(m,table=True)),
                    ('distant','Distant','Six-sided, flat colours with smoothed normals. Same grip and length.',lambda m=mop:sable(m,False,True))],
            summary='A continuous shell, one opaque draw. Eight-bit colours and a shared 64 × 512 strip. A small metal and roughness map separates varnish, crimped ferrule and hair.')
