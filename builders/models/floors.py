"""Two metre floor courses. Smooth repeating tangents, no stacked material layers."""
from finish import *
from colors import *
from surfaces import board
import random

def noise(size,seed=11):
    rng=np.random.default_rng(seed)
    a=rng.normal(0,1,(size,size))
    def octave(d):
        b=gaussian_filter(a,d,mode='wrap')
        return b/np.std(b)
    return octave(1)*.54+octave(8)*.4+octave(24)*.46

def flooring_orm(rough,ao):
    # Roughness varies more slowly than pigment. Use one texel to four colour samples.
    def half(a):
        return np.round(np.array(a).reshape(256,2,256,2).mean(axis=(1,3))*31)/31
    return matte(half(rough),half(ao))

def quantise(rgb):
    return Image.fromarray(np.rint(rgb).clip(0,255).astype('uint8')).quantize(224,dither=Image.Dither.NONE)

@lru_cache(None)
def plank_floor():
    size=512
    h=32
    rng=random.Random(48)
    p=Paint(size,size,ss=3,bg='653924')
    y,x=np.mgrid[0:size,0:size]+.5
    d=np.minimum(y%h,h-y%h)
    for i in range(16):
        yy=i*h
        end=32+64*((i*3)%8)
        a=rng.choice(['985f3e','915e46','88533c','8c593e','90563d','875133','875837'])
        # Whole painted planks wrap across the tile boundary.
        q=Paint(size,32,ss=3,bg=a)
        board(q,(0,0,size,h),a,rng,2,ends=True,nails=[6,126,254,382,506])
        q.line([(1,h-.4),(511,h-.4)],tint(a,.41),1.2)
        for k in range(12):
            u=rng.uniform(2,480);v=rng.uniform(5.6,28);w=rng.uniform(3,47)
            q.line([(u,v),(u+w,v+rng.uniform(-.6,.6))],tint(a,rng.uniform(1,1.4)),rng.uniform(.33,.89))
        p.im.paste(q.im,(end*p.scale,yy*p.scale))
        p.im.paste(q.im,((end-size)*p.scale,yy*p.scale))
        k=(y>=yy)&(y<yy+h)
        dd=np.abs(x-end)
        d[k]=np.minimum(d[k],np.minimum(dd,size-dd)[k])
    rgb=np.array(p.im.resize((size,size),Image.Resampling.LANCZOS),float)
    cloud=noise(size,27)
    bright=rgb.mean(axis=2)
    wear=(bright-gaussian_filter(bright,3,mode='wrap'))/42
    grooves=np.maximum(0,1-d/2.1)**1.55
    rgb*=1+cloud[:,:,None]*.044
    z=-.0041*grooves+.00019*wear+.00016*cloud
    rough=.663+.041*cloud-.114*wear+.13*grooves
    return quantise(rgb),normals(z),flooring_orm(np.round(rough*22)/22,1-.27*grooves)

@lru_cache(None)
def quarry():
    size=512
    rng=random.Random(73)
    # Square edges are clipped irregularly by the glazing tongs.
    p=Paint(size,size,ss=2,bg='7d6856')
    for j in range(10):
        for i in range(10):
            h=size/10
            x=i*h
            y=j*h
            w=h-2.5
            c=tint(rng.choice(['b76743','a54e32','93412d','bb6d46','b55e37','9c4a33','b26547']),rng.uniform(.95,1.04))
            p.fill((x+.95,y+1.1,x+h-1.1,y+h-1.2),tint(c,.74))
            p.grad((x+2,y+1.3,x+w+1.2,y+w+.85),tint(c,1.036),tint(c,.982),axis=i%2)
            for t in range(4):
                a,b=(x+1 if t&1 else x+h-1),(y+1 if t&2 else y+h-1)
                l=rng.uniform(.46,3.4)
                p.poly([(a,b),(a+l*(1 if t&1 else -1),b),(a,b+l*(1 if t&2 else -1))],'836958')
            for t in range(rng.randrange(3,15)):
                a=x+rng.uniform(3,49)
                b=y+rng.uniform(3,49)
                r=rng.uniform(.14,.74)
                p.oval((a-r,b-r,a+r,b+r),tint(c,rng.choice([.74,1.25])))
    y,x=np.mgrid[0:size,0:size]+.5
    h=size/10
    d=np.minimum(np.abs(x%h-h*.5)*-1+h*.5,np.abs(y%h-h*.5)*-1+h*.5)
    gro=np.clip(1.29-d*.46,0,1)
    cloud=noise(size)
    rgb=np.array(p.im.resize((size,size),Image.Resampling.LANCZOS),float)
    rgb*=1+.051*cloud[:,:,None]
    return quantise(rgb),normals(-gro*.0034+cloud*.00024),flooring_orm(np.round((.66+gro*.25+cloud*.043)*18)/18,1-.26*gro)

