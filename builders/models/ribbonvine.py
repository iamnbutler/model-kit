"""The long grape shoot trained down a post in an arbour. A mature
stem with a half-hardy side shoot and a paler length of new growth.
The root is the attachment at the highest node. The leaves use the
same broad and notched atlas cells as the rest of the trained vine."""
from viticulture import Growth,wire,sprue,hook,leaves,Breeze
from mesh import *
import random
VINE='grape-runner'
PATH=[(0,0,0),(20,-47,33),(6,-136,68),(27,-227,62),(72,-298,78),
      (81,-387,71),(55,-452,54),(0,-537,81),(-13,-603,97),(4,-703,76),
      (44,-789,57),(32,-857,45),(61,-937,72),(66,-1038,86),(73,-1154,83),
      (41,-1246,57),(29,-1317,51),(8,-1402,63),(43,-1511,78),
      (72,-1569,83),(86,-1636,79),(67,-1720,51)]
def fork(m,p,k,dense,base,tip,width,skip=()):
    count=len(p)
    rng=random.Random(k)
    wire(m,p,np.linspace(base,tip,count),'845535'if dense else '8e703d',dense)
    for j in range(1,count):
        if j in skip:continue
        progress=(j-1)/(count-1)
        c=1 if (j+k)%2 else -1
        v=unit(p[j]-p[j-1])
        aim=unit(np.cross(Z,v))
        if aim[0]<0:aim*=-1
        A=aim*c
        ray=unit(A+Z*rng.uniform(.36,1.19)+Y*rng.uniform(-.24,.68))
        L=width*(1.-.39*progress**3)*rng.uniform(.84,1.16)
        start=p[j]+ray*(L*rng.uniform(.22,.58))
        drift=unit(.63*v+A*rng.uniform(.16,1.52)+V(rng.uniform(-.21,.22),-.46,rng.uniform(-.088,.44)))
        plane=unit(Z+V(rng.uniform(-.84,.91),rng.uniform(-.12,.72),.0))
        co=rgb(rng.choice(['899c68','88a256','94b26f','98b86c','739455','9eae5d']))
        co=mix(co,rgb('ffdc81'),rng.uniform(.0,.093)+.326*progress**3)
        sprue(m,p[j],start,.00157 if not m.lod else .00223,'997147')
        leaves(m,start,drift,plane,L,L*rng.uniform(.844,1.09),co,k*77+j,
               rng.uniform(.16,.324),rng.uniform(-.112,.239),rng.uniform(-.15,.18),c<0)
        if not m.lod and dense and j in (6,11,16,20):
            hook(m,p[j],unit(-A+Z*.396),v,1.248,.0287,'adb45d')
def runner(l=0):
    m=Growth(l)
    points=np.array(PATH)*.001
    fork(m,points,145,True,.00518,.00142,.098,(1,4,8,15))
    for i,k,u,w in [(3,23,[(-58,-47,18),(-73,-136,32),(-38,-241,18),(-57,-328,24)],.087),
                    (5,57,[(64,-54,6),(112,-148,27),(93,-271,30),(85,-325,26)],.113),
                    (8,33,[(-58,-41,6),(-54,-149,1),(-19,-212,16)],.082),
                    (12,12,[(46,-52,26),(38,-121,59),(47,-215,72)],.072),
                    (17,36,[(-79,-74,43),(-74,-151,63),(-86,-236,75),(-55,-312,54)],.077)]:
        fork(m,points[i]+.001*np.array([(0,0,0),*u]),k,False,.00216,.00091,w)
    return m
def make(add):
    add(VINE,'Vine down a post','Nature',
        'green summer grape runner climbing hanging ivy leaf leaves plant stem creeper arbour sway',
        'A hanging grape shoot with a woody stem, five forks and four fine coils near the tips. Fix at the top of a post and face the light along +Z.',
        runner,(22.,-2.),states=[
          ('breeze','In the wind','The larger leaves turn gently on their stalks.',lambda:Breeze(runner())),
          ('room','Across a room','A pleat down each blade, retaining the dark strokes of the shoot.',lambda:runner(1)),
          ('rustle','Rustling in the shade','The lighter folded leaves animated on the same stem.',lambda:Breeze(runner(1))),
          ('light','High on a wall','Two triangles to a leaf and a narrow ribbon for the stem.',lambda:runner(2))],
        summary='A single cutout material. The stem starts at the pivot. The two breeze states share a 6.8125 second loop with the other summer vines.')
