"""Bread baked as small painted studies. Keep the crumb open at a distance.
A slice and a half loaf share the same cut shape, surface and pivot convention.
"""
from mesh import *
from colors import *
from build import part
from scipy.ndimage import gaussian_filter
import random

# The shoulder of a tin loaf puffs out over the straighter side of the tin.
# Coordinates here are millimetres, with the oven crown at negative Z.
outline=[(-51,-23),(-55,-29),(-54,-39),(-47,-50),(-32,-57),(-14,-60),(3,-58),(24,-60),(43,-54),(53,-44),
         (57,-32),(54,-24),(49,-19),(48,8),(48,50),(44,56),(0,56),(-42,56),(-48,49),(-48,4),(-47,-18)]

@lru_cache(None)
def crumb():
    p=Paint(256,256,ss=3)
    r=np.random.default_rng(8765)
    rng=random.Random(32)
    # A warm open crumb and a toasted face. Use a common crust around both.
    for k in range(2):
        x=k*128
        a=r.normal(size=(128,128))
        def fog(n):
            f=gaussian_filter(a,n,mode='wrap')
            return f/f.std()
        y0,x0=np.mgrid[-64:64,-64:64]
        toast=k*(.619+.089*fog(10)-.099*((x0/64)**4+(y0/64)**4))
        golden=np.clip(toast+.051*fog(1)+.045*fog(3),0,1)
        col=rgb('fae1a7')+golden[:,:,None]*(rgb('a95017')-rgb('fae1a7'))
        col*=(1+fog(.48)*.041)[:,:,None]
        p.im.paste(Image.fromarray(np.rint(col).clip(0,255).astype('uint8')).resize((128*p.scale,128*p.scale)),(x*p.scale,0))
        for i in range(1115):
            u=x+2+rng.random()*124
            v=1+rng.random()*125
            r0=.149+1.62*rng.random()**6
            s=rng.uniform(.6,1.5)
            for amt,off,c in [(1.21,.42,'ffe4af'),(1,0,'dbab6b'),(.54,-.291,'b8844a')]:
                rx,ry=r0*amt,r0*s*amt
                p.oval((u-rx,v+off-ry,u+rx,v+off+ry),blend(col[min(127,round(v)),min(127,round(u-x))],tint(c,rng.uniform(.92,1.07)*(.83 if k else 1)), .73 if k else .91))
    a=r.normal(size=(127,256))
    t=np.linspace(0,1,127)[:,None]
    q=np.clip(.14*fog(15)+.113*fog(3)+.038*a+np.sin(t*pi)*.23+.29,0,1)
    col=rgb('ecac57')+(rgb('802c17')-rgb('ecac57'))*q[:,:,None]
    p.im.paste(Image.fromarray(np.rint(col).clip(0,255).astype('uint8')).resize((256*p.scale,127*p.scale)),(0,129*p.scale))
    for j in range(560):
        x=rng.uniform(0,255);y=rng.uniform(131,254);d=.24+rng.random()**4*2.2
        p.oval((x-d,y-d*.49,x+d,y+d*.47),rng.choice(['f2c380','da9541','f4c074','bc6127','944124']))
    p.fill((0,0,12,12),'ffffff')
    return p

def slice_mesh(toasted=True):
    m=Mesh(paint=crumb(),rough=.902,ao=.002)
    n=len(outline)
    rows=[]
    for r,h,c in [(.934,0,'c3833d'),(1,.002,'90502a'),(1,.014,'b36c2f'),(.945,.016,'e3ab61')]:
        ps=[V(x*.001*r,h,z*.001*r) for x,z in outline]
        rows.append((ps,c))
    for j,((a,c),(b,d)) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            k=(i+1)%n
            pts=[a[i],b[i],b[k],a[k]]
            if j==1:
                m.face(pts,'ffffff',uv=uvbox(3+i*249/n,196,249/n,42))
            else:
                m.face(pts,[c,d,d,c])
    for j,side in [(0,-Y),(-1,Y)]:
        pts=rows[j][0]
        for i in range(n):
            ps=[V(0,pts[i][1],0),pts[i],pts[(i+1)%n]]
            uv=[(64+128*int(toasted)+x*1000,64+z*1000) for x,h,z in ps]
            m.face(ps,'ffffff',side,uv=uv)
    return m

