"""A painted display-case backboard. No meshes for the stock behind the front row.
Lighting and albedo share texel positions but are independently painted.
"""
from mesh import *
from colors import *
from plaster import field
from surfaces import board
from mortar import white
from build import part
from projectors import panel
import random
from PIL import ImageFilter

def pitcher(p,x,y,h,base,rng,form=0):
    w=h*rng.uniform(.25,.392)
    a=base
    b=tint(base,.49)
    d=blend(a,'ffe4a2',.94)
    # Throw the profile round an axis in the painting, with a glaze break
    # at the return and a dry foot. Perspective does not reveal flat copies.
    if form%3==0:
        rows=[(0,.62),(.08,.65),(.19,.58),(.24,.5),(.35,.79),(.51,.99),(.74,.94),(.88,.7),(.94,.53),(1,.546)]
    elif form%3==1:
        rows=[(0,.38),(.061,.36),(.076,.21),(.156,.21),(.21,.667),(.235,.746),(.303,.74),(.35,1),(.432,1.072),(.72,.951),(.955,.75),(1,.74)]
    else:
        rows=[(0,.536),(.04,.558),(.082,.474),(.31,.3),(.492,.69),(.59,1),(.712,.964),(.9,.59),(.95,.42),(1,.452)]
    if form%3==0:
        s=rng.choice([-1,1])
        pts=[(x+s*u*w,y-h+v*h) for u,v in ((.55,.132),(.926,.081),(1.287,.12),(1.45,.224),(1.344,.361),(.869,.54))]
        p.line(pts,b,w*.34)
        p.line([(u-.34,v-.7) for u,v in pts],a,w*.248)
        p.line([(u-.35,v-1.1) for u,v in pts[:4]],d,w*.08)
    p.oval((x-w*.901,y-h*.047,x+w*1.467,y+h*.022),tint(b,.81))
    def side(t,sg=1):
        return [(x+sg*w*r*t,y-h+u*h) for u,r in rows]
    p.poly(side(1)+side(1,-1)[::-1],b)
    for j in range(12):
        t=1-(j+.5)/6
        c=blend(b,a,cos((t+.145)*pi*.43)*.9+.12)
        p.poly(side(t)+side(max(-.996,t-1/6))[::-1],c)
    u=rows[0][1]*w
    p.oval((x-u,y-h-.7,x+u,y-h+.7),d)
    p.oval((x-u*.81,y-h-.62,x+u*.8,y-h+.17),b)
    for j in ([.87,.905,.12] if form%3 else [.352,.39,.9]):
        r=np.interp(j,*np.array(rows).T)*w
        cy=y-h*(1-j)
        p.line([(x+v*r,cy+(1-v*v)*.61) for v in np.linspace(-1,1,9)],'5e4934' if j<.9 else d,.973 if j<.9 else .47)
    for k in [2,4,5]:
        t=side(.397,-1)[k:k+2]
        if k==4:
            p.line(t,d,max(.5,.114*w))
            p.line([(u-2,v) for u,v in t],d,.41)
        else:p.line(t,d,.68)

def plate(p,x,y,r,c,seed):
    v=y-r
    for q,k in [(1.07,'482936'),(1,'ffd88a'),(.941,c),(.88,'87513a'),(.829,c),(.671,tint(c,.716)),(.571,c)]:
        p.oval((x-r*q,v-r*q,x+r*q,v+r*q),k)
    for j in range(5+seed%4):
        a=tau*j/(5+seed%4)
        u=x+r*.36*cos(a)
        w=v+r*.36*sin(a)
        p.line([(x,v),(u,w)],tint(blue,.64),.88)
        p.oval((u-1.7,w-1.9,u+1.7,w+1.9),cobalt)
    p.oval((x-1.41,v-1.41,x+1.42,v+1.42),gold)

def bread(p,x,y,w,c,rng):
    h=w*rng.uniform(.372,.546)
    p.oval((x-w*.62,y-1.42,x+w*.65,y+1.32),'52342c')
    p.oval((x-w*.5,y-h,x+w*.5,y),tint(c,.635))
    p.oval((x-w*.478,y-h,x+w*.391,y-2),c)
    for j in np.linspace(-.26,.23,3):
        u=x+j*w
        p.line([(u-2,y-h*.84),(u+1,y-h*.59),(u+2,y-h*.36)],tint(c,.656),2.1)
        p.line([(u-2.7,y-h*.84),(u,y-h*.59),(u+1.3,y-h*.36)],cream,1)
    for i in range(14):
        u=x+rng.uniform(-.36,.36)*w
        v=y-h*rng.uniform(.34,.8)
        p.line([(u,v),(u+.57,v+.13)],tint(c,1.21),.551)

