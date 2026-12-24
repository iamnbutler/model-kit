"""A module of lime under boarded flooring. A stack can take the
0.732 m floor skin. Lower face 244 mm below finished floor, flat
without any dropped beam. An edge fillet finishes the raw plank ends.
"""
from oldpaint import *
from build import part
from pinework import COURSE
THICK=.244
CAP=.0034
def deck(level=0):
    m=painted(level)
    col='fcf0d0'
    timber(m,(0,-123.7,0),(1464.,240.6,732.),col,axis=0)
    for p,c,uv,n,*_ in m.faces:
        a=p.mean(0)
        if a[1]<-.24:c[:]=rgb('eddabb')
        elif a[1]>-.005:c[:]=rgb('70452f')
        else:c[:]=rgb('96613f')*(.86+.019*sin(a[2]*32.))
    return m
def casing(level=0):
    # A band around a break between floors. The left end is the origin.
    m=painted(level)
    timber(m,(732.,-122,14.),(1464.,244.,28.),'76462e')
    if level!=2:
        timber(m,(732.,-21.,32.),(1464.,42.,8.),'b07942',b=2.8)
        timber(m,(732.,-218.,33.),(1464.,27.,10.),'8e5531',b=2.3)
        timber(m,(732.,-239,40.),(1464.,10.,24.),'b47541',b=1.8)
        if not level:
            for x in (46.,1418.):
                for y in (-71,-179):
                    m.cylinder(V(x,y,27.)*.001,V(x,y,33.)*.001,(.009,.0067),'926038',6,smooth=True)
    return m
def take(lev=0):
    return [part('plaster-soffit',state=[None,'room','distant'][lev]),
        *[part('smoked-boards',s*COURSE*.5,0.,0.,90.,state='distant' if lev else None)for s in (-1,1)]]
def make(add):
    for name,title,bld,tags,detail in [
        ('plaster-soffit','Timber floor with lime soffit',deck,'ceiling underside partition interior',
        'A 1.464 × 0.732 m floor bed with lime plaster beneath. Centre under a pair of 732 mm boards. Top 3.4 mm below the origin to allow for their grooves. Underside 244 mm below.'),
        ('rim-band','Nogging band',casing,'edges joists rim ends outside perimeter weather stair trim',
        'A 1.464 m fascia covering an exposed floor edge. Align the left end with the landing edge and run along X. Face projects in +Z. Height 244 mm.')]:
        add(name,title,'Architecture','timber floor building storey wood '+tags,detail,bld,(36.,-18. if bld==deck else 19.),
            base=('near','Close'),states=[('room','Room','Small paint map.',lambda:bld(1)),
            ('distant','Distant','Flat colours.',lambda:bld(2))])
    add('oak-threshold','Oak passage strip','Architecture','door lining threshold draught interior frame casing floor plank board',
        'A low cill with 6 brass screws. Fits a 1.008 m clear opening. Origin on the floor at the middle of the jambs. Under 8 mm overall.',
        threshold,(20,29),base=('near','Close'),states=[
            ('room','Room','Wood only.',lambda:threshold(1)),('distant','Distant','One simple plank.',lambda:threshold(2))])
    add('boarded-landing','Boarded landing','Architecture','landing ceiling timber floor board stair storey',
        'Dark boards on top, lime underneath. One 1.464 × 0.732 m patch, 244 mm deep.',take(),(27.,33.))

def threshold(level=0):
    m=painted(level)
    timber(m,(0.,3.5,0.),(1006.,7.,273.),'b67c48',b=2.73)
    if not level:
        for z in [-102.,102.]:
            for x in [-432.,0.,432.]:
                # Brass countersink inside the 11 mm clearance of the leaf.
                m.cylinder(V(x,6.9,z)*.001,V(x,7.84,z)*.001,(.005,.00457),'cf9551',9)
    return m
