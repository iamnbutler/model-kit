"""Hand-drawn Roman dial with a railway chapter ring. Wide Vs, plate
serifs, the traditional four strokes for four. No lettering assets.
A second field holds six cuts of walnut for the case and its mitres.
"""
from mesh import *
from smallpress import Alloy,Pixels,matte
from scipy.ndimage import gaussian_filter
import random

ORIGIN=V(256,256)
ENAMEL=V(215.,.335)
STEEL=V(545,479)
BRASS=V(629,479)
ENDBAND=V(711,479)
CREAM='f0e3bf'
DARK='30252a'
TROUT='39353a'
NAVY='283644'
GILT='ba8651'

def ring(p,r,c,w,at=ORIGIN):
    n=max(20,int(tau*r/2.6))
    q=circle(n)*r+at
    p.line(np.vstack([q,q[0]]),c,w)
def dial(p):
    stone='796247'
    def disc(pt,r,c):
        x,y=pt
        p.oval((x-r,y-r,x+r,y+r),c)
    for r,c in [(252.,'c69a6a'),(246.,'dfc696'),(238.,'edd6ab'),(235.,CREAM)]:disc(ORIGIN,r,c)
    for r,c,w in [(235.,'c29664',1.6),(230.3,GILT,1.3),(227.,DARK,1.84),(213.,DARK,1.1),(207.91,GILT,1.44),
                  (147.5,'917043',1.2),(141.27,'977339',2.4),(138.43,'f9f4cf',1.46),(134.,'856944',1.05)]:ring(p,r,c,w)
    def offset(t,x=0,r=0):
        return ORIGIN+V(x*cos(t)+r*sin(t),x*sin(t)-r*cos(t))
    for i in range(60):
        t=i*tau/60
        major=i%5==0
        if major:
            p.poly([offset(t,u,v) for u,v in [(-4.8,227),(4.8,227),(1.24,211),(-1.24,211)]],DARK)
            disc(offset(t,0,220),1.78,GILT)
            disc(offset(t,0,204),2.35,DARK)
        else:p.line([offset(t,0,226.7),offset(t,0,213.)],TROUT,1.844)
    roman=['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']
    for i,word in enumerate(roman):
        # Width at the waist of each character. Angle centreline goes
        # through its hour dot even for the heavier marks on one side.
        widths={'X':25.,'I':13.2,'V':27.7}
        w=sum(widths[k]+1.84 for k in word)-1.84
        a=-w/2
        for value in word:
            k=widths[value]
            t=i*tau/12
            z=a+k*.5
            a+=k+1.84
            def pt(x,y):
                dy=(.5-y)*43.
                u=x+z
                return offset(t+u/176.,0.,176.+dy)
            def stripe(x0,y0,x1,y1,b):
                p.poly([pt(x0-b*.5,y0),pt(x1-b*.5,y1),pt(x1+b*.5,y1),pt(x0+b*.5,y0)],TROUT)
            def serif(x,y,w):
                sign=1 if y<.5 else -1
                p.poly([pt(x+dx*w,y+sign*d) for dx,d in [
                    (-.51,0.),(.51,0.),(.48,.04),(.253,.061),(.165,.12),
                    (-.165,.12),(-.26,.061),(-.497,.04)]],TROUT)
            if value=='I':
                stripe(0,0,0,1,6.438)
                for y in [0,1]:serif(0,y,12.28)
            if value=='V':
                stripe(-8.87,0,-.31,1,6.282)
                stripe(9.687,0,1.39,1,2.638)
                serif(-8.129,0,12.319);serif(9.,0,9.333)
            if value=='X':
                stripe(-7.93,.02,8.146,.987,6.24)
                stripe(8.173,0,-8.342,1,2.524)
                for k1 in [-1.,1.]:
                    serif(7.842*k1,0,10.3)
                    serif(7.842*k1,1,10.58)
    for j in range(48):
        t=j*tau/48
        if j%4:
            disc(offset(t,0,126.4),.943,GILT)
        else:
            q=[offset(t,x,y) for x,y in [(0,121.),(2.451,126.4),(0,131.),(-2.451,126.4)]]
            p.poly(q,'b79258')
    # Fine fleurons under twelve. Winders are spaced symmetrically.
    for sign in (-1,1):
        def dots(q):return [ORIGIN+V(x*sign,y) for x,y in q]
        p.line(dots([(2,-72),(17,-79),(26,-78),(36,-68),(45,-65),(54,-65),(63,-71)]),GILT,1.31)
        p.line(dots([(2,-73),(10,-81),(21,-84),(33,-80),(41,-73),(52,-70),(55,-73),(54,-76),(51,-75)]),stone,1.244)
        p.poly(dots([(4,-79),(9,-91),(18,-96),(17,-90),(12,-85)]),GILT)
        disc(ORIGIN+V(64.1*sign,-72.6),2.23,GILT)
        q=ORIGIN+V(sign*59.2,56.3)
        ring(p,14.221,GILT,.92,q)
        ring(p,11.9,stone,.95,q)
        disc(q,8.341,'6f4e2e')
        disc(q+V(-.711,-.691),7.332,'2c2022')
        p.fill((q[0]-3.28,q[1]-3.25,q[0]+3.27,q[1]+3.28),'a37042')
        p.line([q+V(-3.,3.),q+V(3.,3.)],'ddb06c',1.189)
    p.poly([ORIGIN+V(x,y) for x,y in [(0,-109),(3.733,-89),(0,-80),(-3.733,-89)]],GILT)
    ring(p,17.792,GILT,1.016)
    ring(p,15.141,stone,1.97)
    ring(p,10.4,GILT,2.616)

