"""A dark ink bottle and the ground stopper. The glass changes
from a square-cut body to a round neck under the brass collar.
Give the small bubble of ink in the throat its own meniscus.
"""
from inkgrain import *
NAME='lb-cut-ink'
TOP='lb-ground-stopper'
LIP=64.3
SOCKET=10.41
SEAT=LIP-SOCKET+.007
DEPTH=49.15
def low(l):
    if l==2:
        yield from [(0.,31.,.967,GUN,.714,None),
          (35.,31.,.967,INK,1.08,None),(46.,17.22,.0,INK,1.318,None),
          (LIP,17.22,.0,RIM,1.,None),(LIP,12.,.0,BRIGHT,1.,None),
          (DEPTH,12.,.0,INK,.712,None)]
        return
    yield (0.,28.13,.947,INK,.791,None)
    yield (2.117,31.81,.947,INK,1.461,None)
    if not l:
        yield (5.713,31.81,.947,INK,1.371,None)
        yield (7.342,31.13,.947,INK,1.174,None)
        yield (8.224,31.13,.947,RIM,.912,None)
        yield (10.28,31.664,.947,INK,.871,None)
    yield (32.45,32.26,.947,INK,.977,None)
    if not l:
        yield (36.5,31.982,.943,INK,1.211,None)
        yield (38.37,30.071,.911,INK,1.031,None)
        yield (39.23,28.941,.897,RIM,.884,None)
    yield (41.51,25.75,.658,INK,1.258,None)
    if not l:yield (44.146,17.16,.0,INK,1.451,None)
    yield (45.93,15.24,.0,INK,.929,None)
    yield (49.73,15.24,.0,INK,.751,'neck')
    if not l:yield (50.349,18.276,.0,RIM,.851,None)
    yield (52.49,18.291,.0,RIM,1.,None)
    if not l:
        yield (53.617,16.674,.0,BRIGHT,.997,None)
        yield (58.919,16.674,.0,RIM,.898,'gold')
        yield (60.482,18.571,.0,RIM,1.178,None)
    yield (62.621,18.571,.0,RIM,.981,None)
    yield (LIP,17.34,.0,BRIGHT,.963,None)
    yield (LIP,12.823,.0,RIM,.827,None)
    yield (63.712,12.,.0,INK,.853,None)
    yield (DEPTH+.23,12.,.0,INK,.599,None)
    if not l:yield (DEPTH+.027,11.19,.0,POOL,.822,None)
    yield (DEPTH,10.,.0,POOL,1.,None)
def high(l):
    yield (0.,9.661,.0,INK,.895,None)
    yield (SOCKET,10.14,.0,INK,1.331,None)
    yield (SOCKET,17.34,.0,GUN,.887,None)
    if not l:
        yield (SOCKET+1.164,18.779,.0,RIM,1.,None)
        yield (SOCKET+2.146,18.779,.0,BRIGHT,.983,None)
    yield (SOCKET+4.832,16.347,.0,RIM,.847,None)
    if l<2:
        yield (16.741,9.39,.0,BRIGHT,1.,None)
        yield (22.17,8.68,.0,INK,1.215,None)
    if l==0:yield (23.43,9.735,.0,RIM,1.048,None)
    yield (28.115,16.148,.547,INK,1.373,None)
    if not l:
        yield (31.88,17.19,.514,INK,1.431,None)
        yield (33.295,17.26,.514,RIM,.974,None)
    yield (36.114,17.2,.514,INK,1.272,None)
    if l<2:yield (42.734,10.74,.646,INK,1.137,None)
    yield (44.267,8.764,.347,RIM,1.,None)
def build(l=0):
    m=chart(l)
    bottle(m,l,[16,12,8][l],low(l),down=INK,up=POOL)
    return m
def stopper(l=0):
    m=chart(l)
    bottle(m,l,[16,12,8][l],high(l),down=INK,up=BRIGHT)
    return m
def make(add):
    add3(add,NAME,'Cut ink bottle','Stationery','ink black blue glass pen stationery desk writing inkstand open well square brass',
       'A full, open bottle with a brass collar. Pivot at bottom centre. The mouth is 64.3 mm above the base. Seat the matching ground stopper by its lower face at 53.897 mm.',
       'A square-cut body and a round neck, with the surface of blue-black ink inside.',build,(29.,28.))
    add3(add,TOP,'Ground ink stopper','Stationery','ink black glass pen stationery bottle cap plug finial brass writing',
       'A faceted glass knob with an inset of brass. Pivot at the small end of the plug. The wide shoulder is 10.41 mm above the pivot.',
       'For the cut ink bottle. Leave upright on a desk or set the plug into the mouth of the bottle.',stopper,(-21.,13.))
