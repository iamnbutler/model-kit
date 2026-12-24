"""Railway and dairy cans. Galvanised, pressed rims and folded handles.
The closed state omits the interior. The lid comes off as its own object.
"""
from metalpress import *
from pavers import cloud,ramp
from finish import Pixels,Surface,matte,normals
from floors import quantise
from colors import *
from scipy.ndimage import gaussian_filter
from build import part

bright='fffcf7';dull='9da2a5';pewter='c8c9c5';dark='646266';lash='523d36'
@lru_cache(None)
def tinplate():
    n=192
    h=128
    y,x=np.mgrid[0:h,0:n]+.5
    fine=cloud(n,295,[(.81,.271),(.303,1)])[:h]
    coarse=cloud(n,298,[(.639,3.4),(.43,7),(.55,14.341)])[:h]
    spangle=cloud(n,130,[(.621,.88),(.466,2.1),(.33,4.1)])[:h]
    roll=gaussian_filter(fine,(.426,6.7),mode='wrap')
    roll/=roll.std()
    # Fine scratches travel around the barrel as it turns in the rollers.
    d=spangle*.028+roll*.022+fine*.021+coarse*.05
    col=rgb('c7cacb')*(1+d)[:,:,None]
    # Shallow beads rolled into the barrel are a height and roughness detail.
    bead=0.
    for j in (66.56,117.34):
        p=y-j
        d+=.128*np.exp(-(p/.93)**2)-.17*np.exp(-((p-1.36)/.66)**2)
        bead+=np.exp(-(p/1.144)**2)
    col=rgb('c7cacb')*(1+d)[:,:,None]
    grime=np.clip(ramp(y,94,126)*(.64+spangle*.151)+.081*coarse,0,1)
    rust=ramp(.43*spangle+.44*coarse+.45*roll+.36*fine+grime*.87,1.47,2.17)
    wash=rgb('887667')-rust[:,:,None]*rgb('251f1c')
    col+=(wash-col)*np.clip(.47*rust+.34*grime,0,1)[:,:,None]
    relief=coarse*.31+spangle*.157+.07*roll+.034*fine-.21*rust+1.72*bead
    rough=np.clip(.407-.056*roll+.023*fine+.056*spangle+.128*grime+.21*rust-.051*bead,.253,.75)
    metal=np.clip(.907-.13*grime-.371*rust-.09*coarse,.49,.97)
    # Reserve the upper 16 rows for the polished lip, lifting handles and rivets.
    col[:16]=255;rough[:16]=.32;metal[:16]=.881;relief[:17]=0
    def shrink(v):return np.round(v.reshape(h//2,2,n//2,2).mean(axis=(1,3))*42)/42
    return Pixels(quantise(col)),normals(relief*.001,.00514,.566,False),matte(shrink(rough),metal=shrink(metal))

def make_metal(far=False,plain=False):
    if far or plain:return Mesh(rough=.357,metal=.766,ao=.038)
    p,n,o=tinplate()
    return Surface(paint=p,rough=.422,metal=.806,ao=.064,normal=n,orm=o,repeat=False,relief=1.06)
def lid_handle(m,h,far=False):
    if far:
        m.pipe([V(-.053,h-.008,0),V(-.042,h+.024,0),V(.042,h+.024,0),V(.053,h-.008,0)],.012,pewter,3,caps=False,ref=Z)
        return
    strap(m,[V(x*.001,h+t*.001,0) for x,t in [(-60,-2),(-51,20),(-42,27),(42,27),(51,20),(60,-2)]],
        .032,.0077,pewter,caps=False)
    for k in [-1,1]:
        m.box((.061*k,h-.0032,0),(.026,.008,.041),dull,skip='y')
def cap_profile(base=0):
    return [(129,base,dark),(136,base+3,dull),(136,base+14,bright),(132,base+18,pewter),
            (112,base+20,dull),(102,base+26,bright),(0,base+26,pewter)]
def stopper():
    m=make_metal(plain=True)
    pressing(m,[(0,0,'777b80'),(106,0,dull),(109,6,pewter),(109,27,dark)]+cap_profile(27),16)
    lid_handle(m,.053)
    return m
def can(opened=False,far=False):
    m=make_metal(far)
    n=10 if far else 16
    if far:
        profile=[(0,0,dark),(180,0,dull),(169,423,pewter),(118,498,dull),
            (124,584,pewter),(133,604,bright),(0,610,'c0c1bd')]
    else:
        profile=[(0,0,'615e60'),(177,0,dark),(184,7,dull),(184,34,pewter),(181,39,bright),
            (172,42,'b9b0a4',126),(170,355,'fffdfa',67),
            (170,419,bright,54),(166,434,'f3f4eb',51),
            (124,494,bright,39),(119,513,'f4f3ea',35),(119,566,'f6f5f2',23),
            (125,578,dull)]
        if opened:
            profile+=[(126,584,pewter),(117,584,bright),(113,578,dull),
                (113,511,'686b70'),(160,425,'4a4e50'),(164,43,'48464b'),(0,43,'54514f')]
        else:profile+=cap_profile(584)[1:]
    pressing(m,profile,n,u=(0,192),phase=pi/n)
    for s in [-1,1]:
        if not far:
            # A riveted ear, with two button heads visible through the hand gap.
            outer=[]
            for z in [-.071,-.03317,.03317,.071]:
                x=.16673-max(0,abs(z)-.03317)*.4142
                row=[V((x+d)*s,y,z) for d,y in [(-.002,.372),(.005,.372),(.005,.419),(-.003,.419)]]
                if outer:
                    for k,hint in enumerate([-Y,X*s,Y]):
                        m.face([outer[k],row[k],row[k+1],outer[k+1]],dull,hint)
                if abs(z)>.07:m.face(row,dull,Z*z)
                outer=row
            for z in [-.036,.036]:
                m.cylinder(V(.168*s,.387,z),V(.176*s,.387,z),(.008,.0068),bright,5,caps=(False,True))
            path=[V(.154*s,.402,z) for z in [-.057,.057]]
            path=[path[0],V(.199*s,.46,-.057),V(.207*s,.469,-.047),
                  V(.207*s,.469,.047),V(.199*s,.46,.057),path[1]]
            m.pipe(path,.0098,pewter,5,ref=unit(V(s,-.65,0)),caps=False)
        else:
            m.pipe([V(.138*s,.4,-.053),V(.205*s,.465,-.053),V(.205*s,.465,.053),V(.138*s,.4,.053)],.013,pewter,3,caps=False,ref=V(s,-1,0))
    if not opened:lid_handle(m,.61,far)
    return m

def make(add):
    add('milk-churn','Two-handled milk churn','Containers','metal galvanised dairy can lid farm milk churn tin steel delivery loading freight transport',
        'A tinned can with a rolled foot, shoulder handles and a fitted stopper. The base is 368 mm across. Place the loose lid at 0.557 m in the open state.',
        can,(19,19),base=('closed','Closed'),summary='A brushed galvanised finish with wear around the foot and a brighter rolled rim.',
        states=[('open','Empty','The full inner wall and recessed bottom are visible through a 226 mm mouth.',lambda:can(True)),
                ('distant','Distant','A closed can for van loads and station platforms.',lambda:can(False,True))])
    add('churn-stopper','Milk churn lid','Hardware','cap dairy milk can press metal galvanised lid stopper churn',
        'A loose can stopper with a folded lifting bar. Insert at Y 0.557 m in the open milk churn.',stopper,(21,26))
    add('return-cans','Churns to collect','Containers','milk farm empty dairy bottle delivery can churn empty pickup',
        'A closed can and an empty one, with its stopper set aside for cleaning.',
        [part('milk-churn',-.23,0,.049,13),part('milk-churn',.187,0,-.091,-9,state='open'),
        part('churn-stopper',.122,0,.28,23)],(-22,29))
