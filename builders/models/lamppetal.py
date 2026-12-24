"""Milk-glass drop with six flutes and a small chased fitting.

The top is an elongated escutcheon sized for the underside of a
32 mm tie. The six petals have independent chart coordinates, while
the pressed glass and brass lips share a physical edge. A single
closed manifold, one primitive, one draw at every level.
"""
from milkglass import *
from dataclasses import dataclass
from functools import lru_cache
NAME='lb-fluted-drop'
TITLE='Fluted drop'
STATES=['near','off','hall','hall-off','distant','distant-off']
ANGLES=[(3.,-16.),(18.,-38.),(133.,7.)]
START=431.
END=654.
BOTTOM=709.
GILT=0
GREEN=1
BLACK=2
GOLD=3
GLASS=4
@dataclass(frozen=True)
class Section:
    depth:float
    radius:float
    surface:int
    count:int
    width:float=1.
    flute:float=.0
    drop:float=.0
    @lru_cache(None)
    def at(self,j):
        a=tau*(j%self.count)/self.count
        t=-cos(6.*a)
        r=(self.radius+self.flute*t)*.001
        return V(sin(a)*self.width*r,-(self.depth+self.drop*t)*.001,cos(a)*r)
def rows(l):
    def piece(d,r,m,w=1.,f=.0,a=.0,k=0):
        yield Section(d,r,m,amounts[k],w,f,a)
    amounts=[(10,16,36),(6,10,24),(6,6,12)][l]
    yield from piece(.0,15.4,BLACK,4.886)
    if not l:yield from piece(5.6,15.2,GILT,4.886)
    yield from piece(9.4,14.9,GILT,4.316)
    yield from piece(18.3,13.8,GREEN,1.683)
    if l<2:
        yield from piece(22.6,19.2,GILT)
        if not l:yield from piece(26.2,19.4,GOLD)
        yield from piece(31.,14.,BLACK)
    yield from piece(42.,8.6,GREEN)
    if not l:
        yield from piece(51.,8.6,GILT)
        yield from piece(54.,12.,GOLD)
        yield from piece(61.,12.,GREEN)
        yield from piece(64.,7.3,GREEN)
    yield from piece(268.,7.3,GILT)
    if not l:
        yield from piece(273.,15.,BLACK)
        yield from piece(277.,14.6,GILT)
        yield from piece(291.,25.,GILT)
        yield from piece(297.,25.1,GOLD)
        yield from piece(313.,13.,GILT)
    elif l==1:
        yield from piece(277.,13.94,GILT)
        yield from piece(293.,24.61,GOLD)
        yield from piece(313.,13.341,GILT)
    yield from piece(331.,14.,BLACK)
    if l<2:
        yield from piece(339.,30.1,GILT)
        yield from piece(346.,34.,GREEN)
    yield from piece(369.,56.,GREEN,k=1)
    if l<2:
        yield from piece(393.,82.,GILT,k=1)
        yield from piece(398.,92.,GILT,k=1)
        if l==0:
            yield from piece(401.,89.,BLACK,k=1)
            yield from piece(404.,92.,GILT,k=1)
            yield from piece(408.,87.,GREEN,k=1)
    yield from piece(424.,76.,GILT,f=2.,k=2)
    yield from piece(START,78.,GLASS,f=2.,k=2)
    def petal(d,r,f,a):
        return piece(d,r,GLASS,f=f,a=a,k=2)
    if l<2:yield from petal(453.,128.,6.,-.95)
    yield from petal(494.,191.,11.,-3.94)
    if not l:yield from petal(513.,203.,12.27,-4.18)
    yield from petal(539.,209.,13.7,-3.27)
    if l<2:yield from petal(570.,201.,12.,2.)
    yield from petal(603.,166.,10.,7.14)
    if not l:yield from petal(625.,124.,7.54,6.27)
    if l<2:yield from petal(644.,76.,5.841,4.21)
    yield from piece(END,47.,BLACK,k=2)
    if l<2:
        yield from piece(656.,52.,GILT,k=1)
        yield from piece(661.,52.,GOLD,k=1)
    yield from piece(666.,43.,GREEN,k=1)
    yield from piece(679.,18.,GILT)
    if not l:
        yield from piece(684.,15.,BLACK)
        yield from piece(689.,19.,GILT)
        yield from piece(696.,17.4,GOLD)
    yield from piece(BOTTOM,5.2,GOLD)
def ribbon(m,l,u,v):
    # Walk the next corner on either parallel. The numbers of
    # sides do not have to divide one another. The common seam is +Z.
    i=j=0
    n,k=u.count,v.count
    while i<n and j<k:
        points=[(u,i),(v,j)]
        advance=(i+1)*k-(j+1)*n
        if advance>=0:
            j+=1
            points.append((v,j))
        if advance<=0:
            i+=1
            points.append((u,i))
        p=np.array([b.at(h)for b,h in points])
        t=u.surface
        if t==GLASS:
            assert n==k and n%6==0
            step=n//6
            panel=(i-1)//step
            coords=[bowl(h/step-panel,(b.depth-START)/(END-START))for b,h in points]
            col='ffffff'
        else:
            coords=[swatch(t,2.*(h-n0)/b.count*min(k,n)-1.,-1. if b==u else 1.) for b,h in points
                    for n0 in (min(z/b0.count for b0,z in points)*b.count,)]
            base=['faf2e4','e6fff9','dddccd','feeed4'][t]
            col=tint(base,.938+.049*cos(6.*pi*i/n))
        # Consistent material coordinates follow one petal exactly.
        uv=np.array(coords)*(.5**l)
        # The unequal parallels can share one longitude. Their last
        # two triangles often meet on a crease at the collar. Keep
        # their normals separate at that boundary.
        if len(p)==4 and k!=n:
            for indices in ([0,1,2],[0,2,3]):m.face(p[indices],col,uv=uv[indices])
        else:
            m.face(p,col,uv=uv,smooth='opal' if t==GLASS else None)
    assert i==n and j==k
def build(level=0,on=True):
    m=body(level,on)
    q=list(rows(level))
    for a,b in zip(q,q[1:]):ribbon(m,level,a,b)
    for sign,w in [(1.,q[0]),(-1.,q[-1])]:
        p=np.array([w.at(h)for h in range(w.count)])
        uv=[swatch(w.surface,sin(t),cos(t))for t in tau*np.arange(w.count)/w.count]
        m.face(p,'fff5ed',Y*sign,uv=np.array(uv)*(.5**level))
    return m
def make(add):
    info=['A glowing shade in brass and green enamel.','Same fitting in cold glass.',
     'Fewer facets on the lips and stem. The same lit fitting.','Across the hall with the light out.',
     'Small bowl and a low-cost map.','Small bowl after daylight.']
    names=['Lit','Unlit','Hall','Hall, unlit','Distance','Distance, unlit']
    more=[(STATES[i],names[i],info[i],lambda i=i:build(i//2,i%2==0))for i in range(1,6)]
    add(NAME[3:],TITLE,'Lighting',
        'pendant brass green opal lamp light hall arcade hanging pressed fluted glass enamel ceiling shade globe',
        'A pressed milk-glass pendant with six flutes. Origin at the ceiling. The upper plate is less than 32 mm deep along Z. Hang by the centre of the bar. The finial is 709 mm below it.',
        build,(13.,-14.),summary='An amber bud in each panel. The fixed shade has a separate emission map and shares one surface with the brass fittings.',
        base=(STATES[0],names[0]),states=more)
