"""A two-colour tin label and ten soft cakes of watercolour. Artwork in full,
and smaller sheets for closed and distant variants. No external typefaces.
"""
from smallpress import *
from smalltype import caps
from pavers import cloud,ramp
from floors import quantise
import random
INK='224355'
CREAM='ffe4a5'
GOLD='de9f59'
WATER='3f7a7e'
CHINA='f0ede2'
WHITE='ffffff'
COLOURS=['efc747','e48825','d24a26','a22532','713632',
         '223871','2256a1','17545c','61713a','302c31']

def label(p):
    p.fill((0,0,512,256),INK)
    p.fill((0,0,12,12),WHITE)
    for b,c,w in [(19,GOLD,3.41),(25,CREAM,1.15)]:
        v=[(b+21,b),(512-b-21,b),(512-b,b+21),(512-b,256-b-21),
           (512-b-21,256-b),(b+21,256-b),(b,256-b-21),(b,b+21),(b+21,b)]
        p.line(v,c,w)
    # Headland and a two-masted lugger reduced to the printer's colours.
    def disk(x,y,r,c):p.oval((x-r,y-r,x+r,y+r),c)
    for r,c in [(87.5,GOLD),(84.5,INK),(81.5,CREAM),(78,WATER)]:disk(137,128,r,c)
    disk(168,95,21,CREAM)
    p.poly([(63,120),(69,114),(75,117),(84,114),(90,122),(104,127),(105,135),(137,139),
            (174,135),(198,119),(210,122),(214,130),(211,155),(197,174),(177,193),
            (136,203),(98,195),(67,162)],INK)
    for y in range(142,204,6):
        width=math.sqrt(76**2-(128-y)**2)
        for j,x in enumerate(np.arange(137-width,137+width,46.42)):
            t=x+8*(j%2)+3*(y%3)
            end=min(t+21+(y*j)%19,137+width)
            if end-t>1.:p.line([(t,y),(end,y)],WATER if (j+y)%3 else GOLD,1.71)
    p.poly([(83,146),(179,146),(166,157),(104,157)],GOLD)
    p.line([(98,149),(164,149)],INK,1.72)
    p.line([(143,147),(143,64)],CREAM,2.4)
    p.poly([(143,62),(156,60),(162,68),(150,66),(143,70)],GOLD)
    p.poly([(139,70),(139,142),(95,142),(102,122),(121,93)],CREAM)
    p.poly([(147,83),(148,141),(179,141)],CREAM)
    p.line([(109,131),(121,105),(137,79)],GOLD,1.96)
    # Outside the porthole the maker left a narrow air gap.
    for j in range(92):
        a=j/92*tau
        f=V(cos(a),sin(a))
        p.line([V(137,128)+f*82.6,V(137,128)+f*86.2],GOLD,1.03)
    caps(p,'WATER',(349,85),35,CREAM,147,bold=1.38,tracking=3.2,serif=True)
    caps(p,'COLOURS',(349,131),34,CREAM,190,bold=1.4,tracking=3.2,serif=True)
    for sg in [-1,1]:
        p.line([(349+24*sg,180),(349+75*sg,180)],GOLD,2.13)
    caps(p,'10',(349,181),19,GOLD,27,bold=1.16,tracking=4.21)
    q=random.Random(14)
    for j in range(124):
        a=q.randint(0,1)
        x,y=(q.uniform(16,495),q.choice([18,238])) if a else (q.choice([18,494]),q.uniform(25,230))
        p.line([(x,y),(x+q.uniform(-1.57,3.63),y+q.uniform(-1.5,3.21))],q.choice(['746144','a17b4d',INK]),q.uniform(.52,1.56))

