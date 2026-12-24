"""Interior lining. A pair spans one lime bay. One texture, one draw.
The small two-colour block is cut from elliptical lobes and rolling
arcs at print scale. Matching edges include their bleed in the atlas."""
from mesh import *
from build import part
BAY=1.464
HEIGHT=2.928
PAPER=.002
START=.952
END=2.792
PITCH='203638';REED='3a5350';REVEAL='2b4144';LINING='586a5b'
TEAL='45615a';SLATE='293f43';MID='405955'
BACK='385054';GLINT='ebbb72';INK='c1874c'
SILK='d4cfb3';FIELD='c4c0a6';WAVE='b5baa3';DOT='b99f76'
def bell(p,x,y):
    def pts(row):return np.array([x,y])+np.array(row)
    def path(row,c=FIELD,w=1.21):p.line(pts(row),c,w)
    def dot(a,b,r,c=DOT):p.oval((x+a-r,y+b-r,x+a+r,y+b+r),c)
    # The two opposite ogees join at the shoulders of the next block.
    u=np.linspace(-1.,1.,61)
    v=29.5+25.*u
    for i in [-1,1]:
        arc=16.+16.*np.sin(u*pi*.5)
        path(np.c_[i*arc,v],FIELD,1.25)
        path(np.c_[i*arc,v-2.25],WAVE,.76)
        leaf=np.array([(2.,1.),(7.,-4.),(9.,-11.),(13.,-13.),(14.,-16.),(9.,-15.),
                 (8.,-10.),(4.,-6.),(0.,-9.),(0.,-3.)])
        p.poly(pts(leaf*[i,1]),WAVE)
        path([(3.*i,-3.),(7.*i,-8.),(11.*i,-14.)],SILK,.93)
        path([(0.,0.),(3.*i,5.),(8.*i,7.),(11.*i,5.),(11.*i,2.),(9.*i,1.)],WAVE,.95)
        dot(i*9.5,1.5,1.45,WAVE)
        dot(i*15.,-4.,1.27,FIELD)
    dot(0.,-10.,2.,DOT)
    dot(0.,0.,1.6)
    dot(0.,10.,1.)
    dot(0.,16.,1.9,WAVE)
    path([(0.,16.),(0.,20.)],WAVE,1.12)
    dot(0.,20.,.95,WAVE)
def printblock(low=False):
    # The pattern occupies the right 192 by 200 pixels, with a
    # 12-pixel bleed for the adjoining repeat. Colour the rails with
    # vertices from a quiet margin of the same sheet.
    p=Paint(256,256,4)
    p.fill((29,0,256,256),SILK)
    for j in range(-1,7):
        for k in range(-2,5):bell(p,48+64*k+32*(j%2),28+50*j)
    src=np.asarray(p.image().convert('RGB')).astype(float)
    z,x=np.mgrid[:256,:256]
    a=(x-48)%192;b=(z-28)%200
    noise=np.random.default_rng(4361).normal(0,1.44,(200,192))
    effect=noise[b,a]+1.45*np.sin(tau*(a/48.+b/100.))+.9*np.sin(tau*b*.25)
    src[x>=30]=np.clip(src[x>=30]+effect[x>=30,None],0.,255.)
    p.im=Image.fromarray(np.uint8(src))
    if low:p.size=(128,128)
    return p
def plain():
    # At the opposite end of the gallery the entire half-bay is
    # about 60 pixels across. Keep the openings and rail depths
    # but use a 64 by 128 sheet for the painted bevels.
    p=Paint(64,128,4)
    def face(a,b,c):
        p.fill((0.,128*(1.-b/HEIGHT),64,128*(1.-a/HEIGHT)),c)
    face(0.,HEIGHT,REED)
    face(.022,.076,SLATE);face(.076,.092,LINING)
    face(.891,.921,INK);face(.925,.952,REVEAL)
    # Reduce the very same six repeats into the centre part of the sheet.
    patch=printblock().im.crop((48,28,240,228))
    lo=round((1.-END/HEIGHT)*p.im.height)
    height=round((1.-START/HEIGHT)*p.im.height)-lo
    for x in [0,128]:
        for i in range(3):
            begin=round(i*height/3)
            stop=round((i+1)*height/3)
            pic=patch.resize((128,stop-begin),Image.Resampling.LANCZOS)
            p.im.paste(pic,(x,lo+begin))
    face(2.797,2.816,INK);face(2.853,2.892,SLATE);face(2.901,2.928,MID)
    for i in range(4):
        a=i*16.
        for inset,c in [(1.,LINING),(1.5,PITCH),(2.25,TEAL),(3.1,MID)]:
            p.fill((a+inset,90.55+inset,a+16.-inset,122.01-inset),c)
    m=Mesh(paint=p,rough=.819)
    path=[(0.,.042),(.856,.025),(.927,.046),(START,PAPER),(END,PAPER),(2.889,.061),(HEIGHT,.055)]
    w=BAY*.5
    for (a,z),(b,r) in zip(path,path[1:]):
        u=(1.-b/HEIGHT)*128;v=(1.-a/HEIGHT)*128
        m.face([V(-w,a,z),V(w,a,z),V(w,b,r),V(-w,b,r)],'ffffff',Z,uv=uvbox(0.,u,64,v-u))
        for i in (-1,1):
            x=i*w
            m.face([V(x,a,0.),V(x,a,z),V(x,b,r),V(x,b,0.)],
                   '9ca2a1',X*i,uv=[(0,v),(0,v),(0,u),(0,u)])
    for h,c in [path[0],path[-1]]:
        m.plane(V(0.,h,c*.5),BAY,c,'b8aca4',Y if h else -Y)
    return m