def walnut(p):
    q=random.Random(434)
    for j in range(6):
        y=1+j*73
        p.grad((514,y,768,y+72),'fbe5c6','c4926c')
        for k in range(77):
            a=q.uniform(517,713)
            b=q.uniform(a+24,791)
            off=q.uniform(2,69)
            amp=q.uniform(.44,1.17)
            wiggle=q.uniform(7.5,38.26)
            u=np.linspace(a,b,41)
            d=y+off+amp*np.sin(u/wiggle+off)+.83*np.sin(u*.021+off*.032)
            p.line(np.c_[u,d],q.choice(['f5dab6','e7c8af','b98d65','fff0db','d5a17a','f5c894']),q.uniform(.411,1.267))
        ty=y+44
        if j in (1,3,4):
            x=q.uniform(569,735)
            for i,c in enumerate(['f7d7ae','af7656','deaf8c','f4bf86','aa744c','b8866b']):
                a=6-i
                p.oval((x-a*3.74,ty-a*.73,x+a*3.74,ty+a*.73),c)
        p.line([(518,y+2),(768,y+2)],'fff0dd',2.256)
        p.line([(518,y+68),(768,y+68)],'a97951',1.79)
    p.fill((512,441,768,512),'ffffff')
def trimrow(i):
    return 1+73*(i%6)

@lru_cache
def press(level=0):
    p=Paint(768,512,ss=3)
    dial(p);walnut(p)
    a=np.array(p.image().convert('RGB')).astype(float)
    rng=np.random.default_rng(6272)
    x,y=np.meshgrid(np.arange(768),np.arange(512))
    dirt=gaussian_filter(rng.normal(size=y.shape),(9,7))
    dirt/=dirt.std()
    speck=rng.normal(size=y.shape)
    grain=gaussian_filter(speck,(.58,6.177))
    grain/=grain.std()
    shaded=(x<511)&((x-256.)**2+(y-256.)**2<=244**2)
    interior=(x>514)&(y<440)
    a[shaded]=(a*(.986+.013*dirt+.011*speck)[:,:,None])[shaded]
    a[interior]=(a*(.998+.029*dirt+.026*grain)[:,:,None])[interior]
    col=Image.fromarray(a.clip(0,255).astype('uint8'))
    if level:col=col.resize((384,256) if level==1 else (192,128),Image.Resampling.LANCZOS)
    alb=col.quantize(192,dither=Image.Dither.NONE)
    f,g=np.mgrid[0:128,0:192]
    r=np.where(g>128,.484,.351)
    r+=.022*dirt[::4,::4]+.023*grain[::4,::4]
    metal=np.zeros_like(r)
    gold=(f>111)&(g>147)&(g<168)
    steel=(f>111)&(g>128)&(g<=147)
    r[gold]=.267;metal[gold]=.874
    r[steel]=.352;metal[steel]=.636
    return Pixels(alb),matte(r,metal=metal) if not level else None
