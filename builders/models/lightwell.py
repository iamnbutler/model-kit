"""Six-over-six street sashes. Three rooms and a distant frame on a 256² sheet."""
from mesh import *
from colors import *
from mortar import grit,paste,white
from plaster import enamel_strip,field
from build import part
from projectors import panel
from PIL import ImageFilter
import random

def glazed_room(style=0):
    w,h=76,149
    # The window has no see-through or sorting cost. Work at 3x and resolve
    # the painting once. The background light mask excludes the glazing bars.
    p=Paint(w,h,ss=4)
    q=random.Random(1313+style)
    r=q.uniform
    lit=style==0
    skyblue=style==1
    p.grad((0,0,w,h),'85523d' if lit else '54788c' if skyblue else '342d39','ffbd68' if lit else '203843')
    if skyblue:
        # Reflected rooftops, uneven slates and a wedge of cloud.
        for i in range(16):
            u=r(-10,64);v=r(8,54)
            a=r(3,13)
            p.oval((u-a,v-a*.16,u+a,v+.3*a),q.choice(['658998','6e929e','6f8794']))
        for i in range(4):
            x=i*24-8
            y=r(54,80)
            p.poly([(x-4,y+24),(x+10,y),(x+23,y+24),(x+27,159),(x-8,156)],'263544' if i%2 else '2d3845')
            p.fill((x+3,y+3,x+6,y+13),'2e3947')
            for a in (x+2,x+12):
                for b in [y+33,y+55]:
                    p.fill((a,b,a+4,b+11),q.choice(['182d39','372e34','38404b']))
    else:
        # Slanted rear wall, picture rails and the return shadow.
        p.poly([(0,13),(46,27),(76,21),(76,0),(0,0)],'79402f' if lit else '483b3e')
        for t,c in [(0,'4c302a'),(2,'e59757'),(3,'ac5c35')]:
            p.line([(0,14+t),(46,28+t),(76,22+t)],c if lit else '242633',1.3)
        if lit:
            p.line([(39,-1),(39,34)],earth,.9)
            p.oval((35,33,43,37),'895433')
            p.poly([(36,35),(42,35),(50,43),(28,43)],'89462b')
            p.oval((28,41,50,46),warm)
            p.oval((33,42,45,48),ivory)
            p.fill((9,53,21,75),'956037')
            p.fill((10,54,20,73),'593835')
            p.fill((11,55,19,72),'d99653')
            p.oval((12,60,18,68),'a46139')
            p.line([(4,96),(76,88)],'885030',2.3)
            p.line([(4,94),(76,86)],'e19e55',.8)
            p.grad((43,90,76,149),'844328','773824')
            p.fill((46,94,73,130),'a66136')
    if style!=1:
        goldcurtain=('7d4433','d48749','d99d62') if lit else ('354550','667b7d','a3ada1')
        for sign in (-1,1):
            def curtain(u,y):
                k=31 if not lit else 16
                loose=1.32 if not lit and sign<0 else 1
                d=(k*(1-.47*sin(min(1,y/h)*2.25))+.045*max(0,y-91)**1.18)*loose
                x=d*u+1.13*sin(y*.037)*u
                return (x if sign<0 else 76-x,y)
            for i in range(21):
                u=(21-i)/21
                ps=[curtain(u,y) for y in range(0,153,5)]+[curtain(0,153),curtain(0,0)]
                p.poly(ps,blend(goldcurtain[0],goldcurtain[1],.47+.47*sin(u*22)))
            for u in [1,.94,.41]:
                p.line([curtain(u,y) for y in range(0,157,5)],goldcurtain[2],.92)
            p.line([curtain(0,98),curtain(1.07,96)],'6d4533',1.94)
            p.line([curtain(0,97),curtain(1.07,95)],gold,1)
            for j in range(3):p.oval((*curtain(.92,97+2*j),*curtain(.92,97+2*j)),brass)
    # Geranium silhouettes and earthenware, drawn behind the lower sash.
    if lit or skyblue:
        x=52 if lit else 21
        y=128 if lit else 124
        for i in range(13):
            a=r(-1.15,1.15);k=r(12,31)
            u=x+sin(a)*k*.79;v=y-cos(a)*k
            p.line([(x-1,y+6),((x+u)*.5-1,y-6),(u,v)],'413322' if lit else '243534',.58)
            c=q.choice(['574127','352e24','703e26']) if lit else q.choice(['263834','344435','264434'])
            for j in range(3):
                size=r(1.2,3.3)
                dx=r(-1,1)
                p.oval((u-size+dx,v-size+j,u+size+dx,v+size+j),c)
            if i%4==0:
                for j in range(6):
                    dx=r(-2,2);dy=r(-.6,1.5)
                    p.oval((u+dx-1,v+dy-5,u+dx+1.3,v+dy-2.97),'b34331')
        p.poly([(x-9,y),(x+9,y),(x+6,y+17),(x-6,y+17)],'55302a')
        p.fill((x-10,y-1,x+10,y+3),'76352b')
        p.line([(x-9,y),(x+9,y)],copper,.89)
        x=21 if lit else 52
        p.oval((x-6,132,x+6,145),'764133' if lit else '504e44')
        p.fill((x-3,128,x+3,136),'7d4b2e' if lit else '5d5342')
        p.line([(x-4,128),(x+4,128)],'ac763d',1.37)
        p.line([(x-4,136),(x-3,133),(x-2,128)],'ffc67a' if lit else 'a39e79',.96)
    p.fill((0,145,76,149),'563732' if lit else '192b35')
    img=p.im.resize((w,h),Image.Resampling.LANCZOS)
    pix=np.array(img).astype(float)
    y,x=np.mgrid[0:h,0:w]
    z=field(h,w,np.random.default_rng(48+style))
    glow=np.exp(-((x-39)/19)**2-((y-45)/23)**2)
    glass=np.clip(.052+z*.031+.067*((x+.43*y)%41<7),0,.21)
    if lit:
        pix+=glow[:,:,None]*rgb('da9958')
        pix+=np.exp(-((x-29)/28)**2-((y-103)/51)**2)[:,:,None]*rgb('593311')
    pix+=(rgb('adc7cf')-pix)*glass[:,:,None]
    pix*=np.clip(.806+.061*z+.13*np.sin(pi*x/w)+.049*np.sin(pi*y/h),.54,1.16)[:,:,None]
    return Image.fromarray(np.clip(pix,0,255).astype('uint8'))