def halfloaf():
    m=Mesh(paint=crumb(),rough=.844,ao=.025)
    n=len(outline)
    row=[]
    # Shape the round heel and finish at a fresh, slightly uneven cut.
    for z,r,k in [(-.105,.76,0),(-.098,.945,.085),(-.074,.993,.22),(-.021,1,.53),(.032,.973,.822),(.069,.983,.931),(.102,1,1),(.103,.945,1)]:
        ring=[V(x*.001*r,0. if u==56 and r>=.967 else .056-u*.001*r,z) for x,u in outline]
        row.append((ring,k))
    for j,((a,t),(b,k)) in enumerate(zip(row,row[1:])):
        for i in range(n):
            u=(i+1)%n
            pts=[a[i],b[i],b[u],a[u]]
            if j==len(row)-2:
                m.face(pts,'c47b3e')
            else:
                uv=[(4+s*246,132+nn*120/n) for s,nn in [(t,i),(k,i),(k,i+1),(t,i+1)]]
                col=tint('ffffff',.935-.006*(i%4)) if i>11 else 'ffffff'
                m.face(pts,col,uv=uv,smooth='crust')
    for j,side in [(0,-Z),(-1,Z)]:
        pts=row[j][0]
        for i in range(n):
            ps=[V(0,.056,pts[i][2]),pts[i],pts[(i+1)%n]]
            uv=[(64+x*1000,64+(.056-h)*1000) for x,h,z in ps] if j else [(124+x*1000,192+(.056-h)*1000) for x,h,z in ps]
            m.face(ps,'ffffff',side,uv=uv)
    return m

def butter():
    m=Mesh(rough=.468,ao=.003)
    rows=[]
    for w,d,r,y,c in [(.032,.033,.002,0,'edb339'),(.031,.032,.0018,.001,'fcd45d'),
         (.029,.029,.002,.008,'ffe27b'),(.026,.027,.0015,.009,'ffee98')]:
        rows.append(([V(x,y,z) for x,z in rect(w,d,r)],c))
    for (a,c),(b,d) in zip(rows,rows[1:]):
        for i in range(8):
            j=(i+1)%8
            m.face([a[i],b[i],b[j],a[j]],[c,d,d,c])
    m.face(rows[0][0],'efc74a',-Y)
    m.face(rows[-1][0],'ffea90',Y)
    return m

def shell(opened=False,far=False):
    from kiln import turn
    m=Mesh(rough=.575,ao=.004)
    pale='efc59b'
    tan='d4945e'
    white='fff4d4'
    profile=[(0,0,'a66b43'),(10,3,'b77c4d'),(17,9,tan),
        (21*cos(pi/10) if not far else 20.98,16,'dda16c'),(21.8,24,'e9b482'),(21,34,pale)]
    if not opened:
        profile.extend([(19,41,pale),(15,49,'f7d2a4'),(10,55,'ffdaa8'),(5,58,'f4d1ac'),(0,59,'f2daa9')])
        if far:profile=[profile[i] for i in (0,2,3,5,7,9,10)]
        turn(m,profile,10 if far else 20)
        return m
    # A broken ring of shell, egg white and a concave pool of yolk.
    profile.extend([(18.6,43,pale),(17.4,43,white),(16.5,41.8,white),(14.5,41,white),
        (11.7,40.3,'ffe99b'),(10.7,38.5,'faa220'),(9.5,38.25,'ed8211'),(5.1,38.4,'ffbe23'),(0,38.44,'f9af19')])
    turn(m,profile,20)
    # Preserve a contiguous edge through both sides of the thin shell.
    rng=random.Random(587)
    rim=np.array([rng.uniform(-1,1.6) for i in range(20)])*.001
    for pts,c,*_ in m.faces:
        for q in pts:
            k=round(math.atan2(q[2],q[0])*20/tau)%20
            if q[1]>=.0429:q[1]+=rim[k]*1.5
            elif q[1]>=.0417:q[1]+=rim[k]*.83
            elif q[1]>=.0409:q[1]+=rim[k]*.36
    return m

