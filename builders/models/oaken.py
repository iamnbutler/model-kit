"""A single turned peg. A rounded head keeps a wide strap near the
shoulder. The mounting socket sits flush against a flat wall at Z=0.
"""
from mesh import *
from joinery import grain
from metalpress import pressing
from build import part

A=radians(9.)
DIR=V(0,sin(A),cos(A))
BASE=Z*.014
JOURNAL=.01118
AT=BASE+.064*DIR
REST=AT+V(0,DIR[2],-DIR[1])*JOURNAL
def oak_peg(level=0):
    m=Mesh(paint=grain() if not level else None,ao=.022,rough=.394)
    if not level:wood,bright,ring,tan,white='a7653c','d5914a','65332a','ab744a','efca89'
    else:wood,bright,ring,tan,white='965228','bc7a42','532021','a36238','eab978'
    base=[(0,0,ring,0),(34.06,0,wood,8),(35.79,1.782,tan,14),(35.441,6.44,wood,21),
      (33.67,8.311,bright,26),(31.61,9.041,wood,29),(29.831,9.489,ring,33),
      (29.11,10.622,wood,35),(25.47,14.12,bright,41),(20.967,15.828,wood,47),
      (15.93,16.32,ring,50),(0,16.32,wood,48)]
    rod=[(14.31,-2.869,ring,57),(17.62,3.7,tan,63),(17.093,7.434,bright,64),
       (13.967,8.443,wood,66),(13.131,10.3,ring,68),(12.362,16.182,tan,72),
       (11.18,32.142,wood,86),(11.18,74.,tan,107),
       (12.21,76.119,bright,109),(17.18,77.94,wood,112),(18.919,79.917,bright,114),
       (20.37,84.019,tan,117),(20.72,87.984,wood,119),(19.337,91.695,bright,121),
       (16.271,93.544,wood,123),(15.28,93.071,ring,124),(13.804,93.272,bright,125),
       (11.472,94.901,tan,128),(5.711,96.121,wood,132),(0,96.72,tan,134)]
    if not level:
        base=[base[i] for i in [0,1,2,4,6,8,10,11]]
        rod=[rod[i] for i in [0,1,3,4,6,7,9,11,12,14,15,17,19]]
    if level==1:
        base=[base[i] for i in [0,2,3,7,10,11]]
        rod=[rod[i] for i in [0,1,4,6,7,9,11,13,15,19]]
    if level==2:
        base=[base[i] for i in [0,1,4,11]]
        rod=[rod[i] for i in [0,6,7,10,13,19]]
    k=[12,8,7][level]
    pressing(m,base,k,axis=Z,ref=-Y,u=(18,251),crease=.689)
    t=len(m.faces)
    pressing(m,rod,k,axis=DIR,at=BASE,ref=-X,u=(21,244),crease=.59)
    for p,c,uv,*_ in m.faces[t:]:
        # Turn the grain along the pin rather than across the diameter.
        uv[:]=np.c_[21.+(uv[:,1]-57.)*2.86,31.+(uv[:,0]-21.)*.106]
        if np.min((p-BASE)@DIR)>.093:
            uv[:]=V(155,129)+p[:,[0,1]]*V(714.,555.)-V(0.,9.)
    return m
def make(add):
    add('oak-peg','Turned coat peg','Hardware',
      'single peg spindle oak wood hook knob apron wall hanger hanging wardrobe coat hat clothes towel workshop',
      'One turned oak peg with a rounded stop and a bell-shaped socket. Put the flat back against the wall. It rises nine degrees towards +Z.',
      oak_peg,(49,18),base=('near','Close'),states=[
       ('room','Room','A ten-sided shoulder and head.',lambda:oak_peg(1)),
       ('distant','Distant','A single stepped silhouette.',lambda:oak_peg(2))],
      summary='Nominal shaft diameter 22.36 mm. Rest a strap 21.06 mm above the origin and 75.46 mm out from the wall.')