def room(level=0):
    if level==2:return plain()
    m=Mesh(rough=.811,paint=printblock(level>0))
    w=BAY
    def strip(a,b):
        y,d,c=a
        u,e,f=b
        v=V(0.,d-e,u-y)
        if not np.any(v):return
        m.face([V(-w/2,y,d),V(w/2,y,d),V(w/2,u,e),V(-w/2,u,e)],[c,c,f,f],v)
    def rail(profile):
        for a,b in zip(profile,profile[1:]):
            strip(a,b)
            if b[0]!=a[0]:cap(a,b)
    def cap(a,b):
        # Short returns stop at the plaster. They also close the last
        # module at a reveal or the end of the run.
        y,z,c=a;u,v,k=b
        for t in [-1.,1.]:
            x=t*w*.5
            m.face([V(x,y,.0),V(x,y,z),V(x,u,v),V(x,u,.0)],REVEAL,t*X)
    skirting=[(0.,.042,PITCH),(.036,.042,REVEAL),(.039,.039,TEAL),(.042,.034,REED),(.075,.034,MID),
              (.084,.031,PITCH),(.089,.031,TEAL),(.095,.025,MID),(.137,.025,REVEAL)]
    plate=[(.851,.025,REVEAL),(.864,.029,LINING),(.874,.029,TEAL),(.886,.034,REVEAL),
           (.893,.034,PITCH),(.896,.036,INK),(.901,.036,GLINT),(.91,.038,SLATE),
           (.914,.046,REED),(.927,.046,TEAL),(.933,.041,LINING),(.933,.01,PITCH),(.939,.01,REVEAL),
           (START,.005,BACK),(START,PAPER,'f8f5e7')]
    cornice=[(END,PAPER,'f4f4ea'),(END,.012,REVEAL),(2.804,.014,TEAL),(2.813,.014,INK),(2.819,.014,GLINT),
        (2.829,.017,PITCH),(2.85,.028,MID),(2.871,.048,REED),(2.881,.053,PITCH),
        (2.887,.061,TEAL),(2.907,.061,SLATE),(2.913,.055,LINING),(HEIGHT,.055,PITCH)]
    def sequence(values,ids):
        return values if not level else [values[i]for i in ids]
    rail(sequence(skirting,(0,4,7,8)))
    rail(sequence(plate,(0,4,6,9,11,14)))
    rail(sequence(cornice,(0,3,4,7,9,-1)))
    cap(skirting[-1],plate[0])
    cap(plate[-1],cornice[0])
    strip((0.,0.,PITCH),skirting[0])
    strip(cornice[-1],(HEIGHT,0.,PITCH))
    # Each inset panel has four slanted faces cut out of the rail
    # surface. No back plane behind them. Treat the slip of reflected
    # light under the moulding as the last part of the bevel.
    for j in range(4):
        X0=(j-1.5)*w/4.
        y0=.494
        knots=[(0.,.025,MID),(.027,.025,TEAL),(.032,.033,LINING),(.039,.033,TEAL),
          (.043,.021,REVEAL),(.052,.016,PITCH),(.061,.016,REVEAL),(.075,.023,MID),(.084,.023,TEAL)]
        rows=sequence(knots,(0,1,5,7))
        def border(pad,d,_):
            y=(.357-pad*1.391)
            x=w/8.-pad
            return [V(X0+a*x,y0+b*y,d)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for (a,t,g),(b,z,c)in zip(rows,rows[1:]):
            u,v=border(a,t,g),border(b,z,c)
            for i in range(4):
                k=(i+1)%4
                tone=[1.135,1.047,.87,.926][i]if t!=z else 1.
                m.face([u[i],u[k],v[k],v[i]],[tint(h,tone)for h in [g,g,c,c]],Z)
        m.face(border(*rows[-1]),[REED,MID,TEAL,TEAL],Z)
    z=1/(1+level)
    for i in range(2):
        for j in range(3):
            x=(i-.5)*w*.5;y=START+(j+.5)*(END-START)/3.
            m.plane(V(x,y,PAPER),w*.5,(END-START)/3.,'ffffff',uv=uvbox(48*z,28*z,192*z,200*z))
    return m
def addlining(l=0):
    state=[None,'room','distant'][l]
    return [part('lime-wall',state=state)]+[part('sprig-lining',s*.5*BAY,state=state)for s in [-1.,1.]]
def make(add):
    add('sprig-lining','Sprig paper and dado','Architecture',
        'panel wall dado moulding wainscot lining trim rail skirting wallpaper stencil green wood cornice frieze period',
        'A half bay of painted joinery and a hand-blocked climbing sprig. 1.464 m wide by 2.928 m high. Repeat along X against a straight wall. Pivot centred at floor level on the back plane.',
        room,(18.,6.),base=('near','Raised panels'),states=[
            ('room','Room','Simpler mouldings and a half-size print.',lambda:room(1)),
            ('distant','Distant','A 64 × 128 print with the rails in silhouette.',lambda:room(2))])
    add('sprig-wall', 'Panelled wall', 'Architecture',
        'architecture bay wall dado wallpaper room interior gallery panels wainscot plaster cornice painted low-poly',
        'Two sections of paper and panelling on the inside of a solid plaster bay, facing +Z. Extend by 2.928 m along X.',
        addlining(0), (34, 14),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'Two sections of paper and panelling on the inside of a solid plaster bay, facing +Z. Extend by 2.928 m along X.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', addlining(1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', addlining(2)),
        ])
