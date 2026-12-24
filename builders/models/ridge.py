"""A pair of weathered pitches sharing one slate sheet. Front eaves datum."""
from mesh import *
from colors import *
from mortar import paste,render,coursework,grit,white
from plaster import field
from finish import Pixels
from build import part
import random

half=3.237
run=4.24
slope=.625
deck=.184
ridge=deck+run*slope
overhang=.291
def rooftiles(red=False):
    w,h=360,424
    cols,rows=14,33
    q=random.Random(291 if red else 891)
    r=q.uniform
    p=Paint(w+80,h+36,ss=3,bg='342c35')
    colors=['804136','aa573c','9e4535','aa523a','cc6e43','9a4636'] if red else ['485568','505968','555568','54636c','6a676e','51545e']
    for j in range(rows+1):
        # Bobbed lower corners break up long lines on the ridge and eaves.
        y=18+j*h/rows
        for i in range(cols+2):
            x=40+(i-1-.5*(j%2))*w/cols
            a=x+w/cols
            c=tint(q.choice(colors),r(.91,1.077))
            left=x+r(.43,.91)
            right=a-r(.34,.82)
            tail=y+r(1.1,2.31)
            top=y-h/rows+r(2.45,3.19)
            b=r(.95,3.18);u=r(.97,3.07)
            ps=[(left,top),(right,top),(right,tail-r(.31,1.3)),
                 (right-u,tail+r(-.54,.41)),(left+b,tail),(left,tail-r(.97,1.56))]
            p.poly(ps,c)
            p.line(ps[:2],tint(c,.46),1.3)
            p.line(ps[3:],tint(c,1.21),.68)
            p.line(ps[1:3],tint(c,.677),.74)
            for _ in range(q.randrange(4,15)):
                x0=r(left+.36,right-.87);y0=r(top+.71,tail-1.15)
                p.line([(x0,y0),(min(right-.35,x0+r(1.3,6.3)),y0+r(-.58,.41))],tint(c,r(.79,1.24)),r(.25,.8))
            if q.random()<.064:
                p.line([(left+2,tail-.19),(left+r(1.1,3.8),tail-3),(left+r(1.6,3.59),tail-5)],tint(c,.64),.61)
    s=p.scale
    im=p.im.crop((40*s,20*s,(40+w)*s,(20+h)*s)).resize((w,h),Image.Resampling.LANCZOS)
    pix=np.array(im,dtype=float)
    rng=np.random.default_rng(432)
    a=field(h,w,rng);b=field(h,w,rng)
    lichen=np.clip((a-1.83)*.666,0,.931)
    pix*=np.clip(1+b*.072,.7,1.25)[:,:,None]
    pix+=(rgb('958952')-pix)*lichen[:,:,None]
    return Image.fromarray(np.rint(pix).clip(0,255).astype('uint8'))

@lru_cache(None)
def pitchpaint(red):
    p=Paint(512,512,ss=2)
    paste(p,rooftiles(red),14,14)
    paste(p,render(125,242,971),382,8)
    grit(p,(382,255,128,251),('8d7663','dbc093'))
    # Curved interlocking ridge tiles and weathered lead half rounds.
    for y,c in [(445,'99513d' if red else '635454'),(479,'46515a')]:
        p.grad((6,y,373,y+29),tint(c,1.4),tint(c,.67))
        for x in np.linspace(6,373,18):
            for u,w,t in [(-1,1.9,.63),(.8,1.3,1.32)]:
                p.line([(x+u,y),(x+u,y+29)],tint(c,t),w)
    return p