@lru_cache
def paint_tray():
    # A wet, nearly spent blue, chalkier greens and ochres. Numbered by
    # their locations in the original tray. Each row is 5 half pans.
    q=random.Random(651)
    rng=np.random.default_rng(4117)
    n=512
    y,x=np.mgrid[:n,:n]+.5
    dye=cloud(n,339,[(.52,2.13),(.67,5.91),(.413,12.21)])
    scum=cloud(n,621,[(.56,.72),(.47,1.34),(.32,3.68)])
    grit=rng.normal(0.,1.,(n,n))
    out=np.zeros((512,n,3))
    rough=np.ones_like(y)*.326
    top=rgb(CHINA)*(1+.002*scum+.004*dye)[:,:,None]
    # Wipe out two wells with a rag. The right one has a fresh load of blue.
    for j,c in enumerate(['ce773d','204894']):
        u=(x-(132. if j==0 else 380.))
        v=y-127.
        r=np.hypot(u,v)+1.81*dye
        light=.32 if j==0 else .71
        def stain(col,opacity):
            top[:]+=(rgb(col)-top)*np.clip(opacity,0,1)[:,:,None]
        for t in range(5):
            a=q.uniform(-1.89,1.89)
            X=u*cos(a)-v*sin(a)
            Y=v*cos(a)+u*sin(a)
            r0=np.hypot(X+q.uniform(30,73),Y+q.uniform(-21,29))+1.9*dye+.671*scum
            rim=q.uniform(54,116)
            band=(ramp(r0,rim-24,rim+3)-ramp(r0,rim+4,rim+6))
            stain(c,light*band*(1-ramp(r,56,102))*(.43+.16*dye+.071*grit))
        for t in range(41):
            x0=q.uniform(-114,113)
            y0=q.uniform(-98,98)
            rad=q.uniform(.34,4.14)*(1. if t<6 else .474)
            r1=np.hypot(u-x0,v-y0)+.153*scum
            stain(q.choice([c,c,c,'633b31','367277']),q.uniform(.28,.943)*(1-ramp(r1,rad*.6,rad*1.12)))
        if j:
            a=(u+17)+dye
            b=(v-8)*1.11+scum
            radius=np.hypot(a,b)+5*np.sin(a*.048)+.931*dye
            wash=.61+.082*dye+.034*scum+.23*ramp(radius,46,68)
            mask=1-ramp(radius,57.,60.)
            stain('244b8c',mask*wash)
            stain('173872',.52*(ramp(radius,57,59)-ramp(radius,60,60.83)))
            rough+=(.148-rough)*mask
    out[:256]=top[:256]
    for j,col in enumerate(COLOURS):
        u=x-(56+100*(j%5))
        v=y-(320+128*(j//5))
        box=(np.abs(u)<50)&(np.abs(v)<64)
        a=np.hypot((u-7)*1.2,v+3)+dye*2.1+.621*scum
        d=np.maximum(abs(u)*1.171,abs(v))
        pal=.862+.044*scum+.079*dye+.032*grit
        c=rgb(col)*(pal[:,:,None])
        dry=1-ramp(a,4,47)
        c+=(blend(col,'f5ce9e',.184)-c)*(dry*(.849+.071*dye))[:,:,None]
        crust=(ramp(d,36,43)-ramp(d,44.,48.))*(.42+.071*scum+.05*grit)
        c+=(rgb(col)*.53-c)*crust[:,:,None]
        # Craquelure on the dry paints. Displace the paths by the same
        # minute perturbations which break up the edge of the wells.
        if j!=6:
            segment=1-ramp(abs((v-dye*3.1-q.uniform(-.41,.68)*u)+q.uniform(-37,33)+.305*scum),.22,1.02)
            c*=1-.37*segment[:,:,None]
        else:
            c+=(rgb('367ad1')-c)*np.clip(dry*(.548+.206*dye),0,1)[:,:,None]
        rough[box]=.236 if j==6 else .657
        out[box]=c[box]
    return out,rough

@lru_cache
def finish(lid_only=False):
    p=Paint(512,256,ss=3,bg=INK)
    label(p)
    shell=np.asarray(p.image().convert('RGB'))
    r=np.full((64,128),.316)
    me=np.full_like(r,.166)
    r[0:3,0:3]=.315
    me[0:3,0:3]=.135
    # Small swatches for bare hinge and rolled edges.
    shell=shell.copy()
    shell[:12,244:268]=255
    r[0:3,61:67]=.298
    me[0:3,61:67]=.83
    if not lid_only:
        art,rm=paint_tray()
        shell=np.vstack((shell,art))
        r=np.vstack((r,rm.reshape(128,4,128,4).mean(axis=(1,3))))
        me=np.vstack((me,np.zeros((128,128))))
    return Pixels(quantise(shell)),matte(r,metal=me)
