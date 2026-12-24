"""Set a clock with individual, replaceable hands. Clockwise angles."""
from regulator import *
def readtime(h,m):
    return (30*(h%12)+m*.5,6*m)
def settime(h=10,m=10,level=0,moving=True):
    hour,minute=readtime(h,m)
    case=(['running','ticking','distant'] if moving else [None,'room','distant'])[level]
    tier=[None,'room','distant'][level]
    return [part('drop-clock',state=case),
        part('spade-hand',0.,0.,HOUR,state=tier,angles=(0.,0.,-hour)),
        part('spear-hand',0.,0.,MINUTE,state=tier,angles=(0.,0.,-minute))]
def make(add):
    add('workshop-clock','Ten past ten','Objects',
     'time wall clock regulator pendant pendulum walnut case hands roman numerals face tick mechanism',
     'A walnut drop dial with a swinging bob. The hour hand turns 30 degrees an hour and the minute hand six degrees a minute. Rotate both clockwise about −Z.',
     settime(),(15,11))
