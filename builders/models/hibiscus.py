"""Scarlet hibiscus. Five overlapping petals turn in the same direction.
A single small pigment field carries capillaries and fine crimp at the edge.
"""
from mesh import *
from finish import Pixels,normals
from pavers import Ground,cloud,ramp
from floors import quantise
from metalpress import pressing
from colors import *
import random

@lru_cache
def bloom_sheet():
    n=256
    y,x=np.mgrid[:n,:n]+.5
    t=np.clip((y-20)/230,0,1)
    s=(x-128)/120
    vessel=cloud(n,166,[(.65,.54),(.42,1.23),(.44,6.45)])
    rips=cloud(n,589,[(.38,.43),(.66,6.14),(.46,16.47)])
    # Radial vein, side branches and a pressed line between adjacent ribs.
    u=s+.011*rips+.063*np.sin(t*4.25+s*2.1)+.13*s*t
    veins=8.7*u+.31*np.sin(6*u+1.92*t)
    v=np.abs(np.sin(pi*veins))
    folds=1.-ramp(v,.09,.55)
    line=1.-ramp(v,.0,.198)
    branches=(1.-ramp(abs(np.sin(pi*(16*t-4.82*np.cos(pi*veins)))),.032,.35))*ramp(v,.13,.74)
    dark=1.-ramp(t+.037*rips+.019*vessel,.028,.325)
    flush=ramp(t,.37,.92)
    shoulder=rgb('bd281c')+(rgb('e23d29')-rgb('bd281c'))*flush[:,:,None]
    col=shoulder+(rgb('650e21')-shoulder)*dark[:,:,None]
    col+=V(1,.31,.19)*(vessel*5.6+rips*3.25-folds*7.41-line*21.9-4.78*branches)[:,:,None]
    edge=ramp(t+.007*rips,.951,.991)
    col+=edge[:,:,None]*V(9,19,7)
    z=.000027*vessel+.000047*rips+.000077*line-.000084*folds+.000028*branches
    # White patch for the stem, column and the anthers.
    col[:16,:18]=255
    z[:16,:18]=0
    return quantise(col),normals(z,pixel=.000261,sigma=.72,wrap=False)
def bloom(far=False):
    if far:return Mesh(rough=.66,both=True)
    albedo,normal=bloom_sheet()
    return Ground(rough=.659,both=True,normal=normal,paint=Pixels(albedo),repeat=False,ao=.0045)

def corolla(m,i,far=False,loose=None):
    # Each petal makes one swept blade. The upturned side overlaps the
    # lowered side of the next blade. Width falls away at the throat.
    strips=5 if far else 15
    rows=[0,.52,1.] if far else [0,.14,.31,.51,.712,.88,1]
    phase=i*tau/5+(.24 if loose is None else -.27)
    rotation=rot(phase*180/pi)
    scale=1+.042*sin(i*5.72)
    data=[]
    for j,t in enumerate(rows):
        row=[]
        for k in range(strips+1):
            s=2*k/strips-1
            rib=sin(11*s+.39*t+1.61*i)*.51+cos(19*s-.68*t+i)*.48
            flutter=sin(32*s+4*i)*.86+sin(16*s-.4*i)*.41
            if loose is None:
                a=.236*t+s*(.695+.132*(1-(1-t)**3))
                length=scale*(.062*(1-.141*s*s-.187*s**6)+.00168*flutter)
                r=.0032+t*length
                x=r*sin(a)
                y=.01445+.0176*(1-(1-t)**2)+s*t*.0093+t*.0026*rib-(.0072+.0038*cos(4*s+i))*t**5+.0022*t**3*flutter
                z=r*cos(a)
                q=rotation@V(x,y,z)
            else:
                length=(.0582+.0024*flutter)*scale
                x=s*.0279*(.072+.928*sin(t*1.54)**1.41)
                z=.0273-t*length*(1-.231*s**2-.176*s**6)
                if loose=='curled':
                    y=.0025+.0161*abs(s)**3*t+.0073*(1-t)**5+.0024*(t-.18)*rib+.0016*flutter*t*t
                    x+=.00345*sin(2.72*t)*s**2+.0065*(.6-t)**2
                    y+=.0087*t**3+.00377*s*t
                elif loose=='folded':
                    x*=.41+.34*t
                    y=.00433+.0189*(1-abs(s))**1.43*t+.0051*(1-t)**5+.0025*rib*t+.0014*flutter*t*t
                    y+=.0112*t*abs(s)**3*(1-s)*.5
                else:
                    y=.0025+.006*abs(s)**3*t+.0125*(1-t)**5+.00147*t*rib+.0014*flutter*t*t
                    y+=.0064*t**3*(.5+.5*cos(3.5*s+i))
                q=V(x,y,z)
            uv=(128+120*s,20+230*t)
            c='ffffff' if not far else ('731322' if j==0 else 'd13925' if j==1 else 'e7482c')
            shade=.959+.032*sin(1.41*i-2.37*s)+.029*rib+.026*abs(s)
            row.append((q,uv,tint(c,shade)))
        data.append(row)
    if loose is not None:
        # A small flat in the crease lets a petal settle on the boards.
        heel=min(p[1] for row in data for p,u,c in row)+.00048
        for row in data:
            for p,u,c in row:p[1]=max(0,p[1]-heel)
    group=object()
    for j in range(len(rows)-1):
        for i in range(strips):
            items=[data[j][i],data[j][i+1],data[j+1][i+1],data[j+1][i]]
            p,uv,c=map(list,zip(*items))
            # In the fan a row moves outward, in the fallen petal it moves
            # away from the viewer. Use consistent winding across curled tips.
            if loose is None:p.reverse();uv.reverse();c.reverse()
            m.face(p,c,uv=uv if not far else None,smooth=group)

