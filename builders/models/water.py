"""The shallow water at the inside of a bend."""
from mesh import *
from colors import *
from build import part
from botany import blade, Cutout
import random

@lru_cache(None)
def veins():
    p=Paint(128,128,bg='aab949')
    p.fill((0,0,14,14),'ffffff')
    o=V(68,68)
    for j in range(12):
        a=tau*j/12+.13
        v=V(cos(a),sin(a));u=V(-v[1],v[0])
        p.poly([o,o+42*v-u*1.8,o+57*v,o+22*v+1.8*u],'859c49')
        p.line([o,o+v*52],'cdd077',.83)
        for i in (1,2):
            for b in (-1,1):
                p.line([o+v*12*i,o+v*(12*i+21)+u*8*b],'97af4f',.76)
    for x,y,r in [(33,61,4),(35,54,1.9),(88,96,3.1),(98,88,1.42)]:
        p.oval((x-r,y-r,x+r,y+r),'6a8d53')
        p.oval((x-r*.81,y-r*.91,x+r*.91,y+r*.46),'c2d476')
        p.oval((x-r*.84,y-r*.86,x,y),'f7ffe0')
    return p

def pad_flower():
    m=Mesh(both=True,rough=.69,paint=veins())
    # The V in a lily pad is modelled so it holds up from both banks.
    for j in range(10):
        a=j*(tau-.374)/10+.185;b=a+(tau-.374)/10
        def rim(t):
            return V(sin(t)*.172,.018+.012*cos(3*t),cos(t)*.181-.039)
        m.face([(0,.009,0),rim(a),rim(b)],['749844','b8c39a','e8eca4'],Y,uv=[(68,68),*[V(68,68)+V(sin(t),cos(t))*54 for t in [a,b]]])
    c=V(.013,.009,-.029)
    for k in range(2):
        for i in range(7):
            a=i*tau/7+k*.41
            d=V(sin(a),0,cos(a))
            w=V(cos(a),0,-sin(a))*(.026-.005*k)
            end=d*(.091-.045*k)+Y*(.064+.027*k)
            u=c+d*(.049-.018*k)+Y*(.023+.016*k)
            m.face([c,u-w,c+end,u+w],['db7525','ffcf35','fff791','ffd541'],Y)
    m.lathe(c,[(.009,-.007,grass),(.026,.039,'de7428'),(.02,.054,'f59d14'),(.009,.059,'ffcf17')],7,sun,caps=(False,True))
    return m

def pad_raft():
    m=Mesh(both=True,rough=.86,paint=veins())
    rng=random.Random(65)
    for j,(x,z,r) in enumerate([(-.319,.037,.139),(-.088,.187,.126),(.009,-.122,.182),(.248,.111,.135),(.278,-.133,.078)]):
        center=V(x,.007,z)
        def p(a):
            return center+V(cos(a)*r,.008+.004*cos(3*a),sin(a)*r*1.06)
        color=['5a913f','8d9e44','548441','789945','9ca54a'][j]
        for k in range(8):
            a=2.31*j+k*(tau-.40)/8
            m.face([center,p(a),p(a+(tau-.40)/8)],[blend(color,ivory,.28),blend(color,ivory,.65),blend(color,ivory,.79)],Y,
                   uv=[(68,68),*[V(68,68)+V(cos(t),sin(t))*54 for t in [a,a+(tau-.40)/8]]])
    return m

@lru_cache(None)
def blades():
    p=Cutout(128,128)
    rng=random.Random(904)
    for block in (0,1):
        for j in range(-6,7):
            x=block*63+32
            if j==0:continue
            d=V(x+j*.72,126)
            end=V(x+j*4.95,14+abs(j)*8+rng.uniform(-12,15))
            elbow=mix(d,end,.61)+V(-j*1.9,-14)
            c=rng.choice(['789039','8b9840','819943','d0bd5c','adc054','456c40','a4b84e']) if block==0 else rng.choice(['628a55','678a53','9bac47','486b42','7e9444'])
            u=(2.61 if j%3 else 1.35)
            p.poly([d+V(u,0),elbow+V(u,0),end,elbow-V(u,0),d-V(u,0)],c)
            p.line([d,elbow,end],tint(c,1.23),.94)
            p.line([d,mix(d,elbow,.81)],tint(c,.56),1.53)
    return p

def rushes(far=False):
    m=Mesh(both=True,rough=.91,paint=blades(),cut=True)
    rng=random.Random(116)
    for j,(x,z,r) in enumerate([(-.22,.02,.76),(.012,-.21,1),(.226,.11,.91),(.23,-.17,.89),(-.078,.205,.71)]):
        for k in range(2 if far else 3):
            a=j*1.96+k*2.03
            u=V(cos(a),0,sin(a))*r*.326
            l=V(x,-.196,z)
            h=l+Y*r*rng.uniform(.83,1.35)+V(-u[2],0,u[0])*.42
            m.face([l-u*.79,l+u*.79,h+u,h-u],['829d64','729672','ffffdf','fcf9e4'],
                   uv=uvbox(64*(j%2)+1,17,62,110),norm=unit(np.cross(u,h-l)+Y*.286))
    return m

