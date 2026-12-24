"""A large bedroom ewer. Honeysuckle cream body and elderflower resist.
One sheet for a full turn and a lower-cost silhouette for window displays.
"""
from mesh import *
from colors import *
from kiln import turn,ear,bone,glaze,leafgold,kiln,platinum
from build import part
import random

@lru_cache(None)
def flowers():
    p=Paint(256,128,ss=4)
    p.grad((0,14,256,126),'fef7e0','dbc9ac')
    q=random.Random(46)
    for x in range(-4,289,36):
        for k in (-1,1):
            ps=[(x+k*12*t,80-30*t+5*t*t) for t in np.linspace(0,1,12)]
            p.line(ps,'8c805d',.78)
            for t in (.29,.54,.79):
                u=x+k*12*t;v=80-30*t+5*t*t
                c='6c8058' if k==1 else '8f8a68'
                p.poly([(u,v),(u+k*2,v-5),(u+k*5,v-6),(u+k*4,v-2)],c)
                p.line([(u,v),(u+k*4,v-5)],'beb486',.55)
            for t in np.arange(5)*tau/5:
                u=x+k*12+3.2*cos(t);v=55+2.7*sin(t)
                p.oval((u-1.6,v-1.6,u+1.72,v+1.64),bottle)
            p.oval((x+k*12-2,53,x+k*12+2,57),gold)
        p.line([(x,78),(x,47)],'92733c',.62)
        for i in range(11):
            px=x+q.uniform(-3,3);py=q.uniform(41,52)
            p.oval((px-1,py-1.341,px+1,py+1),'a97a41')
            p.oval((px-.69,py-1.28,px+.41,py-.06),ivory)
    for v,c,k in [(14,'e6cf94',2.6),(18,'b48137',1.12),(22,bottle,1.01),(33,brass,.76),
          (86,'c99b5a',.85),(88,bottle,1.14),(104,'c2a66b',1.51),(108,'937343',.67),(122,'c69c63',4.7)]:
        p.line([(0,v),(256,v)],c,k)
    return p

def ewer(far=False):
    m=Mesh(ao=.026,rough=.286,paint=flowers())
    if far:
        rows=[(69,0,kiln,124),(114,79,glaze,93),(109,155,glaze,65),(61,252,bone,34),
              (79,324,'f7d680',14),(64,324,'f5d488'),(46,222,'82593e')]
        turn(m,rows,8,lip=36)
        ear(m,[(62,264),(136,287),(157,240),(145,201),(102,159)],13.2,bone,4)
    else:
        rows=[(69,0,kiln),(76,14,kiln,123),(78,22,glaze,117),(95,37,bone,108),(112,76,bone,95),
              (117,119,glaze,79),(108,160,glaze,63),(83,211,bone,45),(64,237,bone,36),(60,274,bone,27),
              (69,306,glaze,20),(80,324,leafgold,14),(73,324,platinum),(60,301,'f8ecd2'),
              (52,264,'ecdec9'),(57,237,'edddc0'),(76,209,'e7d5bb'),(104,144,'d3bda2'),(101,72,'e1cfac'),(62,21,'d0b790')]
        turn(m,rows,16,lip=36)
        ear(m,[(59,264),(84,276),(107,289),(133,285),(151,269),(159,244),
               (151,215),(132,194),(113,175),(102,155)],[16,13,13,14,15,13,11,10,11,15],glaze,6)
    return m

def make(add):
    add('elder-ewer','Elderflower ewer','Kitchen','water ewer wash jug pitcher cream gold botanical botanical-print ceramic glaze floral pouring',
        'A large water jug with a pulled pouring lip. Elder sprays sit between teal and gold lines with a bare ochre heel.',ewer,(-19,12),
        states=[('distant','In the window','A short inner throat and a broad handle for repeating on a shelf.',lambda:ewer(True))])