def bead(m,pt,r,c):
    ring=[pt+o*r for o in [X,Z,-X,-Z]]
    for j in range(4):
        a,b=ring[j-1],ring[j]
        m.face([a,b,pt+Y*r],[c,c,tint(c,1.066)],Y)
        m.face([a,b,pt-Y*r],[c,c,tint(c,.785)],-Y)

def stamen(m,far):
    # A bending style with the five stigma lobes just beyond the anthers.
    base=[(0,.012,0),(-.0009,.021,.0024),(-.0032,.028,.0069),(-.0066,.032,.0137),(-.0127,.0367,.0254),(-.0162,.0384,.0321)]
    if far:
        m.pipe([base[0],base[2],base[4],base[5]],[.0038,.0017,.0023,.0034],['791222','d4441f','f1a02b','ffcd67'],n=4,caps=(False,True))
        bead(m,V(*base[-1]),.0038,'ffcb64')
        return
    m.pipe(base,[.00382,.00227,.00163,.00122,.00105,.00077],
            ['781428','af1525','e02e1b','f45925','ff9a31','ffac3c'],n=7,ref=X,caps=(False,True))
    end=V(*base[-1]);q=V(*base[-2])
    tangent=unit(end-q)
    frame=basis(tangent)
    pr=random.Random(47)
    for k in range(22):
        t=pr.uniform(-.74,.79)
        a=k*2.39996
        radius=pr.uniform(.00221,.00419)
        v=frame@V(cos(a),sin(a),0)
        p=mix(q,end,t)
        tip=p+v*radius+tangent*pr.uniform(.0009,.00284)
        m.cylinder(p,tip,(.00029,.000204),'efa72b',3,caps=False)
        bead(m,tip,pr.uniform(.00058,.00111),pr.choice(['fed24e','e79424','ffd452']))
    for x,y in circle(5):
        tip=end+tangent*.00317+frame@V(.00281*x,.00281*y,0)
        m.cylinder(end,tip,(.00046,.00034),'f88426',4,caps=False)
        bead(m,tip,.00121,'ff8537')

def flower(far=False):
    m=bloom(far)
    if far:
        pressing(m,[(0,0,'52642f'),(5,2,'667337'),(10,13,'677b36'),(0,16,'821624')],5)
    else:
        pressing(m,[(0,0,'778139'),(3,0,'586636'),(3.3,4.4,'657630'),(6.6,8.6,'4d6329'),(7.36,12.7,'748336'),
                    (5.7,14.46,'671921'),(0,16.7,'821322')],9)
        for i in range(8):
            a=i*tau/8
            v=sin(a)*X+cos(a)*Z
            u=cos(a)*X-sin(a)*Z
            base=Y*.004+v*.0027
            mid=Y*.0112+v*.00745
            tip=Y*(.0193+.00344*sin(i*2.43))+v*(.01865+.003*math.cos(i))
            for s in (-1,1):
                m.face([base,mid+u*.0041*s,tip,mid+v*.0018],['4d5629','747f36','a39d42','697532'],v)
    for i in range(5):corolla(m,i,far)
    stamen(m,far)
    return m

def single(shape='soft',far=False):
    m=bloom(far)
    corolla(m,{'soft':2,'curled':4,'folded':1}[shape],far,shape)
    return m

def make(add):
    add('red-hibiscus','Scarlet hibiscus','Nature','tropical scarlet flower hibiscus red bloom pin buttonhole petal pollen stamen hair accessory',
        'Five ruffled petals, a wine-red eye and a long bent style dusted with yellow pollen. Place the calyx at the pivot with the flower facing up.',
        flower,(4,59),base=('close','Close'),states=[
        ('distant','Distant','Five light petals and a bright cluster for a plant or a distant buttonhole.',lambda:flower(True))],
        summary='One draw, with folded geometry, capillary colour and a small tangent-space crimp map.')
    add('hibiscus-petal','Fallen hibiscus petal','Nature','hibiscus petal red scarlet flower loose fallen wind table wedding confetti',
        'A single soft petal, with its wine-coloured heel towards +Z. Pivot at the ground. The ridges and fine veins continue onto the reverse.',
        single,(16,37),base=('soft','Soft'),states=[
        ('curled','Cupped','One side just beginning to curl inward.',lambda:single('curled')),
        ('folded','Folded','A higher crease along the petal.',lambda:single('folded')),
        ('distant','Distant','Colour and silhouette only.',lambda:single('soft',True))],
        summary='One opaque two-sided draw. Shares the full flower’s pigment and crimp sheets.')
