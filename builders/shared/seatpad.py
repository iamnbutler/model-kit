"""Seats the pillow against both the fitted throw and the incline. All
poses from the same hinge anchor via against.fitting and against.balanced.
"""
from daylinen import linenparts
from build import part
STATES=[None,'room','distant']
ROT=[0.309006307,0.640335411,0.328607695,-0.621693370]
AT=[(-.4706608,.5420324,-.014),(-.4810437,.5551083,-.014),(-.46348,.5551171,-.014)]
def cushion(level=0):
    p=part('quilted-rest',*AT[level],state=STATES[level])
    p['rotation']=ROT
    return p
def ready(level=0):
    return linenparts(level)+[cushion(level)]