@lru_cache(None)
def roompaint():
    p=Paint(256,256)
    p.light=Paint(256,256,ss=1,bg='000000')
    for j in range(3):
        a=13+82*j
        room=glazed_room(j)
        paste(p,room,a,9,pad=2)
        if j==0:
            z=np.array(room,dtype=float)
            light=Image.fromarray(np.clip((z-26)*1.17,0,255).astype('uint8'))
            paste(p.light,light,a,9,pad=2)
        # Add painted bars, shadow and putty for the simplified state.
        for x in (0,25.3,50.67,76):
            for d,c,b in [(-.54,'ab945c',.51),(.5,'283f3c',1.27)]:
                p.line([(a+x+d,9),(a+x+d,158)],c,b)
            if j==0:p.light.line([(a+x,9),(a+x,158)],'000000',1.4)
        for y in (0,37.25,74.5,111.75,149):
            line=2.7 if y==74.5 else 1.26
            p.line([(a,9+y),(a+76,9+y)],'253e3c',line)
            p.line([(a,9+y+line*.5),(a+76,9+y+line*.5)],'ab945c',.46)
            if j==0:p.light.line([(a,9+y),(a+76,9+y)],'000000',line)
    grit(p,(3,164,250,45),('94816e','d5bc95'),717)
    enamel_strip(p,2,212,251,41,'163339','31584f','8f9e7a',random.Random(81))
    return p

