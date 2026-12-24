"""One exterior painter's sheet shared by a street of small houses.
Six panels occupy 160 by 164 texels each. In world units the vertical
rule is a 2.928 m storey. Keep five texels of travel beyond every join.
The tile field is our own half-round course in the next row. CC0."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from functools import lru_cache
from scipy.ndimage import gaussian_filter
from redcourse import colour as fired
from math import cos,sin,pi
S=4
COLS=(6,176,346)
ROWS=(6,180)
W=160
H=164
WHITE=(493,497)
ROOF=(6,356,448,150)
PLINTH=(465,355,40,117)
# Indices of masonry, with a registered route through each reveal.
GATE,SEA,PORTHOLE,LOFT,PALE,SAGE=range(6)
def sheet(i):return COLS[i%3],ROWS[i//3]
def tone(k,a=1.):
    if isinstance(k,str):k=bytes.fromhex(k)
    return tuple(max(0,min(255,int(round(c*a))))for c in k)
def flow(r,grid,rx,ry):
    q=gaussian_filter(r.normal(size=grid),[ry,rx],mode='wrap')
    return q/(q.std()+1.e-12)
class Pencil:
    def __init__(self,w=W,h=H):
        self.canvas=Image.new('RGB',(S*w,S*h),'#e6d2b1')
        self.pen=ImageDraw.Draw(self.canvas)
    def box(self,x,y,u,v,c):self.pen.rectangle((round(x*S),round(y*S),round(u*S)-1,round(v*S)-1),tone(c))
    def line(self,pts,c,t=.66):
        self.pen.line([(round(x*S),round(y*S))for x,y in pts],tone(c),max(1,int(round(t*S))),joint='curve')
    def poly(self,pts,c):
        self.pen.polygon([(round(x*S),round(y*S))for x,y in pts],tone(c))
    def oval(self,x,y,a,b,c):
        self.pen.ellipse(((x-a)*S,(y-b)*S,(x+a)*S,(y+b)*S),tone(c))
    def lit(self,x,y,u,v,c,a=1.12,b=.78,t=1.):
        self.box(x,y,u,v,c)
        self.poly([(x,y),(u,y),(u-t,y+t),(x+t,y+t),(x+t,v-t),(x,v)],tone(c,a))
        self.poly([(u,y),(u,v),(x,v),(x+t,v-t),(u-t,v-t),(u-t,y+t)],tone(c,b))
    def arc(self,x,y,lo,hi,a,b,c):
        n=max(5,int((b-a)*hi*.48))
        pts=[(x+r*cos(t),y+r*sin(t))for r,A,B in [(hi,a,b),(lo,b,a)]for t in np.linspace(A,B,n)]
        self.poly(pts,c)
    def dry(self):return self.canvas.resize(tuple(x//S for x in self.canvas.size),Image.Resampling.LANCZOS)
class Facade(Pencil):
    def __init__(self,i):
        super().__init__()
        self.i=i
        self.r=np.random.default_rng(16228+37*i)
        r=self.r
        # Hairline shrinkage, chips in uneven groups and a faded lower wash.
        self.box(0,0,W,H,'e5cda4')
        for j in range(20):
            x,y=r.uniform([1.,1.],[159.,163.])
            if j%4==0:
                for k in range(5):
                    u,v=x+r.uniform(-3.4,3.1),y+r.uniform(1.2,3.74)
                    self.line([(x,y),(u,v)],tone('a99473',r.uniform(.94,1.18)),.29)
                    x,y=u,v
            for a,b in r.normal(size=(r.integers(6,41),2))*[4.6,1.96]:
                self.oval(x+a,y+b,r.uniform(.11,1.28),r.uniform(.12,.61),tone('d2b68f',r.uniform(.84,1.19)))
        self.pen0=self.canvas.copy()
    def shadow(self,pts,shade=(.53,.48,.45),blur=1.92,dx=1.1,dy=2.85):
        im=Image.new('L',self.canvas.size,0)
        q=[((x+dx)*S,(y+dy)*S)for x,y in pts]
        ImageDraw.Draw(im).polygon(q,255)
        a=np.asarray(im.filter(ImageFilter.GaussianBlur(blur*S)),float)/255.
        f=np.asarray(self.canvas)
        result=np.uint8(np.clip(f*(1.-a[:,:,None]*(1.-np.asarray(shade))),0.,255.))
        self.canvas=Image.fromarray(result)
        self.pen=ImageDraw.Draw(self.canvas)
    def panel(self,x,y,w,h,c):
        self.lit(x,y,x+w,y+h,tone(c,.79),.67,1.17,1.5)
        self.lit(x+2,y+2,x+w-2,y+h-2,c,1.22,.73,1.2)
        for _ in range(4):
            a=self.r.uniform(x+2,x+w-2)
            self.line([(a,y+3),(a,y+h-3)],tone(c,self.r.uniform(.79,1.12)),.38)
    def entrance(self):
        x,y=80.,69.
        self.shadow([(42,162),(42,69),(50,46),(63,35),(95,34),(112,48),(118,69),(118,162)],
            blur=2.86,dx=1.85,dy=3.04)
        self.arc(x,y,22,38,pi,2*pi,'5c4834')
        for j in range(13):
            lo,hi=pi+j*pi/13.,pi+(j+1)*pi/13.
            c=tone('bda485',self.r.uniform(.859,1.145))
            ext=41 if j==6 else 37.75
            self.arc(x,y,26.,ext,lo+.013,hi-.013,c)
            self.arc(x,y,ext-1.25,ext,lo+.019,hi-.019,tone(c,1.13))
        self.oval(x,y,28.4,28.4,'4b362a')
        self.oval(x,y,26.56,26.56,'39271c')
        self.oval(x,y,24.33,24.33,'7d452a')
        self.oval(x,y,22.4,22.4,'242421')
        self.arc(x,y,.01,21.,pi*1.064,pi*1.71,'536362')
        for j in range(1,8):
            t=pi*(1.+j/8)
            self.line([(x,y),(x+22.9*cos(t),y+22.9*sin(t))],'986541',1.24)
        self.oval(x,y,6.6,6.6,'9b6f44')
        self.box(42,y,118,164,'624938')
        for j in range(6):
            for a in (42.4,106.2):
                self.lit(a,y+j*15.5,a+11.4,y+j*15.5+15.3,tone('c4a98b',self.r.uniform(.86,1.14)),1.133,.81,.8)
        self.box(53.6,y,106.4,161,'3a281d')
        self.lit(56,69,104,159,'704426')
        self.lit(58.5,74,101.5,159,'985137')
        for a in (62.,82.):
            self.panel(a,78,16.,41.,'87402a')
            self.panel(a,126,16.,27.,'8d442b')
        self.lit(53.,66.,107.,71.,'8e613b',1.29,.66,1.3)
        self.lit(59.2,157,101.,160,'483421')
        self.lit(41.,160.,119.,164.,'c8ac8a',1.13,.69,.93)
        for s in (-1.,1.):
            a=80.+32.34*s
            self.lit(a-7.2,64.6,a+7.2,69.1,'c4ab89')
            self.lit(a-6.3,69.1,a+6.3,71.3,'ad8c71')
        self.oval(94.,119.,3.8,3.8,'39241d')
        self.oval(94.,118.,2.92,2.92,'c3893d')
        self.oval(94.,118.,1.69,1.69,'411f1a')
        self.oval(93.2,116.2,.79,.82,'fdd397')
        self.lit(91.5,122.,96.5,124.2,'cd9141')
    def shutter(self,x,a,b,c,w=28.,slats=12):
        self.box(x-.52,a-.34,x+w+.52,b+.56,'302e25')
        self.lit(x,a,x+w,b,c,1.19,.61,1.5)
        s=(b-a-8.)/slats
        for j in range(slats):
            light=self.r.uniform(.84,1.11)
            p=a+4.+s*j
            self.box(x+3.1,p,x+w-3.2,p+s,tone(c,.60*light))
            self.box(x+3.4,p+1.,x+w-3.55,p+s-.21,tone(c,light))
            self.line([(x+3.5,p+.86*s),(x+w-3.8,p+.86*s)],tone(c,1.18),.67)
        self.lit(x+.9,(a+b)*.5-1.7,x+w-.9,(a+b)*.5+1.7,tone(c,1.04))
        for h in (a+6.,b-6.):
            self.box(x+.5,h,x+6.62,h+2.,'263228')
            self.oval(x+5.17,h+.88,.63,.64,'9a7d58')
    def lights(self,a,b,sections,timber):
        self.box(51.,a,109.,b,'332821')
        self.lit(54.,a+4.,106.,b-2.,timber)
        h=(b-a-12.)/sections
        for j in range(sections):
            p=a+10.+h*j
            y1=p+h-3.1
            for side,x in enumerate([58.,82.]):
                # Upper panes catch a little sky. Keep the reflected edge
                # out of the lower lights. All glass here is opaque.
                c=tone('6b7775',[.97,.66,.44,.369,.296][j]*self.r.uniform(.86,1.04))
                self.box(x-1,p-1,x+21,y1+1,tone(timber,.72))
                self.box(x,p,x+20.,y1,c)
                self.box(x,p,x+2.3,y1,tone(c,.54))
                self.poly([(x,p),(x+20.,p),(x+20.,p+4.),(x+8.,p+2.)],tone(c,.46))
                self.poly([(x+3.,y1),(x+3.,y1-3.-2.*side),(x+16.,y1-6.),(x+19.,y1)],tone(c,1.12))
                if j<2:
                    self.poly([(x+9.,p+3.),(x+12.,p+3.),(x+5.,p+h-4.),(x+3.,p+h-4.)],tone(c,1.156))
        self.lit(78.,a+5.,82.,b-1.,tone(timber,1.2))
    def window(self,kind):
        closed=kind==SAGE
        loft=kind==LOFT
        a,b=(30.,157.)if loft else ((40.,116.)if closed else (33.,118.))
        for x,y,u,v in [(45.,a-4.,115.,b),(39.,b,121.,b+5.)]:
            self.shadow([(x,y),(x,v),(u,v),(u,y)],blur=2.65,dx=1.,dy=4.4)
        self.box(45.,a,115.,b,'9b7e60')
        self.box(49.,a,111.,b,'644d39')
        self.box(51.,a,109.,b,'352a21')
        self.lit(44.,a-4.,116.,a+1.4,'cfb698',1.21,.74)
        self.lit(40.,b,120.,b+5.,'d5bc99',1.126,.61)
        if closed:
            for x in (52.,80.):self.shutter(x,a+2.,b-1.,'596a4e')
        else:
            self.lights(a,b,5 if loft else 3,'b3825c'if loft else'966545')
            for x in (19.,113.):
                self.shadow([(x,a+2),(x,b-1),(x+28,b-1),(x+28,a+2)],blur=1.64,dx=1.61,dy=3.1)
                self.shutter(x,a+2,b-1,'874332'if loft else'41675c',slats=20 if loft else 14)
    def porthole(self):
        x,y=80.,62.
        self.shadow([(x+28*cos(t),y+28*sin(t))for t in np.arange(18)*pi/9])
        self.oval(x,y,28,28,'745840')
        for i in range(12):
            self.arc(x,y,21.,27.8,i*pi/6.+.014,(i+1)*pi/6.-.014,tone('d2b994',self.r.uniform(.86,1.12)))
        self.oval(x,y,21.2,21.2,'523426')
        self.oval(x,y,18.9,18.9,'906344')
        self.oval(x,y,16.4,16.4,'313934')
        self.arc(x,y,.1,14.7,pi,2*pi,'636f70')
        self.lit(x-1.3,y-17.,x+1.3,y+17.,'805738',t=.65)
        self.lit(x-17.,y-1.3,x+17.,y+1.3,'805738',t=.65)
        self.lit(x-23.,y+24.8,x+23.,y+29.3,'cfb798')
    def blue(self,k):
        # Both fanlights and the three thresholds register on the
        # original arch. The two alternatives share a 160 px slot.
        self.entrance()
        timber='356269'if k==1 else'5f5841'
        self.lit(54.,69.,106.,160.,tone(timber,.79),1.17,.6,1.64)
        self.lit(57.,72.,103.,158.,timber,1.19,.7,1.43)
        if k==1:
            self.panel(60.,76.,40.,59.,timber)
            self.panel(60.,138.,40.,16.,timber)
            self.lit(66.,123.,94.,129.,'be874c')
            self.box(68.,124.,92.,126.,'512c17')
            self.lit(90.,112.,95.,119.,'987648')
            self.oval(92.,113.,3.56,3.56,'573a22')
            self.oval(92.,112.,3.,3.,'cd944a')
            self.oval(91.,111.,.94,.94,'fae8a9')
            self.oval(80.,94.,9.8,9.8,'193139')
            self.oval(80.,93.,9.,9.,'c2985d')
            self.oval(80.,93.,6.91,6.91,'243639')
            self.line([(80.,86.),(80.,100.)],'986245',1.64)
            self.line([(73.,93.),(87.,93.)],'986245',1.64)
        else:
            for j in range(7):
                x=58.3+j*6.2
                self.lit(x,73.,x+6.28,157.,tone('9a8047',self.r.uniform(.8,1.09)),1.12,.62,.64)
            for j in range(2):
                y=82.+64.*j
                self.poly([(58.,y-2.),(79.,y-1.),(82.,y),(79.,y+1.),(58.,y+2.)],'392822')
                self.oval(80.,y,2.34,2.34,'42332a')
                self.oval(60.,y,2.,3.3,'2b2524')
                for x in (60.,70.,80.):self.oval(x,y,.65,.65,'d5b673')
            for x,y in [(88.,109.)]:
                self.oval(x,y,4.46,4.46,'37322a')
                self.oval(x,y+5.,5.92,6.1,'372922')
                self.oval(x,y+5.,4.,4.,'876b3e')
                self.oval(x,y,2.1,3.3,'6f492a')
            # Lozenge grille set in the crown of the arch.
            self.arc(80.,69.,.1,22.,pi,2.*pi,'2d3434')
            for a in (-1.,1.):
                for b in [-28.,-16.,-4.,8.,20.]:
                    ts=np.linspace(.0,22.,83)
                    valid=[(80.+t*a+b,69.-t)for t in ts if (t*a+b)**2+t*t<=20.**2]
                    if len(valid)>1:self.line(valid,'b88b4c',.94)
        self.lit(54.,66.,106.,71.,tone(timber,.84),1.36,.87,1.3)
        self.lit(57.,157.,103.,160.,'322c24')
        self.lit(41.,160.,119.,164.,'c8ac8a',1.13,.69,.93)
    def coat(self,kind=0):
        if kind:self.blue(kind)
        elif self.i==GATE:self.entrance()
        elif self.i==PORTHOLE:self.porthole()
        elif self.i!=PALE:self.window(self.i)
        r=self.r
        f=np.asarray(self.dry(),float)
        y,x=np.mgrid[:H,:W]+.5
        z=(H,W)
        # Use an even value at the vertical seam, including the small
        # monotone wash near the edge. Turn the drips down the wall.
        t=np.minimum(1.,np.minimum(W-x,x)/9.)
        mottled=flow(r,z,.57,.654)*.036+flow(r,z,1.2,1.22)*.029+flow(r,z,4.2,5.4)*.027
        wear=np.maximum(0.,flow(r,z,2.6,2.87)+flow(r,z,.53,.575)*.51-1.16)
        wear+=.42*np.maximum(0.,flow(r,z,1.17,10.2)-.86)
        chalk=(.036*flow(r,z,14.1,12.3))
        fade=(mottled+chalk)*t-.066*wear*t
        f*=1.+fade[:,:,None]
        f+=np.array([5.,-.3,-3.2])*(t*flow(r,z,8.4,6.71))[:,:,None]
        return Image.fromarray(np.rint(np.clip(f,0.,255.)).astype('u1'))
def wallbase():
    p=Pencil(40,117)
    r=np.random.default_rng(761)
    p.box(0,0,40,117,'897460')
    # 3 stretcher courses. U runs up the wall, V follows its length.
    for j,(a,b)in enumerate([(0,12),(12,23),(23,35)]):
        for y in [-43+19*(j%2)+43*j0 for j0 in range(4)]:
            c=tone('bea384',r.uniform(.84,1.11))
            p.lit(a+.3,y+.5,b-.5,y+42.7,c,1.1,.89,.91)
    p.lit(35.,0.,40.,117.,'cab495',1.06,.8,.99)
    im=np.asarray(p.dry(),float)
    f=1.+.059*flow(r,(117,40),.369,.39)+.042*flow(r,(117,40),1.46,1.75)
    return Image.fromarray(np.uint8(np.clip(im*f[:,:,None],0,255)))
@lru_cache(None)
def full():
    root=Image.new('RGB',(512,512),'#ffffff')
    def add(x,y,patch,margin=5):
        im=np.pad(np.asarray(patch.convert('RGB')),((margin,margin),(margin,margin),(0,0)),mode='edge')
        root.paste(Image.fromarray(im),(x-margin,y-margin))
    for i in range(6):
        if i!=PALE:add(*sheet(i),Facade(i).coat())
    x,y=sheet(PALE)
    for j in range(2):
        panel=Facade(PALE+j).coat(1+j)
        patch=panel.crop((32,0,128,H)).resize((75,H),Image.Resampling.LANCZOS)
        add(x+85*j,y,patch)
    tile=fired()[0].convert('RGB').crop((20,21,428,381))
    brick=tile.resize((224,150),Image.Resampling.LANCZOS)
    both=Image.new('RGB',(448,150))
    both.paste(brick)
    both.paste(brick,(224,0))
    add(*ROOF[:2],both)
    add(*PLINTH[:2],wallbase())
    return root
@lru_cache(None)
def sheet_at(level):
    im=full()
    if level:
        n=[512,256,128][level]
        im=im.resize((n,n),Image.Resampling.LANCZOS)
    return im.quantize([238,158,94][level],dither=Image.Dither.NONE)