def cupboard(style=0):
    w,h=512,256
    rng=random.Random(849+style)
    r=rng.uniform
    p=Paint(w,h,ss=3,bg='40232b')
    for i in range(16):board(p,(21,5+i*15,480,15),rng.choice(['663528','7c4331','653826','774731']),rng,1)
    for x in [24,139,256,378,498]:
        p.grad((x-6,6,x+6,250),'66321f','583429')
        for j,c in [(-5,'3f2732'),(-2,'a97043'),(4,'ac6c3b'),(5,'482d27')]:
            p.line([(x+j,5),(x+j,250)],c,1.17)
    colors=['f8d399','e19f53','729184','ae6a44','eab773','e2cd9e','629b91']
    for row,y in enumerate([57,117,177,237]):
        for j,(a,b) in enumerate([(33,131),(147,249),(263,370),(387,490)]):
            x=a+1
            if style==0 and (j+row)%3==1:
                for z in (a+23,a+71):plate(p,z,y,21.96,'e9c084' if j%2 else 'f8e3b1',j+5*row)
                for i in range(4):
                    u=a+12+i*21
                    pitcher(p,u,y,r(11,17),'e4bf8a',rng,0)
            elif not style or row==0:
                while x+17<b:
                    length=min(r(20,47),b-x)
                    scale=r(.63,1.06)
                    tall=length*scale
                    pitcher(p,x+tall*.46,y,tall,rng.choice(colors),rng,rng.randrange(3))
                    x+=tall*.86+2
            else:
                while x+19<b:
                    l=min(r(24,45),b-x)
                    for i in range(rng.randint(1,2))[::-1]:bread(p,x+l*.5,y-l*.284*i,l,'cd7731',rng)
                    x+=l+2
        board(p,(19,y,484,8),'a26238',rng,2)
        p.line([(18,y+8),(505,y+8)],'352029',2.1)
        p.line([(18,y),(505,y)],'f3b768',1)
    # A pair of pendant lights with a warm cone on the stock.
    for x in [175,428]:
        p.line([(x,6),(x,38)],'332732',1.7)
        p.oval((x-6,34,x+6,40),brass)
        p.poly([(x-5,37),(x+5,37),(x+13,48),(x-13,48)],'494b3e')
        p.oval((x-12.72,46,x+12.72,51),'ffc557')
        p.oval((x-6.2,46,x+6.2,56),ivory)
    im=p.im.resize((w,h),Image.Resampling.LANCZOS)
    y,x=np.mgrid[0:h,0:w]
    z=field(h,w,np.random.default_rng(5))
    glow=np.zeros_like(x,dtype=float)
    for u in (175,428):
        glow+=.48*np.exp(-((x-u)/34)**2-((y-49)/34)**2)
        glow+=.47*np.exp(-((x-u)/84)**2-((y-142)/101)**2)
        glow+=.43*np.exp(-((x-u)/11)**2-((y-52)/8.5)**2)
    k=(1-.26*(2*x/w-1)**4-.26*(2*y/h-1)**4+z*.026)[:,:,None]
    col=np.asarray(im)*k
    col+=glow[:,:,None]*rgb('723914')
    cmap=Image.fromarray(np.rint(col).clip(0,255).astype('uint8'))
    em=np.clip(np.sqrt(col.clip(0,255)/255)*255-(1-glow[:,:,None])*83,0,255)
    mask=Image.fromarray(em.astype('uint8')).filter(ImageFilter.GaussianBlur(.79))
    # Reserve the same neutral texel as in the joinery sheet.
    cmap.paste((255,255,255),(0,0,16,16))
    mask.paste((0,0,0),(0,0,16,16))
    out=Paint(w,h,ss=1)
    out.im=cmap
    out.light=Paint(256,128,ss=1,bg='000000')
    out.light.im=mask.resize((256,128),Image.Resampling.LANCZOS)
    return out

def case(style=0):
    # The sheet can be removed from the assembly without leaving a hole.
    m=Mesh(paint=cupboard(style),rough=.808,glow=(.767,.58,.37),ao=.068)
    m.box((0,.904,-.051),(4.08,1.808,.102),walnut,uvs={'Z':uvbox(21,7,478,239)},tones={'Z':white})
    for k in (-1,1):
        m.box((2.014*k,.9025,.33),(.05,1.805,.66),cedar,skip='zy')
        m.box((k*2.005,.901,.292),(.065,1.802,.02),oak,skip='zy')
    m.box((0,-.048,.100),(4.08,.096,.404),walnut,skip='Z')
    m.box((0,1.831,.207),(4.08,.046,.618),'70412f')
    return m

def simpler():
    return panel(case(),(-2.04,0,2.04,1.81),(192,96))
def make(add):
    add('lit-stock','Backboard with lit shelves','Architecture','display shop backdrop pottery bakery facade window interior emissive light illusion bread',
        'Painted stock for a shallow shop display. Set it behind a row of real stock to give depth without filling the room. Centred at the base of the painting.',
        case,(20,11),base=('pots','Pottery'),states=[('bread','Bread','A baker’s shelves with bread and stoneware.',lambda:case(1)),
         ('distant','Distant','Stock on one panel for distant shops.',simpler)])
