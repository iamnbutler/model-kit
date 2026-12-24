"""A modest wall glass. The same UV atlas carries exposed metal and
some soft edge losses. Reflection belongs to the host renderer. No
photograph, room, sky or illumination is part of this asset.
"""
from finish import *
from pavers import ramp,cloud
from closework import quantise
PORT=278.
CENTRE=741.
RADIUS=62.
INSET=44.
THICK=31.
WOOD=V(8.,8.)
GOLD=V(8.,32.)
def contour(n,corner,inset=0.,z=0.):
    a,b=PORT-inset,RADIUS-inset
    p=[V(PORT-RADIUS+b*cos(t),RADIUS+b*sin(t),z)for t in np.linspace(-pi/2.,0.,corner+1)]
    p+=[V(a*cos(t),CENTRE+a*sin(t),z)for t in np.linspace(0.,pi,n+1)]
    p+=[V(-PORT+RADIUS+b*cos(t),RADIUS+b*sin(t),z)for t in np.linspace(pi,1.5*pi,corner+1)]
    return np.array(p)*.001
def mapuv(p):
    return np.column_stack((p[:,0]*416+144.,249.-p[:,1]*239.))
@lru_cache
def silvered():
    n=256
    y,x=np.mgrid[:n,:n]+.5
    u=(x-144.)/.416
    v=(249.-y)/.239
    streak=cloud(n,478,[(.447,1.54),(.396,.782),(.396,17.2)])
    grain=cloud(n,29,[(.674,.41),(.683,.462),(.713,2.13)])
    cut=cloud(n,12,[(.399,1.73),(.889,7.344),(.282,.56)])
    f=PORT-INSET-np.hypot(u,np.maximum(0.,v-CENTRE))
    f=np.minimum(f,v-INSET)
    corner=RADIUS-INSET-np.hypot(np.maximum(abs(u)-(PORT-RADIUS),0.),np.maximum(RADIUS-v,0.))
    f=np.where(v<RADIUS,corner,f)
    age=1.-ramp(f+4.1*streak,-4.,19.)
    pin=ramp(cut*.72+.61*grain+age*1.994,2.77,3.781)
    loss=np.maximum(pin,.146*age)
    tint=np.ones((n,n,3))*rgb('d9e4eb')+streak[:,:,None]*1.4
    tint+=(rgb('684a35')-tint)*loss[:,:,None]
    rough=np.round(255*(.076+.016*streak+.394*loss)).clip(8.,242.)/255.
    metal=.958-.688*loss
    for y0,y1,r,m in [(0,20,.496,0),(20,n,.33,.78)]:
        tint[y0:y1,:21]=255.
        metal[y0:y1,:21]=m
        rough[y0:y1,:21]=r
    return quantise(tint),matte(rough,metal=metal)
def mirror(l=0):
    n=(20,12,8)[l];corner=(4,2,1)[l]
    base,sheet=silvered()
    size=(256,104,36)[l]
    def npot(im):
        if l==0:return im
        return im.convert('RGB').resize((size,size),Image.Resampling.LANCZOS).quantize(74,dither=Image.Dither.NONE)
    m=Surface(ao=.026 if not l else 0.,rough=.84,paint=Pixels(npot(base)),orm=npot(sheet),repeat=False)
    # Inset from the outer rim, projection from wall, tone, finish.
    arr=[(0,0,'55321f',WOOD),(0,22,'78422f',WOOD),(1.7,25,'b06d48',WOOD),
     (3.,25,'693623',WOOD),(4.5,23,'532f24',WOOD),(11,30,'c27348',WOOD),
     (15.,31,'a95638',WOOD),(19.,30,'80402b',WOOD),(26.,22,'683326',WOOD),
     (28.,20,'412820',WOOD),(32.,20,'603820',WOOD),(34.5,24,'b58a43',GOLD),
     (36.,25,'ffdf91',GOLD),(39.,24,'e9ad65',GOLD),(41.,21,'aa7542',GOLD),
     (42.,14.7,'5a331a',WOOD),(44.,12.94,'c4a368',GOLD)]
    if l==1:arr=[arr[i]for i in (0,1,3,6,8,10,12,14,16)]
    if l==2:arr=[arr[i]for i in (0,1,6,10,12,16)]
    ring=contour(n,corner)
    first=ring
    for inset,z,c,uv in arr[1:]:
        q=contour(n,corner,inset,z)
        for i in range(len(ring)):
            j=(i+1)%len(ring)
            m.face([ring[i],ring[j],q[j],q[i]],c,uv=[uv*size/256.]*4)
        ring=q
    m.face(first,'614231',-Z,uv=[WOOD*size/256.]*len(ring))
    m.face(ring,'ffffff',Z,uv=mapuv(ring)*size/256.)
    return m
def make(add):
    add('silver-arch','Silvered arch mirror','Furniture',
     'looking glass mirror silver reflection arch wall walnut gilded washstand wardrobe dressing room bedroom hallway',
     'Round-headed walnut glass with light losses near the edges of the silver. Mount against the wall at Z zero. Reflection depends on the lighting and renderer.',
     mirror,(23,11),base=('near','Near'),states=[
      ('room','Room','Twelve arcs over the top of the glass.',lambda:mirror(1)),
      ('distant','Distant','Lightweight mounting for a reflected glint.',lambda:mirror(2))],
      summary='The front of the silver lies at Z 12.94 mm. One material with a roughness and metalness texture.')
