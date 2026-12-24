"""Individually pickable wares and their exact shelf addresses.
The three renditions share the outline of the load and the six ledges.
All offsets are from the middle of the back at floor level.
"""
from stockroom import LEVELS,depth,gauge
from unglazed import FORMS
from saltglaze import KILN
from jarful import spread,pitch
from layout import cluster
from build import part
from mesh import *
from dataclasses import dataclass
RED,PALE,BOTTLE,TUB=FORMS
ASH,FLARED,BIG,DISH=KILN
@dataclass(frozen=True)
class Parcel:
    model:object
    xyz:tuple
    yaw:float
    size:float
    count:int=1
    def spec(self,lev=0):
        if self.model=='tools':
            return list(cluster(spread(True),*self.xyz,self.yaw,self.size))
        if self.model=='board':
            return [part('rubbed-ledge',*self.xyz,self.yaw,self.size,state='distant' if lev else None)]
        state='distant' if lev or self.xyz[1]>1.69 or self.xyz[1]<.5 else 'table'
        if self.model==DISH and self.count>1:return pitch(self.yaw,*self.xyz,self.size,self.count,state)
        return [part(self.model.key,*self.xyz,self.yaw,self.size,state=state)]

def layout():
    # Unit offsets in mm make it easy to check the distances between rims.
    def item(f,x,z,size,yaw=0,n=1,up=0):
        return Parcel(f,(x*.001,round(y+up,7),z*.001),yaw,size,n)
    y=LEVELS[0]
    yield item(BIG,-688,225,.855,13)
    yield item(PALE,-382,176,1.32,-23)
    yield item(RED,-133,152,1.411,-56)
    yield item(BIG,162,192,.861,55)
    yield item(FLARED,451,174,1.082,36)
    yield item(TUB,731,154,1.451,-41)
    yield item(TUB,-416,401,1.113)
    yield item(DISH,-122,406,1.134,7,2)
    yield item(ASH,74,406,1.42,70)
    yield item(BOTTLE,349,345,.981,30)
    yield item(DISH,673,408,1.243,-19,3)
    y=LEVELS[1]
    yield item('board',-518,93,[.671,1.34,.897])
    a=.032*1.34
    yield item(TUB,-629,224,1.367,-33,up=a)
    yield item(DISH,-36,354,1.235,-15)
    yield item(DISH,-366,289,1.047,23,2,a)
    yield item(FLARED,196,244,1.311,-72)
    yield item(BOTTLE,452,184,1.452,78)
    yield item(RED,696,191,1.589,23)
    yield item(DISH,559,413,.881,5,2)
    yield item(PALE,-92,131,.971,-71)
    y=LEVELS[2]
    yield item(RED,-749,157,1.337,27)
    yield item(FLARED,-472,176,1.209,-62)
    yield item(BIG,0,194,.978,48)
    yield item(RED,301,166,1.229,60)
    yield item(PALE,557,167,1.587,-75)
    yield item(BOTTLE,771,139,.988,15)
    yield item('board',-199,310,[.544,.796,.48])
    a=.032*.796
    yield item(TUB,-319,388,1.076,59,up=a)
    yield item('tools',-147,388,1.231,-26,up=a)
    yield item(BOTTLE,-19,398,.587,21,up=a)
    yield item(PALE,137,429,1.172,33)
    yield item(ASH,338,396,1.236,-22)
    yield item(TUB,494,407,.931,18)
    yield item(FLARED,711,379,.978,-77)
    yield item(ASH,-718,418,1.281,63)
    yield item(DISH,-519,437,1.013,-16)
    yield item(DISH,-342,555,.88,78)
    yield item(DISH,363,536,.839,16,2)
    y=LEVELS[3]
    yield item(BOTTLE,-719,146,1.237,14)
    yield item(PALE,-474,148,1.322,53)
    yield item(FLARED,-209,172,1.031,-65)
    yield item(BIG,71,177,.875,74)
    yield item(PALE,346,146,1.211,-18)
    yield item(TUB,569,144,1.365,26)
    yield item(RED,774,146,1.104,-22)
    yield item(DISH,-735,363,1.256,19)
    yield item(ASH,-517,357,1.12,-11)
    yield item(RED,-338,367,.746,242)
    yield item(DISH,-161,379,1.087,-142,2)
    yield item(ASH,30,387,.988,60)
    yield item(DISH,265,371,.835,74)
    yield item(BOTTLE,419,393,.874,-15)
    yield item(DISH,589,371,1.111,-29,3)
    yield item(TUB,789,348,.968,-30)
    y=LEVELS[4]
    yield item(RED,-705,149,1.317,57)
    yield item(FLARED,-442,211,1.341,73)
    yield item(TUB,-168,171,1.28,30)
    yield item(PALE,103,149,1.344,7)
    yield item(RED,361,224,1.176,-16)
    yield item(FLARED,685,213,1.288,31)
    yield item(DISH,-701,355,.883,4,4)
    yield item(ASH,-261,359,1.534,35)
    yield item(TUB,53,352,1.135,74)
    y=LEVELS[-1]
    yield item(BIG,-649,246,1.102,47)
    yield item(FLARED,-251,218,1.364,-62)
    yield item(PALE,119,216,1.925,2)
    yield item(BOTTLE,418,276,1.712,83)
    yield item(BIG,749,229,1.06,-66)
def place(lev=0):
    rows=[part('drying-shelves',state=['near','room','distant'][lev] if lev else None)]
    if lev==2:
        rows.append(part('shelf-turnings'))
    else:
        for obj in layout():rows.extend(obj.spec(lev))
    return rows

def make(add):
    add('pottery-display', 'A potter’s shelves', 'Furniture',
        'clay workshop store display brushes glazes ochre brush bowl ceramic pottery stoneware storage jars open shelves rack low-poly',
        'An open rack of slip, fireclay and stoneware, with a ledge for sables. All the wares can be picked up. Place against a wall.',
        place(0), (19, 12),
        summary='Individual wares and tools with shared meshes. Six tier heights are set by the drying shelves.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'An open rack of slip, fireclay and stoneware, with a ledge for sables. All the wares can be picked up. Place against a wall.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', place(1)),
        ])
