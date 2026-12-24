"""Complete upper floor of a shop or house. Three footprints share the street grid."""
from halfwood import front,rear,half
from stacks import foot,foot_y
from build import part

def high(y=0,side=-1,far=False,red=False,lights=(1,1,1,0,1,0),extra=False):
    dist='distant' if far else None
    tiles=('clay-far' if far else 'clay') if red else dist
    ps=[part('jettied-floor',0,y,0,state=dist),part('oak-verge',0,y+3,0,state=tiles),
        part('loft-stack',foot,y+3+foot_y,-6.723,state=dist)]
    if extra:ps.append(part('loft-stack',-foot,y+3+foot_y,-1.517,180,state=dist))
    def pane(x,h,z,az,lit,s=1):
        state=dist if lit==1 else 'distant-day' if far else 'drawn' if lit==2 else 'day'
        return part('diamond-light',x,y+h,z,az,s,state=state)
    for i,s in enumerate([1,-1]):
        az=0 if s==1 else 180
        z=front if s==1 else rear
        ps.extend([pane(.706*t,.76,z,az,lights[i*3+j]) for j,t in enumerate([-1,1])])
        ps.append(pane(0,3+.944,z,az,lights[i*3+2],.846))
    for s in (-1,1):
        if side not in (s,'both'):continue
        x=s*(half if far else half-.065)
        for j,z in enumerate([-3.264,3.264]):
            ps.append(pane(x,.76,(front+rear)*.5+z,s*90,lights[5-j]))
    return ps

def make(add):
    add('gable-loft', 'Jettied floor and attic rooms', 'Architecture',
        'roof gable loft floor timber framed plastered chimney radiant windows long narrow plot building street upper architectural low-poly gables plaster lod distance',
        'A whole upper storey for a narrow plot. Set the pivot on the street wall plate, 3.24 m up. Eight independently lit casements and room for a neighbour on the right.',
        high(), (-23, 14),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A whole upper storey for a narrow plot. Set the pivot on the street wall plate, 3.24 m up. Eight independently lit casements and room for a neighbour on the right.'),
            ('distant', 'Distant', 'For the far side of a square. The floor, roof, chimney and eight windows share the full detail placements.', high(far=True)),
        ])