def roof(red=False,far=False):
    m=Mesh(paint=pitchpaint(red),ao=.178,rough=.713)
    w=half
    def span(y,z,side=1):
        p=V(0,y,-run+side*z)
        return p-X*w,p+X*w
    def fly(i,j,c,out=None,uv=None):
        m.face([i[0],i[1],j[1],j[0]],c,out,uv)
    for s in (-1,1):
        # Gable end texture broken over the full width for scale.
        B=V(w*s,0,-run)
        for t in (-1,1):
            a=B+Z*t*run
            m.face([a,B,B+Y*(ridge-.103),a+Y*(deck-.103)],white,X*s,
                   [(382,250),(506,250),(506,8),(382,243)])
        r=run+overhang
        y=ridge-slope*r
        for j in range(2):
            p=V((j-1)*w,y,-run+s*r)
            e=p+Z*(-s*r)+Y*(ridge-y)
            uvs=uvbox(14,14,360,424)
            if j%2:uvs=[uvs[t] for t in (1,0,3,2)]
            m.face([p,p+X*w,e+X*w,e],white,Y,uvs)
        base=span(y-.103,r,s)
        edge=span(y,r,s)
        fly(base,edge,'6d493a',Z*s)
        fly(base,span(deck-.103,run,s),'4d3935',-Y)
        for k in range(2):
            m.face([edge[k],base[k],span(ridge-.103,0)[k],span(ridge,0)[k]],'51444a',X*(2*k-1))
        if far:continue
        # Rolled edges on a hollow zinc half round. Shade the channel itself.
        outline=[(.004,-.054),(.016,-.109),(.074,-.143),(.126,-.117),(.145,-.057),(.153,-.057),
                 (.134,-.123),(.074,-.155),(.009,-.116),(-.004,-.056)]
        for i,((z,a),(v,b)) in enumerate(zip(outline,outline[1:])):
            n=(a-b)*s*Z+(v-z)*Y
            fly(span(y+a,r+z,s),span(y+b,r+v,s),'4b4550' if i<4 else 'd8deef',n,
                None if i<4 else uvbox(8,480+4*(i-4),363,4))
        for k in (-1,1):
            m.face([V(w*k,y+a,-run+(r+z)*s) for z,a in outline[:5]],iron,X*k)
        fly(span(y-.046,r,s),span(y-.054,r+.004,s),iron,Z*s+Y)
        # Paired little brackets, tucked under the verge.
        for k in (-1,1):
            p=V(k*(w-.082),y-.119,-run+(r+.012)*s)
            m.beam(p-V(0,-.079,s*.094),p+V(0,-.019,.052*s),.13,.037,iron,ref=X)
    crest=[(-.131,ridge-.131*slope),(-.083,ridge+.026),(0,ridge+.061),(.083,ridge+.026),(.131,ridge-.131*slope)]
    for i,((z,a),(v,b)) in enumerate(zip(crest,crest[1:])):
        fly((span(a,z)[0]-.0015*X,span(a,z)[1]+.0015*X),(span(b,v)[0]-.0015*X,span(b,v)[1]+.0015*X),white,Y,uvbox(8,446+abs(i-1.5)*8,363,7))
    for k in (-1,1):
        m.face([V((w+.0015)*k,a,-run+z) for z,a in crest],brick if red else '66555a',X*k)
        if far:continue
        for t in (-1,1):
            a=V(k*(w-.075),ridge+.012,-run+.028*t)
            b=V(a[0],deck+.012-overhang*slope,-run+(run+overhang)*t)
            m.beam(a,b,.131,.087,'b29d85',ref=X,skip='z')
    if far:
        m.paint=Pixels(pitchpaint(red).image().convert('RGB').resize((128,128),Image.Resampling.LANCZOS).quantize(112,dither=Image.Dither.NONE))
        for f in m.faces:f[2][:]*=.25
    return m

@lru_cache(None)
def stacksheet():
    p=Paint(128,128)
    paste(p,coursework(110,112,23,10,['a6553a','984f3d','905041','ad5839'],'b59275',832,bond=True),14,12)
    return p
