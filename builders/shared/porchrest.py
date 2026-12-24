"""Placement of the existing loose pillow on the folded linen.
pillowboard fits two planes to the placed support triangles. The
rounded transforms avoid running a fit at every recipe build."""
from baylinen import loose
from steamer import LEVEL,part
from functools import lru_cache
from support import geometry
import numpy as np
ROLL=[
    ((-.4221704,.4178626,-.014),(.317236046,.631488054,.320621234,-.630702904)),
    ((-.4261897,.4083789,-.014),(-.315420712,-.613008751,-.322012396,.648874458)),
    ((-.4244714,.4091152,-.014),(-.3158142,-.597196616,-.320354899,.664071029))]
def deck(l):
    pos,q=ROLL[l]
    return loose(l)+[dict(part('quilted-rest',*pos,state=LEVEL[l],scale=.884),rotation=list(q))]
@lru_cache
def chair(l):
    return np.concatenate([geometry(p)for p in deck(l)])
