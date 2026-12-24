"""A long, fruitless shoot. Angular nodes and two narrow side canes.
The leaf colour and stippled veins are made with the same two-blade
paint box as the other green grapes, so shoots can share a material."""
from viticulture import Growth,leaves,wire,sprue,hook,wall_tile,Breeze
from mesh import unit, Y, Z, X, V, rgb, mix
import random, numpy as np

def redtip(x):
    # An olive runner, with the newest leaves still edged in copper.
    return np.maximum(.0,(x-.783)/.217)**1.4
def leaflet(m,rng,stem,d,side,scale,col,n):
    across=side*unit(np.cross(Z,d))
    peg=unit(across*rng.uniform(.71,1.12)+Z*rng.uniform(-.12,.58)+Y*rng.uniform(.05,.68))
    base=stem+scale*peg*rng.uniform(.266,.481)
    tilt=unit(across*rng.uniform(.38,1.373)+.421*d-Y*rng.uniform(.081,.789)+Z*rng.uniform(-.423,.324))
    outward=unit(Z+Y*rng.uniform(-.24,.661)+X*rng.uniform(-.696,.91))
    sprue(m,stem,base,.00136,'948344')
    leaves(m,base,tilt,outward,scale,scale*rng.uniform(.837,1.049),col,n,
        rng.uniform(.115,.298),rng.uniform(-.132,.221),rng.uniform(-.227,.216),side<0)
def run(m,k,route,radius,width,side=1,skip=(),curls=(),beam=False):
    rng=random.Random(k)
    line=np.array(route,dtype=float)*.001
    length=len(line)-1
    rad=np.linspace(radius,.00081,len(line))
    wire(m,line,rad,'7a4d2a'if beam else '896030',beam)
    for j in range(1,len(line)):
        s=side if j%2 else -side
        f=j/length
        down=unit(line[j]-line[j-1])
        if j in curls and m.lod<2:
            u=unit(np.cross(Z,down)*(-s)+.342*Z+.216*Y)
            hook(m,line[j],u,down,1.264,.02251 if j%2 else .01977,'ae8c5c')
        if j in skip:continue
        shade=rng.choice(['889b55','97ac6b','a2b45c','8aa753','b0b45f','94ab72','a1ae79'])
        col=mix(rgb(shade),rgb('e1a964'),.034+.591*redtip(f))
        size=width*(1.-.356*f**4)*rng.uniform(.85,1.169)
        leaflet(m,rng,line[j],down,s,size,col,k*26+j)
    return line*1000
def trailing(lod=0):
    m=Growth(lod)
    leader=run(m,119,[
        (0,0,0),(-16,-65,11),(-25,-114,29),(-19,-205,52),(8,-292,93),
        (21,-393,95),(11,-443,104),(-11,-525,124),(-19,-574,141),(-5,-659,157),(13,-742,159),
        (-9,-802,178),(-19,-889,184),(-14,-951,179),(-38,-1036,181),(-41,-1103,186),
        (-29,-1176,192),(-39,-1261,203),(-33,-1310,224),(-18,-1385,226)],
        .00439,.076,skip=(1,4,8,13),curls=(3,18),beam=True)
    left=run(m,73,leader[5]+[(0,0,0),(-42,-35,34),(-89,-74,41),(-137,-148,51),(-170,-211,78),
        (-157,-254,96),(-170,-338,96),(-158,-405,93),(-146,-453,101),(-157,-519,126),
        (-182,-579,126),(-167,-632,124),(-159,-719,137),(-145,-791,154),(-152,-854,166),(-183,-901,161)],
        .00275,.071,-1,skip=(1,7),curls=(9,))
    right=run(m,311,leader[6]+[(0,0,0),(59,-24,12),(109,-91,34),(104,-151,53),(132,-217,49),
        (152,-284,88),(141,-352,96),(148,-422,88),(121,-487,108),(107,-548,122),(121,-599,118),
        (135,-671,142),(119,-735,136)],
        .00257,.085,1,skip=(3,),curls=(6,))
    run(m,872,left[8]+[(0,0,0),(-37,-29,21),(-93,-83,18),(-95,-159,12),(-114,-197,28),
        (-111,-284,31),(-130,-354,41),(-126,-408,42)],.00217,.064,-1)
    run(m,207,leader[12]+[(0,0,0),(37,-29,19),(72,-96,51),(82,-166,87),
        (62,-252,92),(74,-311,91),(73,-377,94)],.00218,.058,-1,skip=(1,))
    return m
def make(add):
    add('trailing-grapevine','Grapevine, trailing shoot','Nature',
        'leaf foliage plant climbing hanging vine trailing grape leaf garden arbour shade window tendril creeper summer',
        'Long fruitless shoot with a bowed stem, two forks, late copper tips and coiled tendrils. The pivot is the top node, with the leaves facing +Z and the tips hanging towards −Y.',trailing,
        (9.,2.),base=('close','Close'),states=[
           ('breeze','Summer air','A little wind catches individual leaves. The branch remains fixed at its support.',lambda:Breeze(trailing())),
           ('room','Room','Folded blades and fewer facets on the twigs.',lambda:trailing(1)),
           ('rustle','Moving shade','The room model in a breeze, with the same timing and anchor.',lambda:Breeze(trailing(1))),
           ('light','Garden','Two triangles per leaf, slender stems and the same leaf colours.',lambda:trailing(2)),
           ('distant','Distant','Fitted cutout with normal relief along the centre cane. For a distant view from the front.',lambda:wall_tile(trailing(),ppu=189,cuts=12,extra=.063))],
        summary='A single cutout material. Pin the first node to a rail or cane and mix with larger grape leaves. Use the distant state within 20 degrees of the front.')