def stack(far=False):
    m=Mesh(paint=stacksheet(),ao=.16,rough=.782)
    # Fit directly over a roof ridge with 5:8 gables. The open flue throat
    # is modelled down to a dark falloff but does not perforate the building.
    for k in (-1,1):
        x=V(.446*k,0,0)
        y=V(0,.94,.284*k)
        b=V(0,-slope*.284,.284*k)
        m.face([b-X*.446,b+X*.446,y+X*.446,y-X*.446],white,Z*k,uvbox(15,14,106,108))
        exact=[(-.284,-slope*.284),(-.131,-.131*slope),(-.083,.026),(0,.061),(.083,.026),(.131,-.131*slope),(.284,-slope*.284)]
        profile=exact if far else [exact[0],(0,.14),exact[-1]]
        for (a,base),(d,tail) in zip(profile,profile[1:]):
            hi=54+134*a
            lo=54+134*d
            m.face([x+Z*a+Y*base,x+Z*d+Y*tail,x+Z*d+Y*.94,x+Z*a+Y*.94],white,X*k,
                   [(hi,98-85*base),(lo,98-85*tail),(lo,18),(hi,18)])
        if not far:
            m.box((0,.023,.289*k),(.929,.364,.034),'48505a',skip='z' if k==1 else 'Z')
            # Fold side flashing to the pitch, including the ridge cover.
            x0=V(.464*k,0,0)
            pts=[x0+V(0,h,z) for z,h in [(-.305,-slope*.305),(-.131,-.131*slope),(-.083,.026),(0,.061),(.083,.026),(.131,-.131*slope),(.305,-slope*.305)]]
            for a,b in zip(pts,pts[1:]):
                m.face([a,b,b+Y*(.205-b[1]),a+Y*(.205-a[1])],'4e5457',X*k)
            m.box((.454*k,.202,0),(.022,.012,.605),'74747a')
    m.box((0,.959,0),(.981,.113,.679),'a98b6b')
    if not far:m.box((0,.872,0),(.932,.054,.621),'653b32',skip='Y')
    for j,x in enumerate([-.211,.211]):
        y=1.0155
        d=.656 if not j else .492
        p=[(.176,0,brick),(.114,d,'8d5243')] if far else [
            (.172,0,'76423a'),(.181,.069,'bd6d48'),(.14,.127,'9c543d'),(.124,d-.099,'b25c3e'),
            (.15,d-.078,'ce7952'),(.149,d,'884538'),(.098,d,'6b3d35'),(.092,d-.163,'211e27')]
        m.lathe(V(x,y,0),p,6 if far else 8,brick,smooth=True,caps=(False,far))
        if not far:
            m.face([V(x+u*.092,y+d-.163,v*.092) for u,v in circle(8)],pitch,Y)
    return m
def make(add):
    add('ridge-roof','Slate roof with half-round gutters','Architecture','eaves slate roof gable facade terrace clay pantile gutter tiles',
        'A 6.48 m terrace pitch with a ridge at Z −4.24 and Y 2.834. Align its front edge datum with the wall plate. Oversailing gutters on both eaves.',
        roof,(36,26),base=('slate','Blue slate'),states=[
            ('red','Red clay','Lichen on a mixed firing of red tiles, with a matching ridge.',lambda:roof(True)),
            ('distant','Distant slate','Retains the two gables and ridge with a smaller tile map.',lambda:roof(far=True)),
            ('clay-far','Distant red clay','Smaller red tiles without gutters.',lambda:roof(True,True))])
    add('paired-flue','Pair of chimney pots','Architecture','terracotta brick chimney pot fireplace flue stack roof',
        'Two hollow, unequal pots and zinc flashing. Centre the base on a 5 in 8 roof ridge.',stack,(29,20),
        states=[('distant','Distant','Simplified silhouette for the roof line.',lambda:stack(True))])
    add('slate-ridge','Slated roof with twin stacks','Architecture','terrace roof slate assembly chimney street skyline',
        'Two independent brick stacks line up on a six-metre terrace roof.',
        [part('ridge-roof'),part('paired-flue',-2.58,ridge,-run),part('paired-flue',2.58,ridge,-run,180)],(-39,21))
