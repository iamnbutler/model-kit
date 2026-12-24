"""A square gas lantern with a reflected grille and a single lit mantle.
Use the head separately on a wall shoe, soldier post or gate-pier cap.
"""
from mesh import *
from colors import *
from build import part
from plaster import field
from trades import coil,curl
import random

enamel='294141'
weather='405b50'
creamiron='576253'
white='ffffff'

@lru_cache(None)
def glasspaint(lit):
    w,h=128,128
    p=Paint(w,h)
    a=Paint(w,h,bg='000000')
    y,x=np.mgrid[0:h,0:w]
    rng=random.Random(875)
    if lit:
        inner=np.exp(-((x-70)/22)**2-((y-60)/42)**2)
        outer=np.exp(-((x-70)/54)**2-((y-72)/67)**2)
        base=rgb('85401a')+rgb('db9845')*outer[:,:,None]+rgb('8aa273')*inner[:,:,None]
        glow=rgb('572408')+rgb('bf7131')*outer[:,:,None]+rgb('afd477')*inner[:,:,None]
    else:
        base=rgb('304555')+(1-y[:,:,None]/128)*rgb('4f6156')
        glow=np.zeros_like(base)
    n=.054*field(h,w,np.random.default_rng(743))
    for m,src in [(p,base),(a,glow)]:
        m.im.paste(Image.fromarray(np.rint(src*(1+n[:,:,None])).clip(0,255).astype('uint8')).resize((384,384),Image.Resampling.LANCZOS))
    for m in [p,a] if lit else [p]:
        shadow='884326' if lit else '2a3c48'
        # Vented hood and a scalloped cut-out frieze.
        m.fill((16,0,127,11),shadow)
        for u in range(17,113,16):
            m.oval((u,5,u+15,17),shadow)
            m.oval((u+5,9,u+10,13),'ffc25f' if lit else '63828b')
        # A silhouette of the mantle and burner seen through the glass.
        m.poly([(58,127),(61,103),(51,96),(50,91),(90,91),(89,96),(79,103),(82,127)],shadow)
        m.fill((56,110,84,113),bronze if lit else iron)
        m.fill((58,84,82,93),'ad6533' if lit else '40525e')
        m.oval((48,87,92,94),'a4592d' if lit else iron)
        m.oval((53,86,87,89),'f0a651' if lit else zinc)
        for side in (-1,1):
            pts=[(70+side*5,46),(70+side*12,52),(70+side*11,69),(70+side*9,86)]
            m.poly(pts+[(70,86),(70,44)],'ffffdf' if lit else 'c6b98a')
        m.oval((60,43,80,61),'ffffed' if lit else 'b9b593')
        for x0 in [22,118]:
            m.line([(x0,124),(x0,6)],shadow,2.35)
        m.line([(17,122),(125,122)],shadow,1.8)
        m.line([(70,44),(70,4)],shadow,1.81)
    p.fill((0,0,12,128),white)
    p.line([(25,49),(41,28)],'fff3b9' if lit else 'adc8d1',3.2)
    p.line([(28,60),(55,25)],'ffe49a' if lit else '91afbf',1.13)
    if lit:
        a.fill((0,0,12,128),'000000')
        p.light=a
    return p

def head(lit=True,far=False):
    m=Mesh(ao=.052,rough=.472,metal=.091,paint=glasspaint(lit),glow=(1.,.89,.672) if lit else None)
    # Four tapered panes, with each actual corner picked out by a metal bead.
    rings=[(.056,0,iron),(.067,.061,bronze),(.141,.111,enamel),(.14,.148,weather),
           (.191,.519,iron),(.225,.529,bronze),(.235,.558,weather),(.086,.678,enamel),(.048,.72,iron)]
    if far:rings=[rings[i] for i in [0,3,4,6,8]]
    near=[]
    for rad,y,c in rings:near.append([V(x,y,z) for x,z in rect(rad*2,rad*2)])
    for j,(A,B) in enumerate(zip(near,near[1:])):
        r,y,c=rings[j]
        u,v,d=rings[j+1]
        for i in range(4):
            k=(i+1)%4
            a,b,g,h=A[i],A[k],B[k],B[i]
            N=(a+b+g+h)*V(.25,0,.25)
            if v-y>.3:
                m.face([a,b,g,h],white,N,uv=uvbox(16,3,108,123))
                if not far:
                    m.beam(a,h,.019,.023,iron,ref=Y,skip='Zz')
            else:m.face([a,b,g,h],[c,c,d,d],N)
    m.face(near[0],iron,-Y)
    if far:
        m.face(near[-1],brass,Y)
        return m
    # Vented cap and a short acorn finial.
    m.face(near[-1],iron,Y)
    m.lathe(O,[(.064,.706,bronze),(.062,.761,weather),(.082,.767,'705039'),
               (.06,.784,enamel),(.019,.791,brass),(.038,.826,gold),(.022,.867,brass),(0,.893,bronze)],7,brass,caps=False,smooth=True)
    for j in range(7):
        N=rot(j*360/7+180/7)@X
        m.plane(V(0,.738,0)+N*.0585,.021,.031,pitch,N)
    return m

