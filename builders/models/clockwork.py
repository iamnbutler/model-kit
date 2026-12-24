"""A pair of pierced clock hands. Each starts at twelve. Rotate about
−Z, add half a degree for each minute to the hour hand. At any time
the backs, tips and bosses of the two hands lie in separate planes.
"""
from regulator import *
import shapely
OIL='182135'
BLUE='252739'
STEEL='283549'
GLINT='627694'
TUCK='101722'
HUB=2.376
def shape(long,level):
    if long:
        half=[(0,-28.6),(1.18,-22.41),(3.4,-17.71),(3.51,-15.62),(2.312,-11.4),(1.632,-10.23),
             (3.63,-6.7),(6.071,-4.81),(7.712,-1.24),(7.42,2.61),(5.31,5.412),
             (2.699,7.343),(1.777,11.672),(1.333,59.46),(1.544,87.312),
             (2.616,91.077),(4.32,95.88),(4.83,99.374),(3.073,103.34),
             (2.433,106.335),(6.113,104.038),(0.,132.44)]
        if level==1:half=[half[i] for i in [0,3,5,6,8,10,12,14,17,19,20,21]]
        if level==2:half=[(0,-28.),(4.7,-6.),(5.73,5.),(2.42,9.),(2.53,100.),(5.9,104.),(0,133.)]
    else:
        half=[(0,-22.835),(1.337,-19.161),(3.518,-16.6),(3.69,-13.22),(2.637,-10.744),
         (2.067,-9.52),(4.719,-6.288),(7.71,-3.994),(8.72,0.),
         (7.991,4.146),(4.967,6.838),(3.783,7.577),(5.788,11.049),(5.766,13.34),
         (3.036,15.407),(2.318,23.439),(1.988,38.876),(3.73,48.676),
         (5.263,51.531),(6.052,54.62),(5.528,57.11),(4.66,59.87),
         (8.898,58.211),(11.912,60.63),(13.16,64.167),(12.39,68.213),(10.82,71.73),
         (6.412,78.187),(3.611,83.251),(1.716,87.713),(0.,97.284)]
        if level==1:half=[half[i] for i in [0,2,4,7,9,11,13,15,16,19,21,23,24,26,28,30]]
        if level==2:half=[(0,-20.),(8.239,-5.68),(8.24,5.112),(3.122,10.871),(2.89,49.13),
            (9.49,57.83),(13.012,65.118),(11.343,72.56),(0,98.517)]
    outer=np.array(half+[(-x,y) for x,y in half[-2:0:-1]])
    holes=[circle([12,9,6][level])*HUB]
    if level<2 and not long:
        holes+=[circle([12,7][level])*V(5.863,7.02)+V(0.,68.537)]
    if level==0 and long:
        holes+=[np.array([(0.,92.57),(-2.133,98.544),(0.,103.971),(2.133,98.544)])]
    return shapely.orient_polygons(shapely.Polygon(outer,holes))
def hand(long=False,level=False):
    m=Mesh(metal=.611,rough=.329)
    contour=shape(long,level)
    def xyz(a,d):
        return np.c_[a,np.full(len(a),d)]*.001
    assert contour.is_valid
    for t in shapely.constrained_delaunay_triangles(contour).geoms:
        a=np.array(t.exterior.coords)[:-1]
        m.face(xyz(a,0),OIL,-Z)
    top=shapely.Polygon(contour.exterior,[circle(12)*5.41,*contour.interiors[1:]]) if not level else contour
    assert top.is_valid
    for t in shapely.constrained_delaunay_triangles(top).geoms:
        q=xyz(np.array(t.exterior.coords)[:-1],1.672)
        m.face(q,[blend(TUCK,STEEL,np.clip(.6-63.*v[0],0.,1.)) for v in q],Z)
    for i,h in enumerate([contour.exterior,*contour.interiors]):
        a=np.array(h.coords)
        lo=xyz(a,0);hi=xyz(a,1.672)
        for j in range(1,len(a)):
            v=unit(a[j]-a[j-1])
            m.face([lo[j-1],lo[j],hi[j],hi[j-1]],GLINT if v[1]<0 else BLUE)
    # The collar and the screw cap each have a through bore, all the
    # way from the plain rear face to the top of the polished boss.
    if not level:
        profile=[(5.41,1.672,OXIDE),(5.743,2.137,METAL),
           (4.702,2.726,SHINE),(2.476,2.726,BRIGHT),(2.376,2.526,LIP),(2.376,1.672,LIP)]
        pressing(m,profile,12,axis=Z,ref=X,crease=.42)
    return m
def hour():return hand(False,0)
def minute():return hand(True,0)
def make(add):
    for k,name,b,l in [('spade-hand','Spade hour hand',hour,False),('spear-hand','Spear minute hand',minute,True)]:
        st='minute' if l else 'hour'
        info='112.6' if l else '108'
        rate='6 degrees clockwise for each minute.' if l else '30 degrees clockwise for each hour and half a degree for each minute.'
        add(k,name,'Objects','clock face time iron pendulum dial horology metal brass hanger hand '+st,
         'A blued steel '+st+' hand with a hole for the spindle. Set it '+info+' mm from the wall on the octagonal drop dial. Zero points up.',
         b,(-21,8),base=('near','Close'),states=[
            ('room','Room','Bore and outline, without the brass shoulder.',lambda long=l:hand(long,1)),
            ('distant','Distant','A broader shaft to stay visible in a small dial.',lambda long=l:hand(long,2))],
         summary='Viewed from +Z, turn '+rate)
