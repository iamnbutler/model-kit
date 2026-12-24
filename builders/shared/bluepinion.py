"""Glazed blue upper parts, biscuit breast and a broken russet bib.
A single opaque atlas. Coordinates are in mm and fractions of the body,
wings or tail. All marks are drawn here, using no source images.
"""
import numpy as np
from PIL import Image
from functools import lru_cache
# Each rectangular island has its own bleed through both reductions.
BODY=(8.,8.,329.,109.)
TAIL=(352.,8.,152.,72.)
BACK=(8.,137.,496.,46.)
LINING=(8.,201.,496.,46.)
WHITE=(492.,107.)
def rgb(s):return np.array(tuple(bytes.fromhex(s)),float)
def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def tint(a,b,w):
    if isinstance(a,str):a=rgb(a)
    if isinstance(b,str):b=rgb(b)
    return a+(b-a)*np.asarray(w)[...,None]
def bell(x,c,d):
    return np.exp(-((x-c)/d)**2)
def brush(u,v):
    return (.48*np.sin(6.283*(u+np.cos(v*.91)))+.31*np.sin(4.289*u-.35*v)+.21*np.sin(11.291*u+.61*v))
def head(u,v):
    x=127.*u-45.
    grain=brush(154.*v+.377*u,x*.774)
    angle=180.*v+1.07*grain
    # Lay short courses of feathers from the shoulders towards the tail.
    scale=15.22*v+u*1.848
    mark=12.*u+.31*np.cos(6.283*scale)+.02*np.sin(angle*.5)
    tip=bell(mark%1.,.213,.068)-.724*bell(mark%1.,.31,.05)
    blue=tint('111624','273958',ramp(angle,126.,57.)*.974)
    blue=tint(blue,'49658b',bell(angle-7.*np.sin(11.*u),32.,19.)*.694)
    blue=tint(blue,'293243',ramp(x,39.,61.)*.819)
    blue=tint(blue,'13172a',bell(angle,83.,11.)*ramp(x,47.,58.))
    vent=tint('f4dfb8','b48e6f',ramp(angle,158.,79.)*.892)
    vent=tint(vent,'f6e7cc',bell(x,18.,23.)*.6)
    belly=103.+19.*bell(x,-.1,14.)+18.*ramp(x,18.,35.)+4.*np.cos(x*.263)+2.3*tip
    breast=ramp(angle,belly-6.,belly+1.1)*(1.-ramp(x,35.,43.))
    base=tint(blue,vent,breast)
    # A narrow navy collar runs round the warm breast.
    line=x-45.-9.*np.sin(v*4.68)-1.39*tip
    face=tint('85392d','d4713e',ramp(x,39.,75.))
    face=tint(face,'dd9459',bell(angle,166.,22.)*.31)
    bib=ramp(line,1.9,5.5)*ramp(angle,90.+6.*np.sin(x*.42),112.)
    base=tint(base,face,bib)
    crown=ramp(x+.191*angle,67.5,71.)*ramp(angle,68.,34.)
    base=tint(base,'a84b33',crown)
    eyes=bell(angle,69.,16.)*ramp(x,47.,60.)
    base=tint(base,'0c1321',eyes*.954)
    brow=bell(angle,54.,2.47)*bell(x,56.,11.)
    base=tint(base,'7891a0',brow*.64)
    gleam=bell(x,67.,10.)*bell(angle,114.,8.)
    base=tint(base,'deb37a',gleam*.311)
    return base*(1.+.089*tip+.082*grain+.074*brush(39.*v,u*34.))[...,None]
def wing(u,v,under=False):
    # Sweep the secondaries and open out the primaries. The dark leading
    # island is small at the wrist. A shaft and two different vanes follow
    # each division, including across the hand.
    wrist=ramp(u,.368,.569)
    j=u*16.-(.27+1.57*wrist)*v+.166*np.sin(4.231*v+.68*u)
    a=j%1.
    k=u*21.+v*.618
    b=k%1.
    shafts=bell(a,.474,.035)
    flanks=bell(a,.18,.279)
    patch=bell(a,.98,.064)+bell(a,.018,.063)
    f=brush(v*127.+2.41*abs(a-.474),j)
    if under:
        blade=tint('455068','8f929e',ramp(v,.014,.991))
        covert=tint('dac8ac','63768a',ramp(u,.026,.688)*.71+ramp(v,.416,.893)*.29)
    else:
        blade=tint('172339','3f526e',ramp(v,.074,.91))
        covert=tint('17243e','354e70',bell(v,.317,.283))
    edge=.573-.279*wrist+.133*bell(u,.23,.213)+.063*np.sin(4.44*u)-.085*(a-.51)**2
    blade=tint(blade,'111724',.381*patch+.246*flanks)
    blade=tint(blade,'9dabbc',(.267*shafts+.073*bell(a,.81,.114))*ramp(v,.05,.411))
    blade=tint(blade,'a1a7a8',ramp(v,.92,.991)*.361)
    blade*=1.+(.077*f+.052*np.sin(j*1.941))[...,None]
    curl=.147*np.cos(6.283*b)+v*6.327
    stitch=bell(curl%1.,.474,.094)-bell(curl%1.,.636,.071)
    covert=covert*(1.+.13*stitch+.078*brush(u*132.,v*1.4))[...,None]
    base=tint(covert,blade,ramp(v,edge-.022,edge+.013))
    shade=1.-.236*bell(v,edge+.023,.028)-.145*bell(v,.029,.019)
    return base*shade[...,None]
def spread(u,v):
    # u is distance to the tip. Median streamers carry pearl marks
    # just above their outer ends, with a dark central feather.
    q=5.*v+.082*np.sin(2.3*u)
    j=np.floor(q);t=q%1.
    rib=bell(t,.464,.028)
    blue=tint('1a2e46','374764',ramp(u,.17,.957))
    blue=tint(blue,'101729',.46*ramp(v,.68,.986)+.324*bell(t,.06,.129))
    blue=tint(blue,'7696ad',.227*rib)
    mark=bell(u-.104*t,.651-j*.047,.11)*bell(t,.571,.293)*ramp(v,.034,.192)
    return tint(blue,'efe3c7',ramp(mark,.047,.67)*.894)
def uv(rect,u,v):
    return np.stack(np.broadcast_arrays(rect[0]+u*rect[2],rect[1]+v*rect[3]),axis=-1)
@lru_cache
def atlas(l=0):
    # Paint at double width. All swatches share one quantised palette.
    ss=2
    base=np.full((256*ss,512*ss,3),255.,float)
    def panel(rect,fn,pad=7):
        x,y,w,h=map(int,rect)
        j,i=np.mgrid[:ss*h,:ss*w]
        c=fn((i+.5)/(ss*w),(j+.5)/(ss*h))
        base[(y-pad)*ss:(y+h+pad)*ss,(x-pad)*ss:(x+w+pad)*ss]=np.pad(c,((pad*ss,pad*ss),(pad*ss,pad*ss),(0,0)),mode='edge')
    panel(BODY,head)
    panel(TAIL,spread)
    panel(BACK,wing)
    panel(LINING,lambda u,v:wing(u,v,True))
    im=Image.fromarray(np.uint8(np.clip(base+.5,0.,255.)))
    im=im.resize((512>>l,256>>l),Image.Resampling.LANCZOS)
    return im.quantize(176 if not l else 112,dither=Image.Dither.NONE)