def standard(far=False):
    m=Mesh(ao=.063,rough=.571,metal=.241)
    full=[(.166,0,pitch),(.166,.053,iron),(.131,.109,enamel),(.117,.121,brass),
        (.116,.174,enamel),(.103,.636,'28403f'),(.112,.684,weather),(.083,.727,iron),
        (.098,.774,brass),(.086,.812,bronze),(.074,.859,'294644'),
        (.056,2.39,enamel),(.066,2.424,weather),(.052,2.481,iron),
        (.05,2.685,iron),(.076,2.729,bronze),(.089,2.76,brass),(.082,2.80,iron)]
    m.lathe(O,[full[i] for i in (0,2,6,10,14,17)] if far else full,6 if far else 9,enamel,caps=(False,True),smooth=True)
    # A pair of ladder rests with turned brass buttons.
    m.cylinder((-.38,2.585,0),(.38,2.585,0),.027,enamel,5 if far else 7,caps=far)
    if not far:
        for s in (-1,1):
            m.lathe(V(.38*s,2.585,0),[(.038,-.022,bronze),(.038,.006,brass),(.02,.022,gold)],6,gold,axis=X*s,caps=(False,True))
        for j in range(9):
            n=rot(j*40)@X
            a=n*.114+Y*.171;b=n*.101+Y*.655
            u=np.cross(Y,n)*.028
            m.face([a-u,a+n*.015,b+n*.017,b-u],'3f5952',n)
            m.face([a+n*.015,a+u,b+u,b+n*.017],'243d40',n)
    return m

def shoe():
    m=Mesh(ao=.063,rough=.613,metal=.246,both=True)
    m.box((0,-.224,.028),(.127,.543,.056),enamel,skip='z')
    m.box((0,-.065,.28),(.052,.051,.466),iron,skip='z')
    m.beam((0,-.435,.051),(0,-.079,.479),.042,.034,weather,ref=X,skip='Zz')
    curl(m,[(.052,-.372),(.075,-.267)]+coil(.169,-.203,.091,pi,-tau,13),.016,iron)
    curl(m,[(.083,-.414),(.236,-.284)]+coil(.323,-.353,.096,2.151,-tau,11),.015,enamel)
    m.lathe(V(0,0,.452),[(.039,-.111,bronze),(.078,-.046,enamel),(.098,-.031,brass),(.098,0,'3c403e')],8,iron)
    for y in (.011,-.459):
        m.cylinder((0,y,.056),(0,y,.07),.017,brass,6,caps=(False,True))
    return m

def make(add):
    add('mantle','Four-pane gas lantern','Lighting','lamp lantern street gas mantle glass gold cast finial night emissive pier',
        'Tapered panes around an incandescent mantle. Set the light source just outside the glass, 34 cm above the heel. No light object is included.',
        head,(31,9),base=('lit','Lit'),states=[('out','Out','A cold mantle behind blue glass.',lambda:head(False)),
            ('distant','Distant light','Only the tapered casing, glass and lip remain.',lambda:head(True,True)),
            ('distant-out','Distant unlit','Blue panes and a simple casing.',lambda:head(False,True))])
    add('ladder-standard','Cast-iron lamp standard','Lighting','lamp post gas ladder pillar iron light street pole',
        'A fluted cast base and a brass button on either end of the ladder bar. The head seats at Y 2.8.',
        standard,(-37,12),states=[('distant','Distant','Six-sided shaft and a plain crossbar.',lambda:standard(True))])
    add('lantern-shoe','Iron lantern bracket','Hardware','wall scroll wrought iron lamp bracket lantern shoe projection',
        'A square backplate for a wall light. The seat is 45.2 cm forward of the wall at pivot height.',shoe,(68,19))
    add('streetlight','Street lamp with ladder bar','Lighting','street gas lamppost lamp standing night lantern terrace pedestrian pavement',
        'A four-pane lantern on a fluted post. Use the outer edge of the pavement for the base.',
        [part('ladder-standard'),part('mantle',0,2.8,0)],(25,8))
    add('wall-light','Wall-mounted gas lamp','Lighting','lamplight wall lamp lantern sconce iron sign alley',
        'A small gas lantern on a scroll bracket. Set the pivot at the height of the lantern seat.',
        [part('lantern-shoe'),part('mantle',0,0,.452,0,.795)],(54,11))
