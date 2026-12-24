"""Pressed tumbler with the scallops kept below the lip. Two distinct indices
of refraction. Millimetres. A separate cheaper opaque choice for the street.
"""
from finishset import *
from metalpress import pressing
from build import part

GLASS=102.4
FILL=67.8
WELL=9.05
def reeds(m,steps,finish):
    """Press vertical ribs into the lower body. Keep the interior smooth."""
    for p,c,uv,norm,h,g in m.faces[:finish]:
        for j,v in enumerate(p):
            x,y,z=v*1000
            r=math.hypot(x,z)
            if r==0 or y<4.49 or y>76.6:continue
            angle=math.atan2(-z,x)
            groove=.5+.5*cos(steps*angle)
            rise=np.interp(y,[4.49,8,11.8,57.3,65.8,70.3,76.6],[0,.38,1.,1.,.84,.54,0])
            height=2.133*rise**1.2 if steps>=10 else 1.48*rise
            delta=(groove-.121)*height
            p[j]+=unit(V(x,0,z))*delta*.001
            c[j]*=1-.034*(1-groove)*rise
            tangent=V(-sin(angle),0,-cos(angle))
            slope=height*(-steps*.5)*sin(steps*angle)/r
            fall=np.interp(y,[4.49,8.,11.8,21.,57.3,65.8,70.3,76.6],[.057,.23,.07,0,0,-.11,-.211,0])
            norm[j]=unit(norm[j]-tangent*slope-Y*fall*(groove-.12))

def tumbler(state='water'):
    if state=='distant':
        m=Mesh(rough=.188,metal=.155)
        pressing(m,[(0,0,'7a9897'),(28,0,'63868b'),(32,8,'b6d0ca'),(34.5,66.67,'88acb7'),
            (34.61,68.8,'dfeae1'),(36.45,101.54,'aed1cb'),(33.8,GLASS,'e1f4eb'),
            (32.4,FILL,'689097'),(0,FILL,'9ab9bf')],10)
        return m
    table=state=='table'
    n=20 if table else 40
    m=Finishes(clear())
    # The upper two thirds of the bore are on a single taper. Match the
    # water profile to it, leaving 70 µm radially for numerical separation.
    a,b,c,d='e2f6ef','f9fdf8','f1faf9','d4ece4'
    profile=[(0,1.35,c),(22.31,1.35,d),(24.4,.22,d),(25.13,0,a),(28.4,0,c),
          (29.82,.53,d),(30.6,1.97,c),(30.9,4.49,a),(31.05,8,b),(31.19,11.8,c),
          (33.83,57.3,b),(34.28,65.8,c),(34.53,70.3,b),(34.92,76.6,b),
          (36.16,98,c),(36.34,100.91,b),(36.25,101.63,b),(35.84,102.18,c),
          (35.21,GLASS,b),(34.46,102.16,c),(34.13,101.59,b),(34.08,100.91,b),
          (33.97,98,b),(29.16,13.6,c),(29.13,12.4,c),(28.73,11.,b),
          (27.57,9.81,a),(25.65,WELL,b),(0,WELL,b)]
    if table:
        profile=[profile[i] for i in [0,3,5,7,9,11,13,15,18,20,23,25,27,28]]
    pressing(m,profile,n,crease=.49)
    reeds(m,n//4,n*(6 if table else 13))
    if state!='empty':
        wash=state=='rinsed'
        m.next_material(clear('Diluted blue' if wash else 'Water',ior=1.333,amount=.989,
            polish=.043,thickness=.052,depth=.109,
            colour=(.281,.533,.956) if wash else (.907,.989,.992)))
        top=FILL-.23 if wash else FILL
        meniscus=top+1.062
        rad=lambda y:29.16+(33.97-29.16)*(y-13.6)/84.4-.07
        edge='cedef5' if wash else 'f2fafa'
        heel='a9cbfa' if wash else 'f6fcfc'
        liquid=[(0,WELL+.07,heel),(25.62,WELL+.07,heel),(27.51,9.878,heel),(28.66,11.042,heel),
                (29.06,12.411,heel),(29.09,13.6,heel),(rad(meniscus),meniscus,edge),
                (rad(meniscus)-.333,top+.414,edge),(rad(meniscus)-1.07,top+.09,edge),
                (rad(meniscus)-2.27,top,edge),(0,top,'f8feff')]
        if table:
            # Offset along the bisector of the coarser heel instead.
            liquid=[liquid[0],(25.621,WELL+.07,heel),(28.65,11.065,heel),
                    liquid[5],(rad(meniscus)-.023,meniscus,edge),liquid[9],liquid[10]]
        pressing(m,liquid,n,crease=.34)
    return m

def make(add):
    add('reed-glass','Fluted water tumbler','Kitchen','glass tumbler drinking water rinse liquid clear cup reeded pressed kitchen fluted tableware vessel',
        'Pressed drinking glass, with a raised meniscus and a polished rim. Height 102.4 mm. Normal fill line at 67.8 mm.',
        tumbler,(22,26),base=('water','Drinking water'),states=[
            ('empty','Empty','Clear glass with a heavy base and a 9.05 mm floor.',lambda:tumbler('empty')),
            ('rinsed','Blue rinse','A trace of blue pigment in the water.',lambda:tumbler('rinsed')),
            ('table','Table','A five-rib mould, half as many radial samples and a shorter profile.',lambda:tumbler('table')),
            ('distant','Distant','Ten sides. Tinted opaque geometry for a distant table or a renderer without transmission.',lambda:tumbler('distant'))],
        summary='Real glass and water volumes with distinct refractive indices and attenuation. Transmission needs support from the renderer. Flat previews show vertex colours alone.')