def sash(style=0,far=False):
    m=Mesh(ao=.048 if not far else .105,rough=.528,paint=roompaint(),glow=(1.,.92,.77))
    uv=uvbox(13+82*style,9,76,149)
    w=.952;h=1.7
    y=1.01
    def timber(x,v,z,a,b,d,skip='z',tint=white):
        k=uvbox(6,215,239,35)
        if a<b:k=k[1:]+k[:1]
        m.box((x,v,z),(a,b,d),spruce,skip=skip,uvs={'Z':k},tones={'Z':tint})
    # All windows use the back of the frame as wall pivot. No glass blending.
    m.plane(V(0,y,.021),w,h,white,Z,X,uv)
    if far:
        for s in (-1,1):
            m.plane(V(.514*s,y,.021),.076,h,'315248',Z,X)
            m.plane(V(0,y+s*.887,.021),1.134,.074,'30443e',Z,X)
        m.box((0,.086,.061),(1.271,.132,.122),white,skip='zy',uvs={'Z':uvbox(4,166,241,33)},tones={'X':'b99e77','x':'b59b79','Y':'cdaf93'})
        return m
    for s in (-1,1):
        timber(.511*s,y,.062,.07,h,.124,'zyY')
        timber(.558*s,y,.037,.024,h,.074,'zyY')
        if s==1:timber(0,1.906,.066,1.14,.092,.132)
        else:timber(0,.148,.066,1.14,.024,.132)
        timber(s*.15659,y,.042,.016,h,.042,'zyY')
    for dy in (-.425,0,.425):
        a=abs(dy)<.1
        timber(0,y+dy,.055,.952,.047 if a else .018,.072 if a else .047,'zxX')
    # A projecting stone drip with two corbels and a plain top lintel.
    for u,v,w,h,d in [(0,.068,1.34,.136,.226),(0,1.999,1.274,.094,.165),(0,2.065,1.332,.038,.19),
                       (-.404,-.061,.135,.122,.143),(.404,-.061,.135,.122,.143)]:
        uv=uvbox(6,166,237 if not u else 57,38)
        m.box((u,v,d/2),(w,h,d),'b69c7d',uvs={'Z':uv},tones={'Z':white,'Y':'d8bd93'},skip='z')
    return m

def sash_far(style):
    m=panel(sash(style),(-.57,.136,.57,1.952),(64,96),'2c4442',z=.033)
    base=m.paint.image().convert('RGB')
    base.paste('white',(0,0,3,3))
    m.paint.pixels=base.quantize(160,dither=Image.Dither.NONE)
    if hasattr(m.paint,'light'):
        li=m.paint.light.image().convert('RGB')
        li.paste('black',(0,0,3,3))
        m.paint.light.pixels=li.quantize(128,dither=Image.Dither.NONE)
    for y,b,w,h in [(.067, 'b29a7c',1.34,.138),(2.018,'c6aa89',1.274,.132)]:
        m.plane(V(0,y,.033),w,h,b,Z,X,[(1,1)]*4)
    return m

def make(add):
    add('street-sash','Sash with a geranium','Architecture','terrace window curtain reflection facade exterior day dusk night light lamp emissive stone',
        'A lamp behind drawn-back curtains, a pot and a jug. Mount the sill at wall height with its back at Z zero. An opaque painted room works on solid house shells.',
        sash,(26,12),base=('lamp','Lamplit room'),states=[
            ('day','Daylight','Blue reflections of the opposite roofs.',lambda:sash(1)),
            ('quiet','Curtains','A dark room with the curtains nearly closed.',lambda:sash(2)),
            ('distant','Distant lights','The same lamp, bars and shade painted on one panel.',lambda:sash_far(0)),
            ('distant-day','Distant daylight','A compressed frame with sky reflections.',lambda:sash_far(1))])
