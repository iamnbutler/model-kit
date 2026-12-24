"""Moulded sweet dish. Eight shells drawn from one returning profile.
The slip follows each flute. Preserve the foot and the bottom of the well
exactly in each representation. The texture never bakes in a light direction.
"""
from pavers import Ground,ramp,Pixels,matte,quantise,normals
from mesh import *
from scipy.ndimage import gaussian_filter

A,B=93.8,71.19
RATIO=B/A
WELL=7.21
PATTERN=(207.,158.4)
# A short rounded return outside, a fine pin line just inside the gold.
OUT=[(0.,2.82),(37.6,2.82),(42.87,2.31),(43.92,.446),(44.92,0.),
    (50.23,0.),(51.19,.43),(52.63,3.02),(58.93,4.73),(66.42,7.27),
    (72.23,10.27),(82.08,16.32),(88.46,18.314),(92.81,19.04),(93.8,20.371)]
IN=[(93.54,21.648),(92.37,22.431),(89.25,22.374),(84.05,21.51),
    (78.31,19.38),(69.19,13.691),(64.17,10.54),(60.049,8.627),(56.532,7.524),
    (53.63,WELL),(0.,WELL)]
def choices(level=0):
    if level==0:
        ii=[0,2,3,4,5,7,8,10,11,13,14]; jj=[0,1,2,4,5,7,9,10];n=48
    if level==1:
        ii=[0,2,4,5,7,10,14]; jj=[1,4,5,9,10];n=32
    if level==2:
        ii=[0,4,5,10,14]; jj=[1,4,9,10];n=16
    return [OUT[i] for i in ii],[IN[i] for i in jj],n

def plan(n,size):
    w,h=size
    z,x=np.mgrid[:h,:w]+.5
    return (x/w-.5)*PATTERN[0],(z/h-.5)*PATTERN[1]
