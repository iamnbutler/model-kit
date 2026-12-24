"""A small repeat of five-petal flowers within a two-line woven hem.
Original pointed lozenges and tiny dots make a worn mid-blue bath sheet.
"""
from facing import *
from armthrow import WIDTH,LENGTH,bolt
import random
from scipy.ndimage import gaussian_filter
INDIGO='223e62'
def flower(p,position,r,angle,base,dark,small=False):
    p0=V(*position)
    def pt(a,k=1.):return p0+r*k*V(cos(a+angle),sin(a+angle))
    for k in range(5):
        a=k*tau/5.
        ex=pt(a)-p0;ey=V(-ex[1],ex[0])
        points=[p0+u*ex+v*ey for u,v in [(.11,0),(.48,.267),(.79,.262),(.997,.115),(.9,-.029),(.992,-.091),(.851,-.224),(.571,-.243)]]
        p.poly(points,base)
        if not small:p.line([p0+.18*ex,p0+.7*ex+.014*ey],dark,r*.093)
    x,y=p0
    p.oval((x-r*.237,y-r*.237,x+r*.237,y+r*.237),dark)
    p.oval((x-r*.128,y-r*.128,x+r*.128,y+r*.128),'e3c68a')
def repeat(sheet,pattern=True):
    # Draw an entire cloth with slight register and dye differences between
    # successive blocks. It may be folded, discarded or opened to full size.
    w,h=sheet.size
    pitch=sheet.pitch
    canvas=Paint(w,h,ss=3,bg=INDIGO)
    q=random.Random(581)
    u=1./pitch
    if pattern:
        dx=.0725;dy=.0621
        for j in range(round(LENGTH/dy)+1):
            for i in range(round(WIDTH/dx)+1):
                x=.021+i*dx+(j%2)*dx*.5+q.uniform(-.003,.003)
                y=.019+j*dy+q.uniform(-.003,.003)
                if WIDTH-.012<x or LENGTH-.016<y:continue
                x=(x-WIDTH*.5-sheet.lo[0])*u
                y=(y-LENGTH*.5-sheet.lo[1])*u
                r=.0136*u*q.uniform(.898,1.132)
                a=(j%2)*.7+q.uniform(-.52,.37)
                center=V(x,y)
                def align(u,v):
                    return center+V(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))*r
                for s in (-1,1):
                    points=[align(s*x,y) for x,y in [(1.85,.63),(1.51,.346),(1.22,.27),(0,0),(-.82,-1.01),(-1.45,-1.12)]]
                    canvas.line(points,'798072',max(.6,r*.099))
                    for x,y,k in [(1.10,.31,1.),(1.49,.38,-.88),(-1.09,-.94,.694)]:
                        canvas.poly([align(s*p,v) for p,v in [(x,y),(x+.276,y-.36*k),(x+.746,y-.476*k),(x+.45,y-.105*k)]],'7b9191')
                petal=q.choice(['c7b68d','bfa875','cabb9b','a4b2b5','d6c2a7','ad9374'])
                flower(canvas,center,r,a,petal,'605a54')
                for s in [-1,1]:
                    flower(canvas,align(s*1.34,s*.906),r*.533,-a,'abb7be','4a5f79',True)
                    x0,y0=align(s*.216,s*1.68)
                    canvas.oval((x0-1.,y0-1.05,x0+1.,y0+1.05),'c8ab7e')
    img=np.array(canvas.image().convert('RGB'),float)
    x=sheet.x;y=sheet.y
    # Double-turned hem. The parallel runs approach the end selvage
    # slightly out of register where the material goes around the corner.
    edge=np.minimum(WIDTH*.5-abs(x),LENGTH*.5-abs(y))
    turns=LENGTH*.5-abs(y)
    sun=random_field(x.shape,25431,[(.192,.511),(.107,2.472),(.064,11.1)])
    a=1.-ramp(edge,.012,.017)
    img+=(rgb('263756')-img)*a[:,:,None]
    for r,k,tone in [(.0039,.00072,'a1a8aa'),(.0131,.0011,'bba17e'),(.0198,.00087,'637984')]:
        stitch=np.exp(-((edge-r)/k)**2)
        img+=(rgb(tone)-img)*stitch[:,:,None]
    for r,k in [(.0261,.001),(.031,.0023)]:
        img+=(rgb('947b5a')-img)*np.exp(-((turns-r)/k)**2)[:,:,None]
    bright=np.clip((img[:,:,0]-50.)/115.,0,1)
    w=np.clip(1.08+sun*.926,0,1.71)
    coat=np.clip(.762+sun*.703+.146*np.sin(x*1200)*np.cos(y*1651),0,1)
    img+=(rgb(INDIGO)-img)*((1.-coat)*bright)[:,:,None]
    img*=w[:,:,None]
    return img
@lru_cache
def weave(pattern,level):
    # 1.37 mm to a texel on a close-up flower. The fine nap repeats
    # independently at the scale of a thread. Six fewer pixels at distance.
    uv=bolt().ref[:,[0,2]]
    sheet=Layout(uv,pitch=.00137,pad=8)
    if not level or level>1:ink=repeat(sheet,pattern)
    else:
        image,s,lo=weave(pattern,0)
        ink=np.array(image.convert('RGB'),float)
    if level>=2:
        img=Image.fromarray(np.rint(ink).clip(0,255).astype('uint8')).resize((77,164),Image.Resampling.LANCZOS).quantize(28,dither=Image.Dither.NONE)
        sc=np.array(img.size)/sheet.size
    else:img,sc=bake(level,sheet,ink,76 if pattern else 32)
    return img,sc/sheet.pitch,sheet.lo
def cloth_mesh(a,f,level,pattern=True):
    img,scale,low=weave(pattern,level)
    uv=(a.ref[:,[0,2]]-low)*scale
    m=Fabric(img,1/scale[0],level,scale=1.262,rough=.881,ao=.047)
    m.relief=1.296
    c=np.tile(rgb('ffffff'),(len(uv),1))
    return finish(m,a,f,uv,c,.681 if level==0 else .476)