@lru_cache(None)
def mosaic():
    n=512
    p=Paint(n,n,ss=3,bg='837465')
    rng=random.Random(63)
    high=Image.new('L',p.im.size,32)
    d=ImageDraw.Draw(high)
    def poly(pts,c):
        pts=np.array(pts)
        pts=pts*.948+pts.mean(axis=0)*.052
        p.poly(pts,tint(c,rng.uniform(.93,1.05)))
        d.polygon(p.coords(pts),220)
    apple='448177'; chalk='edd7a1'; dark='215253'
    # A pinwheel of kites at each intersection of the diagonal field.
    for j in range(9):
        for i in range(9):
            x=i*64;y=j*64
            def at(points,c):
                poly(V(x,y)+points,c)
            at([(-13,0),(0,-13),(13,0),(0,13)],'ca773f')
            for k in range(4):
                r=k*pi/2
                B=np.round(np.array([[cos(r),sin(r)],[-sin(r),cos(r)]]))
                at(np.array([(13,0),(23,10),(10,23),(0,13)])@B,dark)
                at(np.array([(13,0),(32,-19),(32,19)])@B,chalk)
            # Four leaves in each square.
            cx,cy=x+32,y+32
            for k in range(4):
                r=k*pi/2
                B=np.round(np.array([[cos(r),sin(r)],[-sin(r),cos(r)]]))
                poly(V(cx,cy)+np.array([(-22,-9),(-9,-22),(0,-13),(0,0),(-13,0)])@B,apple if k%2 else dark)
            for k in range(4):
                r=k*pi/2
                B=np.round(np.array([[cos(r),sin(r)],[-sin(r),cos(r)]]))
                # Cut cream leaves laid into the green hearts, point to point.
                def detail(pts,c):
                    q=V(cx,cy)+np.array(pts)@B
                    p.poly(q,c)
                detail([(-2,-3),(-10,-5),(-15,-12),(-14,-14),(-9,-13),(-5,-9)],'173735')
                detail([(-3.5,-4.5),(-9,-6),(-13,-12),(-12,-12.6),(-8,-11),(-5,-8)],'e3c580')
            p.oval((cx-3,cy-3,cx+3,cy+3),'d28c49')
    z=np.array(high.resize((n,n),Image.Resampling.LANCZOS),float)/255
    c=noise(n)
    rgb=np.array(p.im.resize((n,n),Image.Resampling.LANCZOS),float)*(1+.026*c[:,:,None])
    return quantise(rgb),normals(.002*z+c*.00009),flooring_orm(np.round((.84-.38*z+.035*c)*21)/21,.83+.17*z)

def make(add):
    def surface(k,name,tags,about,maps):
        add(k,name,'Materials',tags+' repeat tile 2m floor material normal roughness',
            about+' A 2 m square with its top at the pivot. Repeat on X and Z.',
            lambda:tile(maps()),(24,49),base=('relief','Full material'),states=[
            ('distant','Distant','Half-size colour sheet only, with the same repeat and alignment.',lambda:tile(maps(),flat=True))],
            summary='One plane. Embedded colour, tangent-space normal, occlusion and roughness maps with repeating UVs.')
    surface('oak-course','Nailed oak floor','floorboard plank oak wood knot reclaimed woodwork rustic workroom wooden',
        'Staggered plank ends, dark nail heads and rubbed high grain.',plank_floor)
    surface('red-quarry','Quarry tile floor','clay red kitchen tile terracotta yard workshop ceramic tiles fired',
        'Warm, irregularly fired squares with worn corners and recessed grout.',quarry)
    surface('fan-mosaic','Green fan mosaic','mosaic tile hotel hallway cafe ceramic mint green tesserae porch',
        'Dark and pale green fans around little copper diamonds.',mosaic)
