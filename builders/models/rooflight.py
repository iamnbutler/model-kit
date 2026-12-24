"""One garden light between the transverse ribs. The swept curb sits
directly on the straight brick or stone bearing. Each opening is a
separate flat pane cut short of the dividing sash bars. Every size
registers to the same two edges of each flange.
"""
from lanternarc import *
NAME='lb-glass-vault-bay'
LENGTH=2.*R*sin(STEP*.5)
REBATE=19.
HIP=28.
# The glass lands between the small lips on both transverse ribs.
OUT=38.94
IN=43.06
HALFBAR=13.12
def amount(i):
    if i in (0,SECTIONS):return 49.
    if i==SECTIONS//2:return HIP
    return REBATE
def lead(i,l):
    u=amount(i)
    # Form a true mitre on the crown. The radial edge of the
    # longitudinal member serves as the jamb of its two lights.
    def p(x,d):
        if x>.0:return chord(i,x,d)
        if x<.0:return chord(i-1,LENGTH+x,d)
        return arc(i,d)
    if not i or i==SECTIONS:
        s=-1. if not i else 1.
        def pt(x,y):return V(x*s,y)
        # Both eaves run to grade on the wall plate. The raised
        # moulding on the inside returns to the jamb of the light.
        a=[(spring(s,DEPTH),DEEP),(spring(s,.0),IRON),
           (arc(i,.0),GREY),(p(-s*u,.0),COPPER),(p(-s*u,99.),IRON),
           (arc(i,DEPTH),GRAPHITE)]
        if l<2:
            c=[(pt(4413.,118.),ALGAE),(pt(4385.,105.),GOLD),
              (pt(4385.,89.),BAND),(pt(4409.,79.),GRAPHITE)]
            a+=c
        if l==0:a+=[(pt(4407.,46.),LEAD),(pt(4396.,38.),GREY),(pt(4395.,19.),ALGAE)]
        return a
    heel=117. if i==SECTIONS//2 else 92.
    top=.0 if i==SECTIONS//2 else 5.71
    limb=[(top,u if l else u-3.,LIGHT)]
    if not l:limb.append((top+3.,u,COPPER))
    if l==0:limb.extend([(16.,u,LEAD),(21.,u-2.1,IRON),(29.,u-2.1,DEEP),
              (31.,u,COPPER),(49.,u,PEARL)])
    if l<2:limb.extend([(53.,u,IRON),(57.,u*.636,GRAPHITE),(heel-17.,u*.636,IRON),(heel-12.,u,LEAD)])
    limb.append((heel,u,GREY))
    a=[(p(.0,top),GREY if i%3 else ALGAE)]
    a+=[(p(w,t),c)for t,w,c in limb]
    a.append((p(.0,heel),BAND if i==SECTIONS//2 else COPPER))
    a+=[(p(-w,t),c)for t,w,c in reversed(limb)]
    return a
def run(m,line):
    q=Polygon([p for p,c in line])
    assert q.is_valid
    if not q.exterior.is_ccw:line=line[::-1]
    for sign in [-1.,1.]:
        face(m,q,sign*RUN,MOSS,sign)
    for i,((a,c),(b,d))in enumerate(zip(line,line[1:]+line[:1])):
        dx,dy=b-a
        direction=unit(V(dy,-dx,.0))
        p=[point(a,-RUN),point(b,-RUN),point(b,RUN),point(a,RUN)]
        m.face(p,[c,d,d,c],direction)
def strip(i,a,b):
    # Leave a sixty-fourth of a millimetre at either cut. This
    # keeps adjacent floats distinct even at the widest bearing.
    left=amount(i)+.015625
    end=LENGTH-amount(i+1)-.015625
    return Polygon([chord(i,left,a),chord(i,end,a),chord(i,end,b),chord(i,left,b)])
def bars(m,l):
    for i in range(SECTIONS+1):run(m,lead(i,l))
    if l!=2:
        for i in range(SECTIONS):
            course(m,strip(i,21.,68.),-HALFBAR,HALFBAR,IRON,ALGAE,LEAD)
def panes(m,l):
    if l==2:
        # An opaque, pale street version. Keep one continuous facet
        # between the two iron bars. Only used above a skyline.
        glass=['8daea6','9bb2ab','96aba8','94aead']
        for i in range(SECTIONS):
            s=strip(i,OUT,IN)
            col=glass[(i*7+1)%4]
            course(m,s,-RUN,RUN,col)
    else:
        crystal(m,.943,.126)
        for i in range(SECTIONS):
            for j,(a,b)in enumerate([(-RUN,-HALFBAR-.014),(HALFBAR+.014,RUN)]):
                shade=['fffdf7','fbffff','f0fcfc','fcfffb']
                course(m,strip(i,OUT,IN),a,b,shade[(i+j*(i+1))%4])
def build(l=0):
    m=shell(l!=2)
    bars(m,l)
    panes(m,l)
    return m
def make(add):
    add('glass-vault-bay','Glass vault bay','Architecture',
       'purlin glass vault glazed iron roof sky daylight hall garden light greenhouse atrium winter bay barrel',
       'Place halfway between two gallery ribs, at the same height. The 1.352 m span along Z fits the 1.464 m repeat. Mix with transverse ribs and end lights.',
       build,(-19.,23.),summary='Two rows of lights, a glazed ridge and a moulded curb. All thirty-two panes share one glass material.',
       base=('near','Close'),states=[('room','Room','Keep all the lights and the centre glazing bar.',lambda:build(1)),
       ('distant','Distance','Pale opaque facets for views above a roofline.',lambda:build(2))])
