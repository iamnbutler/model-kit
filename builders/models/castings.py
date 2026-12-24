"""Two iron stove fittings, both centred on the flue axis. No room,
lighting, stove, or other scene dependency. Section dimensions in mm.
"""
from metalpress import *
from build import part
GRAPHITE='423a44';COAL='302e3b';FACE='48424c';EDGE='635755';WORN='95735b';DULL='563f3d'
def ring(m,p,n=16):
    pressing(m,[*p,p[0]],n,crease=.77)
def foot(distant=False):
    m=Mesh(metal=.56,rough=.54,ao=.008)
    if distant:
        ring(m,[(93,0,COAL),(137,0,GRAPHITE),(120,12,FACE),(93,12,COAL)],10)
    else:
        ring(m,[(96,0,COAL),(139,0,COAL),(139,4.5,FACE),(137,6,EDGE),
                (129,7,WORN),(123,11,FACE),(118,12,GRAPHITE),(96,12,COAL)])
    return m
HEIGHT=1033
def neck(level=0):
    m=Mesh(metal=.51,rough=.49,ao=[.025,.018,0][level])
    if level==2:
        p=[(113,0,COAL),(113,985,GRAPHITE),(170,1018,GRAPHITE),(170,HEIGHT,COAL)]
    elif level==1:
        p=[(113,0,GRAPHITE),(113,72,GRAPHITE),(125,80,WORN),(125,108,FACE),
           (113,113,COAL),(113,966,GRAPHITE),(145,1009,FACE),
           (181,1018,EDGE),(181,HEIGHT,COAL)]
    else:
        p=[(113,0,COAL),(113,61,GRAPHITE),(121,67,FACE),(129,70,WORN),
           (129,75,EDGE),(125,78,GRAPHITE),(125,113,FACE),(129,115,WORN),(129,121,EDGE),
           (113,127,COAL),(113,958,GRAPHITE),(121,958,FACE),(125,963,EDGE),(125,974,GRAPHITE),
           (136,991,GRAPHITE),(152,1006,FACE),(176,1006,EDGE),(180,1009,WORN),
           (184,1020,GRAPHITE),(184,HEIGHT,COAL)]
        for k in range(6):
            pt=rot(60*k+17)@X*.164
            m.cylinder(pt+1.002*Y,pt+1.007*Y,(.0058,.0085),WORN,6,caps=True)
    # A thin folded-in edge covers imperfect alignment at the splice.
    ring(m,[(104,0,COAL),*p,(104,HEIGHT,COAL)],[20,14,9][level])
    return m
def make(add):
    add('iron-collar','Stove foot ring','Kitchen','stove fireplace collar iron hearth pipe flange kitchen',
        'A low cast-iron seating ring for a 226 mm diameter stove pipe. Height 12 mm. The origin is on the hotplate.',
        foot,(26,41),base=('near','At hand'),states=[('distant','Distant','A tapered annulus.',lambda:foot(True))])
    add('height-pipe','Flue with ceiling rose','Architecture','chimney stove pipe ceiling rose iron kitchen fireplace flue',
        'A 1,033 mm length of 226 mm black stove pipe with a moulded collar and a bolted rose. Use local Y scale to meet a ceiling.',
        neck,(27,18),base=('near','Low angle'),states=[
        ('room','Room','Simpler socket and ceiling flange.',lambda:neck(1)),
        ('distant','Distant','One hollow pipe, flared at the ceiling.',lambda:neck(2))])
