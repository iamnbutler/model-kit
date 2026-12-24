"""Three fern sprays from short crescent strokes. A midrib runs into
each pair of leaflets and continues up to a narrow tip. Bleed colour
into the coverage border before generating the smaller sheets.
"""
from mesh import *
from PIL import Image,ImageDraw
from redaril import bleed,pixel
from finish import Surface,Pixels
from functools import lru_cache
CELL=132
HEIGHT=474
TAIL=98
SIZE=(CELL*3+TAIL,HEIGHT)
LENGTH=[(.775,.174),(.673,.163),(.549,.139)]
DIMS=[SIZE,(329,316),(188,184),(97,94)]
PALETTE=['265442','305e47','39694c','477752','4f8152','5c854f','679252','739551','93a15a']
BRANCH=['5a773e','5c824a','97a056']
def blade(draw,code,n,seed,thick=False):
    r=np.random.default_rng(seed)
    c=CELL*code+CELL*.5
    def xy(a):return (round(n*(a[0]+c)),round(n*(HEIGHT-7.-a[1])))
    def stem(t):return V(1.21*np.sin(t*.03+code*.943)*t/HEIGHT,t)
    def line(p,c,w):draw.line([xy(q)for q in p],fill=pixel(c),width=round(w*n),joint='curve')
    def poly(p,c):draw.polygon([xy(q)for q in p],fill=pixel(c))
    def curve(p,q,s,m):
        t=np.linspace(.0,1.,m)[:,None]
        return (1.-t)**2*p+2.*t*(1.-t)*q+t*t*s
    total=[22,20,18][code]
    base=[57.,76.,71.][code]
    for j in range(total):
        t=j/total
        y=base+(432.-base)*t
        broad=(.539+.604*sin(.177+pi*(t**.919)))*(.923-.825*t**3)
        width=[12.,14.,13.][code]*(1.09-.33*t)*(1.-.43*t**3)
        if thick:width*=1.222
        for side in (-1.,1.):
            a=stem(y+r.uniform(-.084,.084)*width+.218*side*width)
            reach=51.121*broad*r.uniform(.893,1.018)
            dz=7.821+8.36*sin(t*pi)+24.73*t+r.uniform(-6.,6.)
            b=a+V(side*reach,dz)
            d=a+V(side*reach*.678,dz*.139+r.uniform(-5.,4.1))
            u=curve(a,d,b,17)
            dirs=np.gradient(u,axis=0)
            norm=np.column_stack((-dirs[:,1],dirs[:,0]))*side
            norm/=np.linalg.norm(norm,axis=1)[:,None]
            length=np.linspace(.0,1.,len(u))
            teeth=np.where(np.arange(len(u))%2,.941,1.022)*r.uniform(.934,1.067,len(u))
            h=width*(.067+np.sin(pi*length**.674)**.719)*teeth
            h[-1]=.0
            left=u+norm*(h*.617)[:,None]
            right=u-norm*(h*.556)[:,None]
            tone=np.clip(code+j//5+r.integers(0,3),0,len(PALETTE)-2)
            col=rgb(PALETTE[tone])*r.uniform(.913,1.064)
            poly(np.vstack((left,right[::-1])),col)
            poly(np.vstack((left,u[::-1])),blend(col,PALETTE[tone+1],.68))
            line(u[:-2],tint(col,1.284),.817)
            for i in (5,8,11):
                line([u[i-3],left[i]*.701+u[i]*.299],tint(col,1.183),.611)
    # Fine narrow pinnae cover the last taper.
    for side in (-1.,1.):
        for j,y in enumerate((412.,423.,433.,441.)):
            u=stem(y)
            reach=(12.9,10.8,7.1,4.8)[j]
            poly([u,u+V(side*reach*.91,9.),u+V(side*reach,19.-j),u+V(side*3.,13.7)],PALETTE[code+3])
    t=np.arange(.0,452.,5.)
    for i,j in zip(t,t[1:]):
        w=5.17-3.472*i/452.
        if thick:w+=2.
        q=[stem(a)for a in [i,i+(j-i)*.63,j+.63]]
        line(q,BRANCH[code],w)
        line([v-V(w*.158,.0)for v in q],tint(BRANCH[code],1.389),w*.31)
    u=stem(442.)
    poly([u+V(-3.97,3.),u+V(1.38,19.),u+V(4.,4.),u],PALETTE[code+4])
    line([stem(445.),stem(451.),stem(457.)],PALETTE[code+3],2.234)
def coiled(draw,n):
    def xy(x,y):return (round(n*(x+3*CELL+49.)),round(n*(465.-y)))
    def line(points,c,w):draw.line([xy(*q)for q in points],fill=pixel(c),width=round(w*n),joint='curve')
    t=np.linspace(.0,1.,64)
    stalk=np.column_stack((18.*t*t-1.947*np.sin(2.*pi*t),412.*t))
    line(stalk,'497448',6.617)
    line(stalk+V(1.78,.0),'95a658',2.631)
    t=np.linspace(.0,1.,184)
    r=29.-23.*t
    curl=V(-11.,412.)+np.column_stack((r*np.cos(t*tau*1.678),r*np.sin(t*tau*1.678)))
    line(curl,'8f954d',11.)
    line(curl+V(.0,2.),'73964f',6.23)
    line(curl[:-1]+V(1.,2.),'c2b767',1.62)
    for i,j in enumerate(range(41,62,3)):
        x,y=stalk[j]
        s=-1. if i%2 else 1.
        wd=13.+4.*sin(i*1.38)
        pts=[(x,y),(x+wd*s,y+5.),(x+(wd+5.)*s,y+21.),(x+(wd-3.)*s,y+12.),(x,y+6.)]
        draw.polygon([xy(*q)for q in pts],fill=pixel(PALETTE[4+i%4]))
    for j in range(8):line(curl[j*6:j*6+4]+V(-2.,3.),'c2b566',2.3)
@lru_cache
def large(fat):
    n=5
    pic=Image.new('RGBA',tuple(n*i for i in SIZE))
    brush=ImageDraw.Draw(pic)
    for i in range(3):blade(brush,i,n,68032+13*i,fat)
    coiled(brush,n)
    return pic
@lru_cache
def chart(l):
    q=large(l>=2).resize(DIMS[l],Image.Resampling.LANCZOS)
    return bleed(q,[.137,.193,.254,.412][l])
def blank(l):return Surface(rough=.591,paint=Pixels(chart(l)),repeat=False,cut=True,both=True)
def uv(k,l,s,t):return V(CELL*(k+.5)+s*(CELL*.5-1.),HEIGHT-5.-t*(HEIGHT-14.))*np.array(DIMS[l])/SIZE