def eggshell():
    m=Mesh(rough=.62,ao=.003)
    n=14
    rng=random.Random(58)
    cuts=[rng.uniform(-.0018,.0018) for i in range(n)]
    rows=[]
    for d,y,c,a in [(.005,0,'f8c997',0),(.011,.004,'e9ab79',0),(.017,.013,'d39866',1),(.016,.013,ivory,1),(.009,.004,'f9e8c2',0)]:
        rows.append(([V(x*d,y+a*cuts[i],z*d) for i,(x,z) in enumerate(circle(n))],c))
    for (a,c),(b,d) in zip(rows,rows[1:]):
        for i in range(n):
            j=(i+1)%n
            m.face([a[i],b[i],b[j],a[j]],[c,d,d,c])
    m.face(rows[0][0],rows[0][1],-Y)
    m.face(rows[-1][0],rows[-1][1],Y)
    return m

def crumbs():
    m=Mesh(rough=.967)
    rng=random.Random(204)
    for i in range(12):
        a=rng.random()*tau
        x=rng.uniform(.006,.029)*cos(a)
        z=rng.uniform(.01,.043)*sin(a)
        r=rng.uniform(.0007,.0026)
        h=r*rng.uniform(.55,1.16)
        c=rng.choice(['c78942','c78538','e4af5b','b26326','dca063'])
        bottom=[V(x+r*u,0,z+v*r) for u,v in circle(3,a)]
        for j in range(3):
            m.face([bottom[j],V(x,h,z),bottom[(j+1)%3]],c)
        m.face(bottom,c,-Y)
    return m

def make(add):
    add('tin-slice','Tin loaf slice','Food','baker bakery loaf tin bread toast breakfast crumb crust sandwich wheat flour slice',
        'A slice with two high shoulders, a toasty edge and butter room in the middle. The crumb is level at 16 mm.',
        slice_mesh,(26,42),base=('toast','Toasted'),states=[('fresh','Fresh bread','A soft pale slice with the same cut and crust.',lambda:slice_mesh(False))])
    add('tin-loaf','Half a tin loaf','Food','bread bake loaf tin white slice flour kitchen sandwich cafe bakery shop',
        'A round heel, high shoulders and an open cut face. The shape and painted crumb match the loose slices.',halfloaf,(28,20))
    add('butter-pat','Pat of butter','Food','dairy yellow butter toast breakfast portion',
        'One small square cut from a block. The lower edge is just beginning to soften.',butter,(37,29))
    add('brown-egg','Brown egg','Food','egg soft boiled yolk breakfast shell baking spoon opened food',
        'A warm brown shell, broad end down. For the matching sprigged eggcup, lift it 42 mm off the table.',
        shell,(20,33),base=('whole','Whole'),states=[('opened','Soft boiled','The cap is off, with white and yellow visible inside a jagged ring of shell.',lambda:shell(True)),
        ('distant','Distant','Simplified whole egg for baskets, flats or a larder.',lambda:shell(False,True))])
    add('shell-cap','Eggshell cap','Food','breakfast cut boiled egg shell cracked top half kitchen',
        'The little broken cap of a brown egg. Rests on the round end with the cut edge up.',eggshell,(25,38))
    add('bread-crumbs','Scattered crumbs','Food','toast crumbs bread pastry breakfast debris scatter surface dressing',
        'A palm-width scatter for the bottom of a plate. Keep each group close to the bread.',crumbs,(21,45))
    add('buttered-toast','Buttered toast','Food','toast butter breakfast bread hotel bakery pat hot',
        'A pat resting slightly off centre on one slice of toast.',[part('tin-slice'),part('butter-pat',-.004,.016,.006,17)],(26,43))
    add('soft-boiled','Soft-boiled egg','Food','boiled soft breakfast egg cup yolk porcelain kitchen hotel',
        'Brown shell in a blue and white eggcup. The wider part of the egg catches the inner edge of the cup.',
        [part('sprig-eggcup'),part('brown-egg',0,.042,state='opened')],(27,31))