def print_(level=0,alter=None):
    w,h=[(768,592),(304,232),(128,98)][level]
    x,z=plan(level,(w,h))
    r=np.hypot(x,z/RATIO)
    t=np.arctan2(x,z/RATIO)
    def noise(seed,s=0.):
        q=np.random.default_rng(seed).normal(size=x.shape)
        if s>0.:q=gaussian_filter(q,s)
        return q/q.std()
    grain=noise(493)
    plume=noise(394,1.13)
    cloud=noise(267,5.31)
    lake=noise(163,11.21)
    m=rgb('f8edda')+(rgb('cbdacb')-rgb('f8edda'))*(.21*ramp(r+1.9*cloud,50.,67.))[:,:,None]
    m*=1.+(.003*grain+.0023*cloud+.003*lake)[:,:,None]
    glaze=.236+.008*cloud+.003*grain
    depths=(plume*.0037+cloud*.0048+lake*.0031)
    metallic=np.zeros_like(r)
    u=r+.078*plume+.056*cloud+.087*lake+.106*np.cos(t*9.)
    width=PATTERN[0]/w
    def brush(q,c):
        q=np.clip(q,0.,1.)[:,:,None]
        m[:]+=(rgb(c)-m)*q
    def fill(dist):return 1-ramp(dist,-.67*width,.67*width)
    def wash(q,c):
        brush(q*(.876+.029*grain+.042*plume+.059*cloud+.017*lake),c)
    def band(a,b,dist=None):
        v=u if dist is None else dist
        return fill(np.maximum(a-v,v-b))
    brush(band(62.91,89.17)*(.837+.03*cloud),'d8e6da')
    wash(band(60.57,61.52)+band(62.78,63.7)+band(88.12,89.41),'42746b')
    # Gently lobed double gold line. Keep glaze in the thin interruption.
    gilt=band(89.75,90.47)+band(91.5,96.8)+band(57.98,58.73)
    wash(gilt,'d49541')
    brush(gilt*(.72+.12*plume+.087*cloud),'efbd6a')
    metallic+=gilt*.768
    glaze+=gilt*(.07*cloud+.041*grain+.021)
    d=(t*8/tau+.5)%1.-.5
    tx=d*78.*tau/8+.093*plume+.086*cloud+.069*lake
    y=u-76.72
    # A narrow trailing stem with leaves, buds and stippled berries.
    twig=3.12*np.sin(t*8)+1.78*np.sin(t*16)-3.04
    wash(fill(abs(y-twig)-.42),'285c52')
    def leaf(dx,dy,a,b,angle,c,k=.43):
        p=(tx-dx)*cos(angle)+(y-dy)*sin(angle)
        q=(y-dy)*cos(angle)-(tx-dx)*sin(angle)
        shape=abs(q-k*(p/a)**2)-b*np.sqrt(np.clip(1.-(p/a)**2,0,1))*(1.-.32*abs(p/a))
        mask=fill(np.maximum(shape,abs(p)-a))
        wash(mask,c)
        wash(mask*fill(abs(q-.43)-.16)*.8,'ecd08b')
        depths[:]+=mask*.018
    for xx,yy,a,b,ang,c in [
        (11.8,-1.23,5.3,2.43,-.47,'376659'),(10.72,4.54,5.8,2.06,.26,'497f69'),
        (-10.33,4.16,5.91,2.59,-.76,'4f8366'),(-11.57,-4.39,5.75,2.27,.47,'366452'),
        (21.2,-4.98,3.84,1.4,-.73,'3f7366'),(26.341,-.13,3.92,1.73,.744,'32725e'),
        (-24.337,-1.53,4.471,1.88,-.83,'376459'),(-19.31,-5.89,3.647,1.51,.616,'538563')]:
        leaf(xx,yy,a,b,ang,c)
    for dx,dy,rad in [(-21.91,4.03,1.971),(-18.05,1.949,1.636),(19.12,4.781,2.043),(22.762,2.24,1.52)]:
        w0=np.hypot(tx-dx,y-dy)
        wash(fill(w0-rad),'973447')
        wash(fill(w0-rad*.58),'cf5057')
        brush(fill(np.hypot(tx-dx+.23,y-dy+.46)-.442),'f4af79')
    def flower(dx,dy,size,twist):
        a=(tx-dx)/size;b=(y-dy)/size
        rho=np.hypot(a,b)
        ang=np.arctan2(a,b)+twist+.0193*cloud
        p=(ang*5/tau+.5)%1-.5
        petal=(rho-(6.94+.919*np.cos(5*ang)-.678*np.cos(10*ang)-.216*np.cos(15*ang)))+.096*plume
        outline=fill(size*(petal-.298))
        wash(outline,'972a43')
        wash(fill(size*(petal+.74)),'e5625f')
        wash(fill(size*(petal+1.71))*ramp(rho,1.81,5.76),'f39978')
        wine=fill(size*(np.hypot(a,b*.83)-4.21-.75*np.cos(ang*5-1.72)))
        wash(wine,'c63448')
        wash(fill(size*(abs(p)*rho-1.1))*(1-ramp(rho,2.87,5.21)),'7e263d')
        wash(fill(size*(rho-(2.114+.236*np.cos(9*ang)))),'f4c776')
        wash(fill(size*(rho-.834)),'61362a')
        wash(fill(size*(np.hypot((ang*8/tau+.5)%1-.5,(rho-2.)*.46)-.211)),'74452b')
        depths[:]+=.033*outline+.016*wine
    flower(0.,-.443,1.08,.284)
    flower(29.49,3.804,.414,-.476)
    brush(fill(abs(y-9.698)-.453)*ramp(np.cos(t*48),.23,.51),'336553')
    # A small plane patch is reserved for bare clay on the outside.
    clip=(x<-.437*PATTERN[0])&(z<-.426*PATTERN[1])
    m[clip]=rgb('ffffff')
    metallic[clip]=0
    depths[clip]=0
    glaze[clip]=.352
    if alter:alter(x,z,m,glaze,depths,metallic,level)
    image=quantise(m)
    if level==2:return image,None,None
    # Keep the glaze coarse. Filter normals and metal at the same scale
    # to keep the rim from glinting on and off with the camera distance.
    def half(a):return a.reshape(h//2,2,w//2,2).mean(axis=(1,3))
    orm=matte(np.round(half(glaze)*55.)/55.,metal=np.round(half(metallic)*31)/31.)
    normal=normals(half(depths),width*2.,sigma=.516,wrap=False) if not level else None
    return image,normal,orm
@lru_cache(None)
def paper(level):return print_(level)

def mould(r,h,t):
    s=ramp(r,55.12,94.)
    d=-2.337*cos(t*8.)-.662*cos(16*t)+1.72
    q=r+s*d
    crest=.489*(.96-cos(8*t))-.294*cos(16*t)
    return .001*V(q*sin(t),h+s*crest,RATIO*q*cos(t))
def dish(level=0,maps=None):
    from finish import Surface
    image,normal,orm=paper(level) if maps is None else maps
    m=Surface(paint=Pixels(image),normal=normal,orm=orm,repeat=False,rough=.259,ao=.007)
    size=np.array(image.size)
    out,inner,n=choices(level)
    profile=out+inner
    rows=[]
    for j,(r,h) in enumerate(profile):
        # Use the same analytical tangent at the seam. Flatten the base
        # and well, and split the normal at the unglazed foot.
        loop=[]
        inside=j>=len(out)
        for k in range(n):
            t=tau*k/n
            p=mould(r,h,t)
            o=mould(r,h,t+.0001)-mould(r,h,t-.0001)
            if r==0.:o=X
            if j in (0,len(profile)-1):
                q=Y if inside else -Y
            else:
                a=p-mould(*profile[j-1],t)
                b=mould(*profile[j+1],t)-p
                direction=unit(unit(a)+unit(b))
                q=unit(np.cross(o,direction))
                if j==len(profile)-2:q=Y
                if j==1:q=-Y
            loop.append((p,q, np.array([.5+sin(t)*r/PATTERN[0],.5+cos(t)*r*RATIO/PATTERN[1]])*size))
        rows.append(loop)
    for j in range(len(rows)-1):
        bright=j>=len(out)-1
        foot=profile[j][1]==profile[j+1][1]==0.
        for i in range(n):
            k=(i+1)%n
            square=[rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]]
            if not j:square.pop(1)
            if j==len(rows)-2:square.pop(2)
            pos,q,uv=zip(*square)
            c='ffffff'
            if not bright:
                uv=[size*np.array([.036,.035])]*len(pos)
                c='bda181' if foot else 'dfc5a3' if min(profile[j][1],profile[j+1][1])<1. else 'efe2cd'
                if foot or j==0:q=[-Y]*len(pos)
            m.face(pos,c,uv=uv,norm=q)
    return m

def make(add):
    add('eglantine-dish','Briar rose dish','Kitchen',
        'dish roses briar wild flowers oval moulded dessert sweets gold rim cream china kitchen',
        'A shallow oval dessert dish with a trailing stem, eight roses, a rolled gold edge and a flat centre 7.21 mm above the table.',
        dish,(-11,52),base=('glazed','Glazed'),states=[
          ('table','Table','A lighter mould with the roses and glints on the rim.',lambda:dish(1)),
          ('distant','Distant','A small colour transfer on a sixteen-sided outline.',lambda:dish(2))],
        summary='The mould flutes the wall under the painted border. All levels retain the foot, a flat floor and eight scallops.')