def sedge(far=False):
    m=Mesh(both=True,rough=.9)
    rng=random.Random(782)
    for i in range(8 if far else 16):
        a=i*2.4
        d=V(cos(a),0,sin(a));u=V(-sin(a),0,cos(a))*.024
        start=d*rng.uniform(.025,.129)-Y*.111
        shaft=d*rng.uniform(.155,.259)+Y*rng.uniform(.23,.42)
        end=d*rng.uniform(.28,.436)+Y*rng.uniform(.21,.64)
        col=rng.choice(['75923b','8f9837','618947','b4aa44'])
        m.face([start-u,start+u,shaft+u,shaft-u],[stem,stem,col,col])
        m.face([shaft-u,shaft+u,end],[col,col,'cabc58'])
    for j,(x,z,h) in enumerate([(-.201,.018,1.081),(.086,.124,.864),(.139,-.108,1.25)]):
        n=V(x,h,z)
        c=V(x*.43,-.13,z*.6)
        r=unit(n-c)
        m.cylinder(c,n,.009,'90953c',3,caps=False)
        if far:
            m.cylinder(n-r*.22,n+r*.047,.031,'924a29',4,caps=True)
        else:
            m.lathe(n-r*.2,[(.012,0,'88522e'),(.034,.031,'783b2b'),(.033,.21,'aa5c2e'),(.008,.235,oak)],5,bark,axis=r,caps=False,smooth=True)
            m.cylinder(n+.033*r,n+.111*r,(.008,.004),straw,4,caps=False)
    return m

def iris():
    m=Mesh(both=True,rough=.83)
    rng=random.Random(447)
    for i in range(14):
        a=2.4*i
        u=V(cos(a),0,sin(a))
        w=V(-sin(a),0,cos(a))*.024
        pt=u*rng.uniform(.015,.146)-Y*.12
        mid=pt+u*.056+Y*.37
        tip=pt+Y*rng.uniform(.462,.892)+u*rng.uniform(.09,.211)
        c=rng.choice(['5d8245','356b44','7d9246'])
        m.face([pt-w,pt+w,mid+w,mid-w],[stem,stem,c,c])
        m.face([mid-w,mid+w,tip],[c,c,'97b955'])
    for i in range(3):
        u=V(cos(i*2.8),0,sin(i*2.8))
        f=u*(.123+i*.034)+Y*(.673+i*.112)
        m.cylinder(u*.057-Y*.077,f,.009,'77953b',4,caps=False)
        for j in range(3):
            a=tau*j/3+i
            d=V(cos(a),0,sin(a))
            w=V(-sin(a),0,cos(a))
            # Falls furl down, standards stand upright around the throat.
            b=f+d*.065+Y*.028
            m.face([f,b-w*.033,b+w*.033],[gold,'ffc936','fbc32b'],Y)
            m.face([b-w*.033,b+w*.033,b+d*.068+w*.043-Y*.055,b+d*.068-w*.043-Y*.055],
                   ['ffca25','ffee52','ffc224','f8b729'],d)
            m.face([b+d*.068+w*.043-Y*.055,b+d*.065+w*.026-Y*.082,b+d*.065-w*.026-Y*.082,b+d*.068-w*.043-Y*.055],
                   ['ffc224','ffef75','ffe858','f8b729'],d)
            m.face([f,f+w*.016+d*.045+Y*.056,f+d*.033+Y*.107,f-w*.027+d*.042+Y*.07],
                   [sun,'ffe059','fff298','fff258'],d)
    return m

def make(add):
    add('yellow-water-lily','Yellow water lily','Nature','lily floating flower yellow pond river aquatic summer',
        'Two whorls of folded petals rise from one notched pad. Set at water level.',pad_flower,(18,45))
    add('lily-raft','Raft of lily pads','Nature','pads lily floating leaves pond river aquatic summer',
        'Five notched leaves in different stages of growth. Scatter on calm water.',pad_raft,(24,49))
    add('reed-tuft','Marsh reed tuft','Nature','reed bank grass clump water wetland foliage river lake',
        'Five bunches on angled fans. Partly submerged at the origin. Reuse with varied yaw along the bank.',rushes,(13,21),
        states=[('distant','Distant','Ten fans on the same footprint for broad reed beds.',lambda:rushes(True))])
    add('bulrushes','Brown bulrushes','Nature','reed bullrush cattail wetland marsh pond stalk water river grass',
        'Three bottlebrush heads on angled stalks. Origins sit on the surface of the water.',sedge,(29,16),
        states=[('distant','Distant','Three simplified seed heads with a smaller basal clump.',lambda:sedge(True))])
    add('flag-iris','Yellow flag iris','Nature','wildflower iris yellow reed marsh flower river bank summer',
        'Three bankside flowers with upright standards and drooping falls. Waterline through the lower leaves.',iris,(23,14))
    flowers=[part('yellow-water-lily',x,0,z,j*81,s) for j,(x,z,s) in enumerate([(.401,-.342,.95),(-.29,.385,.77),(-.442,-.266,.92)])]
    add('lily-drift','Drift of yellow lilies','Nature','pond yellow lily flower pads summer water floating',
        'A narrow patch for the slack water at a bend. The three blooms have room to turn independently.',[part('lily-raft'),*flowers,part('lily-raft',.946,0,.041,-70,.79),part('lily-raft',-1.021,0,-.146,44,.84)],(34,44))
    patch=[part('reed-tuft',x,0,z,i*115,.78+i%4*.12) for i,(x,z) in enumerate([(-.75,-.17),(.13,-.214),(.66,-.186),(.969,.095),(-.452,.234),(-1.182,-.05)])]
    patch.extend([part('bulrushes',-.867,.003,.046),part('bulrushes',.01,0,-.076,42,1.204),part('flag-iris',.558,0,.254,30),part('flag-iris',-.416,0,.48,114,.756)])
    add('reed-bed','Reeds and flag iris','Nature','river bank reed bed marsh pond shoreline summer iris flowers',
        'A wet margin with a low front edge. Repeat with gaps left for the current.',patch,(13,19))
